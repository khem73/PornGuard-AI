// Research-only baseline adapter for the qualification benchmark.
// It runs the frozen v0.14.1 production code in a temporary copy.
// The temporary copy exports loadSession and preprocess from offscreen.js;
// production files are never changed. No network host is contacted.

import * as ort from "./vendor/ort/ort.wasm.min.mjs";
import { INPUT, classifyTensor } from "./engine.js";
import { classifyImage, loadSession, preprocess } from "./offscreen.js";

let baselineSession = null;

function round1(value) {
  return Math.round(value * 10) / 10;
}

export async function loadBaselineModel() {
  const started = performance.now();
  baselineSession = await loadSession();
  const elapsed = performance.now() - started;
  return {
    ok: true,
    model_id: "v0.14.1",
    loaded_now: true,
    load_ms: round1(elapsed),
    total_ms: round1(elapsed),
    input_names: Array.from(baselineSession.inputNames),
    output_names: Array.from(baselineSession.outputNames),
  };
}

export async function classifyBaseline(bytes, mime = "image/jpeg", sensitivity = "medium") {
  const totalStart = performance.now();
  if (!baselineSession) await loadBaselineModel();

  const decodeStart = performance.now();
  const bitmap = await createImageBitmap(new Blob([bytes], { type: mime }));
  const decodeMs = performance.now() - decodeStart;

  const preprocessStart = performance.now();
  let prepared;
  try {
    prepared = preprocess(bitmap);
  } finally {
    bitmap.close();
  }
  const preprocessMs = performance.now() - preprocessStart;

  const inputName = baselineSession.inputNames[0];
  const tensor = new ort.Tensor("float32", prepared.data, [1, 3, INPUT, INPUT]);
  const runStart = performance.now();
  const outputs = await baselineSession.run({ [inputName]: tensor });
  const inferenceMs = performance.now() - runStart;

  const postStart = performance.now();
  const result = outputs[baselineSession.outputNames[0]];
  if (!result) throw new Error("missing baseline output");
  const verdict = classifyTensor(
    result.data,
    result.dims,
    { width: prepared.width, height: prepared.height, input: INPUT },
    sensitivity
  );
  if (verdict.error) throw new Error(`baseline verdict error: ${verdict.error}`);
  const labels = Array.isArray(verdict.labels) ? verdict.labels : [];
  const output = {
    verdict: verdict.verdict,
    score: verdict.score,
    explicit_score: verdict.explicit_score,
    suggestive_score: verdict.suggestive_score,
    label_count: labels.length,
  };
  const postprocessMs = performance.now() - postStart;

  return {
    model_id: "v0.14.1",
    total_ms: round1(performance.now() - totalStart),
    inference_ms: round1(inferenceMs),
    decode_ms: round1(decodeMs),
    preprocess_ms: round1(preprocessMs),
    postprocess_ms: round1(postprocessMs),
    output,
    sum: null,
  };
}

export async function verifyBaselineParity(bytes, mime = "image/jpeg") {
  const production = await classifyImage(bytes, "medium", mime);
  const adapter = await classifyBaseline(bytes, mime, "medium");
  const productionLabels = Array.isArray(production.labels) ? production.labels : [];
  const a = adapter.output;
  const match =
    production.verdict === a.verdict &&
    production.explicit_score === a.explicit_score &&
    production.suggestive_score === a.suggestive_score &&
    productionLabels.length === a.label_count;
  return {
    status: match ? "PASS" : "FAIL",
    production: {
      verdict: production.verdict,
      explicit_score: production.explicit_score,
      suggestive_score: production.suggestive_score,
      label_count: productionLabels.length,
    },
    adapter: {
      verdict: a.verdict,
      explicit_score: a.explicit_score,
      suggestive_score: a.suggestive_score,
      label_count: a.label_count,
    },
  };
}

export async function disposeBaseline() {
  return {
    model_id: "v0.14.1",
    release_supported: false,
    released: false,
    error: "production offscreen.js has no session dispose function; not profiled in this phase",
    session_cleared: false,
  };
}
