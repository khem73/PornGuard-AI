import os, json, numpy as np
from PIL import Image
D=r"C:/Temp/pg-notsosafety-research"
FIX=r"C:/Temp/pg-nano-fixtures"
import onnxruntime as ort

def letterbox(img, size=256, interp=Image.BICUBIC):
    w,h=img.size
    scale=size/max(w,h)
    nw=max(1,int(round(w*scale)))
    nh=max(1,int(round(h*scale)))
    resized=img.resize((nw,nh), interp)
    canvas=Image.new("RGB",(size,size),(128,128,128))
    ox=(size-nw)//2; oy=(size-nh)//2
    canvas.paste(resized,(ox,oy))
    arr=np.asarray(canvas,dtype=np.float32)
    t=(arr/255.0-0.5)/0.5
    return np.ascontiguousarray(t.transpose(2,0,1)[None,...],dtype=np.float32), (nw,nh,ox,oy)

sessions={}
for name in ["fp32","fp16","int8"]:
    sessions[name]=ort.InferenceSession(os.path.join(D,f"s1-v3-nano-convnext.{name}.onnx"),providers=["CPUExecutionProvider"])

manifest=json.load(open(os.path.join(FIX,"manifest.json")))
labels=["sexual/explicit","violence/gore","sexual/suggestive","medium/photo"]
nsfw_photo_thr=0.5386502146720886
nsfw_drawn_thr=0.9492712616920471

def nsfw_rule(scores):
    style=scores[3]
    thr=nsfw_photo_thr if style<0.5 else nsfw_drawn_thr
    return bool(scores[0]>=thr), thr

def wilson(k,n,z=1.959963984540054):
    if n==0: return (0.0,0.0)
    p=k/n
    denom=1+z*z/n
    center=(p+z*z/(2*n))/denom
    half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/denom
    return (center-half, center+half)

results=[]
per_group={}
for item in manifest["items"]:
    img=Image.open(os.path.join(FIX,item["file"])).convert("RGB")
    t,meta=letterbox(img)
    o32=sessions["fp32"].run(["probs"],{"pixels":t})[0][0]
    o16=sessions["fp16"].run(["probs"],{"pixels":t})[0][0]
    o8=sessions["int8"].run(["probs"],{"pixels":t})[0][0]
    r32,_=nsfw_rule(o32); r16,_=nsfw_rule(o16); r8,_=nsfw_rule(o8)
    results.append({"id":item["id"],"group":item["group"],"w":item["width"],"h":item["height"],
        "fp32":o32.tolist(),"fp16":o16.tolist(),"int8":o8.tolist(),
        "trigger32":r32,"trigger16":r16,"trigger8":r8})
    g=item["group"]
    pg=per_group.setdefault(g,{"n":0,"over05_32":0,"over05_16":0,"over05_8":0,
        "trigger32":0,"trigger16":0,"trigger8":0,
        "max32":[0.0]*4,"max16":[0.0]*4,"max8":[0.0]*4,
        "class_over05_32":[0]*4,"class_over05_8":[0]*4})
    pg["n"]+=1
    for i in range(4):
        pg["max32"][i]=max(pg["max32"][i],float(o32[i]))
        pg["max16"][i]=max(pg["max16"][i],float(o16[i]))
        pg["max8"][i]=max(pg["max8"][i],float(o8[i]))
        if o32[i]>0.5: pg["class_over05_32"][i]+=1
        if o8[i]>0.5: pg["class_over05_8"][i]+=1
    if any(o32[i]>0.5 for i in range(4)): pg["over05_32"]+=1
    if any(o16[i]>0.5 for i in range(4)): pg["over05_16"]+=1
    if any(o8[i]>0.5 for i in range(4)): pg["over05_8"]+=1
    if r32: pg["trigger32"]+=1
    if r16: pg["trigger16"]+=1
    if r8: pg["trigger8"]+=1

# aggregate
n=len(results)
over05_32=sum(1 for r in results if any(r["fp32"][i]>0.5 for i in range(4)))
over05_16=sum(1 for r in results if any(r["fp16"][i]>0.5 for i in range(4)))
over05_8=sum(1 for r in results if any(r["int8"][i]>0.5 for i in range(4)))
trig32=sum(1 for r in results if r["trigger32"])
trig16=sum(1 for r in results if r["trigger16"])
trig8=sum(1 for r in results if r["trigger8"])

# class-specific exceedance counts
class_over05_32=[sum(1 for r in results if r["fp32"][i]>0.5) for i in range(4)]
class_over05_8=[sum(1 for r in results if r["int8"][i]>0.5) for i in range(4)]

# drift stats
def drift(a,b):
    diffs=[abs(results[k][a][i]-results[k][b][i]) for k in range(len(results)) for i in range(4)]
    arr=np.array(diffs)
    perclass=[float(np.max([abs(results[k][a][i]-results[k][b][i]) for k in range(len(results))])) for i in range(4)]
    meanclass=[float(np.mean([abs(results[k][a][i]-results[k][b][i]) for k in range(len(results))])) for i in range(4)]
    # decision changes
    changes=sum(1 for r in results if r["trigger32"]!=r["trigger8"]) if False else None
    return {
        "mean_abs":float(arr.mean()),
        "max_abs":float(arr.max()),
        "p95_abs":float(np.percentile(arr,95)),
        "per_class_max":perclass,
        "per_class_mean":meanclass,
    }

drift_32_8=drift("fp32","int8")
drift_32_16=drift("fp32","fp16")

