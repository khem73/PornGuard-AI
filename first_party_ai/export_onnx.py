"""Export the first-party checkpoint to a hashed ONNX inference contract."""
from __future__ import annotations
import argparse, hashlib, json, re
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

def load_training_metadata(path: Path, checkpoint_sha256: str) -> tuple[bytes, dict]:
    if not path.is_file():
        raise ValueError("training metadata is required; refusing an unprovenanced export")
    raw = path.read_bytes()
    source = json.loads(raw)
    if not isinstance(source, dict):
        raise ValueError("training metadata must be a JSON object")
    if source.get("initialization") != "random" or source.get("pretrained_weights_used") is not False:
        raise ValueError("only verified random-initialization training metadata is accepted")
    if source.get("release_status") != "research_only_not_for_distribution":
        raise ValueError("training metadata has an invalid release status")
    if not source.get("dataset_id") or not source.get("dataset_version"):
        raise ValueError("dataset identity is missing from training metadata")
    if source.get("checkpoint_sha256") != checkpoint_sha256:
        raise ValueError("checkpoint hash does not match training metadata")
    manifest_hash = source.get("dataset_manifest_sha256", "")
    if not isinstance(manifest_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", manifest_hash):
        raise ValueError("dataset manifest hash is missing or malformed")
    if source.get("input_shape") != [1, 3, 160, 160] or not isinstance(source.get("preprocessing"), str):
        raise ValueError("training input contract is missing or unsupported")
    metrics = source.get("test_metrics")
    if not isinstance(metrics, dict) or not isinstance(metrics.get("sample_count"), int) or metrics["sample_count"] < 1:
        raise ValueError("held-out test metrics are missing from training metadata")
    return raw, source

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--checkpoint",required=True)
    p.add_argument("--out",required=True)
    p.add_argument("--training-metadata",default=None)
    args=p.parse_args()
    checkpoint=Path(args.checkpoint).resolve()
    if not checkpoint.is_file(): p.error("checkpoint does not exist")
    checkpoint_digest=hashlib.sha256(checkpoint.read_bytes()).hexdigest()
    training_meta=Path(args.training_metadata).resolve() if args.training_metadata else checkpoint.parent/"metadata.json"
    try:
        training_raw, source = load_training_metadata(training_meta, checkpoint_digest)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        p.error(str(exc))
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
        "preprocessing":source["preprocessing"],
        "output_name":"probabilities","output_shape":["batch",2],
        "output_labels":["allowed","blocked"],"output_semantics":"softmax probabilities",
        "opset":17,"sha256":digest,"size_bytes":out.stat().st_size,
        "training_metadata_sha256":hashlib.sha256(training_raw).hexdigest(),
        "checkpoint_sha256":checkpoint_digest,
        "dataset_id":source["dataset_id"],"dataset_version":source["dataset_version"],
        "dataset_manifest_sha256":source["dataset_manifest_sha256"],
        "test_metrics":source["test_metrics"],
        "release_status":"research_only_not_for_distribution"}
    out.with_suffix(out.suffix+".json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"onnx":str(out),"sha256":digest,"size_bytes":out.stat().st_size,
        "training_metadata_attached":True,"checkpoint_provenance_verified":True,
        "status":"research_only_not_for_distribution"}))
if __name__=="__main__": main()
