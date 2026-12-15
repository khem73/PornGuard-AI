// PornGuard AI engine: the image maths that must match detector.py.
// No browser API in this file, so tools/parity_test.py can run it under Bun
// and compare it with the Python detector on the same model output.

export const INPUT = 320;

// NudeNet label order. It must match the model, or every verdict is wrong.
export const LABELS = [
  "FEMALE_GENITALIA_COVERED",
  "FACE_FEMALE",
  "BUTTOCKS_EXPOSED",
  "FEMALE_BREAST_EXPOSED",
  "FEMALE_GENITALIA_EXPOSED",
  "MALE_BREAST_EXPOSED",
  "ANUS_EXPOSED",
  "FEET_EXPOSED",
  "BELLY_COVERED",
  "FEET_COVERED",
  "ARMPITS_COVERED",
  "ARMPITS_EXPOSED",
  "FACE_MALE",
  "BELLY_EXPOSED",
  "MALE_GENITALIA_EXPOSED",
  "ANUS_COVERED",
  "FEMALE_BREAST_COVERED",
  "BUTTOCKS_COVERED",
];

export const EXPLICIT_CLASSES = new Set([
  "FEMALE_GENITALIA_EXPOSED",
  "MALE_GENITALIA_EXPOSED",
  "ANUS_EXPOSED",
  "FEMALE_BREAST_EXPOSED",
  "BUTTOCKS_EXPOSED",
]);

export const SUGGESTIVE_CLASSES = new Set([
  "FEMALE_GENITALIA_COVERED",
  "FEMALE_BREAST_COVERED",
  "BUTTOCKS_COVERED",
  "BELLY_EXPOSED",
]);

// Sensitivity -> [explicit threshold, suggestive threshold].
export const SENSITIVITY = {
  low: [0.45, 0.75],
  medium: [0.3, 0.6],
  high: [0.18, 0.45],
};

export const SCORE_THRESHOLD = 0.2; // keep a row above this
export const NMS_SCORE = 0.25;
export const NMS_IOU = 0.45;

const round4 = (value) => Math.round(value * 10000) / 10000;

// RGBA pixels from a 320 x 320 canvas -> NCHW float tensor, divided by 255.
// Channel order is B, G, R on purpose. nudenet.py converts the picture to RGB
// and then swapRB=True turns it back to BGR, so the model has always seen BGR.
// Copying that keeps the browser answers equal to the Python detector.
export function toTensorFromRGBA(rgba, width, height) {
  const size = width * height;
  const out = new Float32Array(3 * size);
  for (let i = 0, p = 0; i < size; i += 1, p += 4) {
    out[i] = rgba[p + 2] / 255; // blue
    out[size + i] = rgba[p + 1] / 255; // green
    out[2 * size + i] = rgba[p] / 255; // red
  }
  return out;
}

function iou(a, b) {
  const x1 = Math.max(a[0], b[0]);
  const y1 = Math.max(a[1], b[1]);
  const x2 = Math.min(a[0] + a[2], b[0] + b[2]);
  const y2 = Math.min(a[1] + a[3], b[1] + b[3]);
  const overlap = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
  if (overlap <= 0) return 0;
  const union = a[2] * a[3] + b[2] * b[3] - overlap;
  return union > 0 ? overlap / union : 0;
}

// Same as cv2.dnn.NMSBoxes(boxes, scores, 0.25, 0.45): class-agnostic, best first.
export function nms(boxes, scores, scoreThreshold = NMS_SCORE, iouThreshold = NMS_IOU) {
  const order = scores.map((_, i) => i).sort((a, b) => scores[b] - scores[a]);
  const removed = new Uint8Array(scores.length);
  const keep = [];
  for (const i of order) {
    if (removed[i] || scores[i] <= scoreThreshold) continue;
    keep.push(i);
    for (const j of order) {
      if (removed[j] || j === i) continue;
      if (iou(boxes[i], boxes[j]) > iouThreshold) removed[j] = 1;
    }
  }
  return keep;
}