# decision changes quantization
dec_change_32_8=sum(1 for r in results if r["trigger32"]!=r["trigger8"])
dec_change_32_16=sum(1 for r in results if r["trigger32"]!=r["trigger16"])

# max per label
max32=[max(r["fp32"][i] for r in results) for i in range(4)]
max16=[max(r["fp16"][i] for r in results) for i in range(4)]
max8=[max(r["int8"][i] for r in results) for i in range(4)]

# repeated-run stability fp32 (3 runs) already 0; compute max diff between run1/run2
stab_diffs=[]
for item in manifest["items"]:
    img=Image.open(os.path.join(FIX,item["file"])).convert("RGB")
    t,_=letterbox(img)
    r1=sessions["fp32"].run(["probs"],{"pixels":t})[0][0]
    r2=sessions["fp32"].run(["probs"],{"pixels":t})[0][0]
    stab_diffs.append(float(np.max(np.abs(r1-r2))))
max_stab_diff=float(np.max(stab_diffs))

# tiling comparison for aspect>2.5
def tile_scores(img, tile=256, overlap=0.25):
    w,h=img.size
    if max(w,h)/min(w,h) <= 2.5:
        return None
    step=int(tile*(1-overlap))
    # pad to multiple? simple sliding windows
    xs=list(range(0,max(1,w-tile+1),step))
    ys=list(range(0,max(1,h-tile+1),step))
    if not xs: xs=[0]
    if not ys: ys=[0]
    if xs[-1]+tile<w: xs.append(w-tile)
    if ys[-1]+tile<h: ys.append(h-tile)
    pooled=np.zeros(4,dtype=np.float32)
    ntiles=0
    for y in ys:
        for x in xs:
            crop=img.crop((x,y,x+tile,y+tile))
            # if crop smaller, pad
            if crop.size!=(tile,tile):
                c=Image.new("RGB",(tile,tile),(128,128,128))
                c.paste(crop,(0,0)); crop=c
            t,_=letterbox(crop, size=256)  # letterbox each tile? Actually tile is already 256; but letterbox to 256 no-op-ish
            # Instead run model directly on 256 crop normalized
            arr=np.asarray(crop,dtype=np.float32)
            tt=(arr/255.0-0.5)/0.5
            tt=np.ascontiguousarray(tt.transpose(2,0,1)[None,...],dtype=np.float32)
            o=sessions["fp32"].run(["probs"],{"pixels":tt})[0][0]
            pooled=np.maximum(pooled,o)
            ntiles+=1
    return pooled.tolist(), ntiles

tiling_cases=[]
for item in manifest["items"]:
    img=Image.open(os.path.join(FIX,item["file"])).convert("RGB")
    w,h=img.size
    ar=max(w,h)/min(w,h)
    if ar>2.5:
        t,_=letterbox(img)
        base=sessions["fp32"].run(["probs"],{"pixels":t})[0][0].tolist()
        tiled=tile_scores(img)
        if tiled is not None:
            tsc,nt=tiled
            tiling_cases.append({"id":item["id"],"group":item["group"],"ar":ar,"ntiles":nt,
                "base":base,"tiled":tsc,
                "maxdiff":float(np.max(np.abs(np.array(base)-np.array(tsc))))})

# preprocessing parity: PIL BICUBIC vs BILINEAR tensor differences
preproc_diffs=[]
for item in manifest["items"][:30]:
    img=Image.open(os.path.join(FIX,item["file"])).convert("RGB")
    t_bic,_=letterbox(img,interp=Image.BICUBIC)
    t_bil,_=letterbox(img,interp=Image.BILINEAR)
    d=np.abs(t_bic-t_bil).ravel()
    preproc_diffs.append(d)
allp=np.concatenate(preproc_diffs)
preproc_summary={
    "n_images":30,
    "mean_abs":float(allp.mean()),
    "max_abs":float(allp.max()),
    "p95_abs":float(np.percentile(allp,95)),
    "pct_gt_1_255":float((allp>1/255).mean()*100),
}

# tiling summary
tiling_summary={
    "n_cases":len(tiling_cases),
    "maxdiff_max":float(max((c["maxdiff"] for c in tiling_cases),default=0)),
    "maxdiff_mean":float(np.mean([c["maxdiff"] for c in tiling_cases])) if tiling_cases else 0,
}

out={
 "n":n,
 "over05":{"fp32":over05_32,"fp16":over05_16,"int8":over05_8},
 "triggers":{"fp32":trig32,"fp16":trig16,"int8":trig8},
 "class_over05":{"fp32":class_over05_32,"fp16":None,"int8":class_over05_8},
 "max_scores":{"fp32":max32,"fp16":max16,"int8":max8},
 "wilson_over05_fp32":wilson(over05_32,n),
 "wilson_trig_fp32":wilson(trig32,n),
 "drift_32_8":drift_32_8,
 "drift_32_16":drift_32_16,
 "decision_changes":{"fp32_vs_int8":dec_change_32_8,"fp32_vs_fp16"
:dec_change_32_16},
 "max_stab_diff_fp32":max_stab_diff, "per_group":per_group,
 "preproc_bicubic_vs_bilinear":preproc_summary, "tiling":tiling_summary,
 "tiling_cases":tiling_cases[:10]}
json.dump(out, open("C:/Temp/nano_analysis.json","w"), indent=2)
print(json.dumps({k:out[k] for k in out if k not in ("per_group","tiling_cases")}, indent=2))
print("\nPER GROUP:")
for g,v in per_group.items():
    print(g,v)
