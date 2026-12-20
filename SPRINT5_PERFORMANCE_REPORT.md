# Sprint 5 Performance Report

## Measured (Edge 159, final dev build)

- Model initialization: 426 ms, provider wasm, outcome success.
- Single harmless image inference: 173 ms (latencyCount 1).
- Whole-browser process memory not claimed as extension-only memory.

## Not measured this sprint

- p50/p95/p99 across large samples.
- Queue wait time under saturation.
- CPU consumption.
- Multi-video memory/CPU behaviour.

## Notes

Do not claim measured accuracy without an authorized evaluation. Do not acquire or expose explicit benchmark material.