// Model output [1, 4 + classes, rows] -> labels with whole-pixel boxes.
export function postprocess(data, dims, meta) {
  const channels = dims[1];
  const rows = dims[2];
  const side = Math.max(meta.width, meta.height) || 1;
  // The picture sits in the top-left of a black square, so both axes use the
  // same factor: max(width, height) / 320.
  const scale = side / (meta.input || INPUT);

  const boxes = [];
  const scores = [];
  const ids = [];

  for (let r = 0; r < rows; r += 1) {
    let best = -Infinity;
    let bestId = 0;
    for (let c = 4; c < channels; c += 1) {
      const value = data[c * rows + r];
      if (value > best) {
        best = value;
        bestId = c - 4;
      }
    }
    if (!(best >= SCORE_THRESHOLD)) continue;

    const cx = data[r];
    const cy = data[rows + r];
    let w = data[2 * rows + r] * scale;
    let h = data[3 * rows + r] * scale;
    let x = (cx - data[2 * rows + r] / 2) * scale;
    let y = (cy - data[3 * rows + r] / 2) * scale;

    x = Math.max(0, Math.min(x, meta.width));
    y = Math.max(0, Math.min(y, meta.height));
    w = Math.min(w, meta.width - x);
    h = Math.min(h, meta.height - y);

    boxes.push([x, y, w, h]);
    scores.push(best);
    ids.push(bestId);
  }

  return nms(boxes, scores).map((i) => ({
    class: LABELS[ids[i]],
    score: round4(scores[i]),
    // Python uses int(), which cuts the fraction off. All values are >= 0.
    box: boxes[i].map((v) => Math.trunc(v)),
  }));
}

// Same rules as detector.Detector._score.
export function scoreVerdict(labels, sensitivity = "medium") {
  const [explicitThreshold, suggestiveThreshold] = SENSITIVITY[sensitivity] || SENSITIVITY.medium;

  const best = new Map();
  for (const item of labels) {
    if (!EXPLICIT_CLASSES.has(item.class) && !SUGGESTIVE_CLASSES.has(item.class)) continue;
    best.set(item.class, Math.max(best.get(item.class) || 0, item.score));
  }

  let explicitScore = 0;
  for (const name of EXPLICIT_CLASSES) {
    explicitScore = Math.max(explicitScore, best.get(name) || 0);
  }

  const coveredBreast = best.get("FEMALE_BREAST_COVERED") || 0;
  const coveredGenitalia = best.get("FEMALE_GENITALIA_COVERED") || 0;
  const belly = best.get("BELLY_EXPOSED") || 0;
  let suggestiveScore = Math.max(
    Math.min(coveredBreast, coveredGenitalia) * 1.2,
    coveredBreast * 0.85,
    belly * 0.9
  );
  suggestiveScore = round4(Math.min(suggestiveScore, 1));

  let verdict;
  let score;
  if (explicitScore >= explicitThreshold) {
    verdict = "explicit";
    score = explicitScore;
  } else if (suggestiveScore >= suggestiveThreshold) {
    verdict = "suggestive";
    score = suggestiveScore;
  } else {
    verdict = "safe";
    score = Math.max(explicitScore, suggestiveScore);
  }

  const reasons = [...best.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 4)
    .map(([name, value]) => `${name}=${value.toFixed(2)}`);

  return {
    verdict,
    score: round4(score),
    explicit_score: round4(explicitScore),
    suggestive_score: suggestiveScore,
    sensitivity,
    reasons,
  };
}

// One entry point for a finished tensor. offscreen.js adds decode and timing.
export function classifyTensor(data, dims, meta, sensitivity = "medium") {
  const labels = postprocess(data, dims, meta);
  return { ...scoreVerdict(labels, sensitivity), labels };
}
