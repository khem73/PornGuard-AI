"""End-to-end training/export smoke test using abstract synthetic fixtures only."""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
import onnxruntime as ort

def main():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)/"dataset"; (root/"images").mkdir(parents=True); (root/"rights").mkdir()
        (root/"rights/dataset.md").write_text("Synthetic CI fixtures only; no third-party data.")
        records=[]
        for i,split in enumerate(("train","train","validation","validation","test","test")):
            image=Image.new("RGB",(48,48),(245,245,245)); draw=ImageDraw.Draw(image)
            if i%2: draw.rectangle((8,8,40,40),fill=(10,10,10))
            else: draw.ellipse((8,8,40,40),fill=(240,240,240),outline=(0,0,0),width=2)
            draw.point((i,0),fill=(i,0,0))
            path=root/f"images/{i}.png"; image.save(path)
            ev=root/f"rights/{i}.md"; ev.write_text("Synthetic CI fixture; not a real-world training-data rights opinion.")
            records.append({"id":str(i),"file":f"images/{i}.png","sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
                "label":"blocked" if i%2 else "allowed","source_group":f"synthetic-{i}","split":split,
                "rights_status":"cleared","rights_evidence":f"rights/{i}.md"})
        (root/"manifest.json").write_text(json.dumps({"schema_version":1,"dataset_id":"ci-synthetic-only",
            "version":"0.0.1","rights_review_status":"cleared","rights_review_evidence":["rights/dataset.md"],
            "records":records}))
        out=Path(tmp)/"out"; checkpoint=out/"first_party_baseline.pt"; onnx=out/"first_party_baseline.onnx"
        subprocess.run([sys.executable,"-m","first_party_ai.train","--data-dir",str(root),
            "--epochs","1","--batch-size","2","--out",str(out)],check=True)
        subprocess.run([sys.executable,"-m","first_party_ai.export_onnx","--checkpoint",str(checkpoint),
            "--out",str(onnx)],check=True)
        session=ort.InferenceSession(str(onnx),providers=["CPUExecutionProvider"])
        assert len(session.get_inputs())==1 and session.get_inputs()[0].name=="pixels"
        assert len(session.get_outputs())==1 and session.get_outputs()[0].name=="probabilities"
        probs=session.run(["probabilities"],{"pixels":np.zeros((2,3,160,160),dtype=np.float32)})[0]
        assert probs.shape==(2,2) and np.isfinite(probs).all()
        assert np.all(probs>=0) and np.all(probs<=1) and np.allclose(probs.sum(axis=1),1.0,atol=1e-5)
        meta=json.loads(onnx.with_suffix(".onnx.json").read_text())
        assert meta["pretrained_weights_used"] is False
        assert meta["release_status"]=="research_only_not_for_distribution"
        training_meta=json.loads((out/"metadata.json").read_text())
        metrics=training_meta["test_metrics"]
        assert metrics["sample_count"]==2
        for key in ("blocked_precision","allowed_recall","false_positive_rate_on_allowed",
                    "balanced_accuracy","brier_score","expected_calibration_error"):
            assert key in metrics
        assert sum(row["count"] for row in metrics["calibration_bins"])==2
        assert meta["dataset_id"]=="ci-synthetic-only"
        assert len(meta["dataset_manifest_sha256"])==64
        assert len(meta["training_metadata_sha256"])==64
        assert meta["checkpoint_sha256"]==hashlib.sha256(checkpoint.read_bytes()).hexdigest()
        assert meta["checkpoint_sha256"]==training_meta["checkpoint_sha256"]
        rejected_out=Path(tmp)/"unprovenanced.onnx"
        rejected=subprocess.run([sys.executable,"-m","first_party_ai.export_onnx",
            "--checkpoint",str(checkpoint),"--out",str(rejected_out),
            "--training-metadata",str(Path(tmp)/"missing-metadata.json")],
            text=True,capture_output=True)
        assert rejected.returncode != 0
        assert "training metadata is required" in rejected.stderr
        assert not rejected_out.exists()
        print("first-party train/export/inference/provenance smoke: PASS (synthetic CI fixtures only)")
if __name__=="__main__": main()
