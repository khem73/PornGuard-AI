# V028 NLP Model Feasibility

No models were downloaded. This is a feasibility note only.

Candidate directions:
- Compact TF-IDF + linear classifiers: small, fast, explainable, suitable for
  browser WASM. Requires a licensed labelled dataset.
- Lightweight ONNX text classifiers: technically feasible via ONNX Runtime
  Web, but weight licensing and provenance must be resolved.
- Distilled transformer models: better language understanding but larger
  memory and slower cold load in a browser.
- Multilingual models: useful but increase tokenizer and model size.
- WebGPU execution: may improve speed but adds compatibility and permission
  review.

Distinctions to keep:
- Research model suitability is not ONNX technical compatibility.
- Browser performance is not weight licensing.
- Training-data provenance is not redistribution rights.

No candidate is approved for public redistribution through this phase.