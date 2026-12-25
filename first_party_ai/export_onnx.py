"""Export the first-party checkpoint to a hashed ONNX inference contract."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import torch
from torch import nn
from .train import SmallCNN

class Probabilities(nn.Module):
    def __init__(self, model):
        super().__init__()
        self.model = model
    def forward(self, pixels):
        return torch.softmax(self.model(pixels), dim=1)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--checkpoint",required=True)
    p.add_argument("--out",required=True)
    p.add_argument("--training-metadata",default=None)
    args=p.parse_args()
    checkpoint=Path(args.checkpoint).resolve()
    if not checkpoint.is_file(): p.error("checkpoint does not exist")
    state=torch.load(checkpoint,map_location="cpu",weights_only=True)
    model=SmallCNN(); model.load_state_dict(state); model.eval()
    wrapped=Probabilities(model).eval()
    out=Path(args.out).resolve(); out.parent.mkdir(parents=True,exist_ok=True)
    sample=torch.zeros((1,3,160,160),dtype=torch.float32)
    torch.onnx.export(wrapped,sample,str(out),export_params=True,opset_version=17,
        do_constant_folding=True,input_names=["pixels"],output_names=["probabilities"],
        dynamic_axes={"pixels":{0:"batch"},"probabilities":{0:"batch"}},dynamo=False)
    digest=hashlib.sha256(out.read_bytes()).hexdigest()
    metadata={"model_name":"pornguard-first-party-baseline","model_version":"research-0.1",
        "initialization":"random","pretrained_weights_used":False,
        "input_name":"pixels","input_shape":["batch",3,160,160],"input_dtype":"float32",
        "preprocessing":"RGB resize 160x160, scale to [0,1], NCHW",
        "output_name":"probabilities","output_shape":["batch",2],
        "output_labels":["allowed","blocked"],"output_semantics":"softmax probabilities",
        "opset":17,"sha256":digest,"size_bytes":out.stat().st_size,
        "release_status":"research_only_not_for_distribution"}
    training_meta=Path(args.training_metadata).resolve() if args.training_metadata else checkpoint.parent/"metadata.json"
    if training_meta.is_file():
        raw=training_meta.read_bytes()
        source=json.loads(raw)
        metadata["training_metadata_sha256"]=hashlib.sha256(raw).hexdigest()
        metadata["dataset_id"]=source.get("dataset_id")
        metadata["dataset_version"]=source.get("dataset_version")
        metadata["dataset_manifest_sha256"]=source.get("dataset_manifest_sha256")
        metadata["test_metrics"]=source.get("test_metrics")
    out.with_suffix(out.suffix+".json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"onnx":str(out),"sha256":digest,"size_bytes":out.stat().st_size,
        "training_metadata_attached":training_meta.is_file(),
        "status":"research_only_not_for_distribution"}))
if __name__=="__main__": main()
