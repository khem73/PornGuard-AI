import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BAKEOFF = ROOT / "tools" / "model_bakeoff.py"


def run(args):
    return subprocess.run([sys.executable, str(BAKEOFF)] + args, capture_output=True, text=True)


def test_missing_artifact_blocked():
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "out.json"
        r = run(["--candidate-id", "x", "--model-id", "m", "--model-path", str(Path(d) / "nope.onnx"), "--out", str(out)])
        assert r.returncode == 0, r.stderr
        data = json.loads(out.read_text())
        assert data["status"] == "blocked"
        assert data["artifactAvailable"] is False
        assert data["mock"] is False


def test_nudenet_real_run():
    model = ROOT / "extension" / "models" / "nudenet-320n.onnx"
    if not model.is_file():
        print("SKIP: nudenet artifact not available")
        return
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "out.json"
        r = run(["--candidate-id", "nudenet-320n", "--model-id", "nudenet-320n",
                 "--revision", "unknown", "--model-path", str(model),
                 "--shape", "1,3,320,320", "--runs", "5", "--out", str(out)])
        assert r.returncode == 0, r.stderr
        data = json.loads(out.read_text())
        assert data["status"] == "ok", data
        assert data["artifactAvailable"] is True
        assert data["mock"] is False
        assert data["metrics"]["coldInitMs"] is not None
        assert data["metrics"]["singleImageLatencyMs"] is not None


if __name__ == "__main__":
    test_missing_artifact_blocked()
    test_nudenet_real_run()
    print("model_benchmark_test: PASS")
