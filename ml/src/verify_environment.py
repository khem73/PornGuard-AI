"""Print a minimal PyTorch and NVIDIA CUDA environment report."""

from __future__ import annotations

import platform
import sys

try:
    import torch
except ImportError as exc:
    raise SystemExit(
        "PyTorch is not installed in this Python environment. "
        "Follow the official installation selector in ml/README.md."
    ) from exc


def main() -> int:
    print("Python:", sys.version.split()[0])
    print("Platform:", platform.platform())
    print("PyTorch:", torch.__version__)
    print("CUDA available to PyTorch:", torch.cuda.is_available())

    if torch.cuda.is_available():
        device_index = torch.cuda.current_device()
        props = torch.cuda.get_device_properties(device_index)
        total_gib = props.total_memory / (1024**3)
        print("GPU:", props.name)
        print(f"GPU VRAM: {total_gib:.2f} GiB")
        print("CUDA runtime reported by PyTorch:", torch.version.cuda)
    else:
        print("GPU: not available to PyTorch; the smoke test can use CPU.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
