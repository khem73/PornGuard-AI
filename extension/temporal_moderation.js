// Temporal moderation helper for video frames.
//
// This module does not claim full video understanding. It aggregates a bounded
// list of frame-level moderation decisions and suppresses duplicate frames.

export const TEMPORAL_MODERATION_VERSION = "pornguard-temporal-moderation/1";

function isPlainRecord(value) {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

function frameKey(frame) {
  if (!isPlainRecord(frame)) return null;
  if (typeof frame.frameHash === "string" && frame.frameHash.length > 0) return frame.frameHash;
  if (typeof frame.dataUrl === "string" && frame.dataUrl.length > 0) return frame.dataUrl;
  return null;
}

export function suppressDuplicateFrames(frames, maxFrames = 8) {
  if (!Array.isArray(frames)) return [];
  const seen = new Set();
  const out = [];
  for (const frame of frames) {
    const key = frameKey(frame);
    if (key && seen.has(key)) continue;
    if (key) seen.add(key);
    out.push(frame);
    if (out.length >= maxFrames) break;
  }
  return out;
}

export function aggregateFrameDecisions(frames) {
  if (!Array.isArray(frames) || frames.length === 0) {
    return {
      version: TEMPORAL_MODERATION_VERSION,
      frameCount: 0,
      uniqueFrameCount: 0,
      decision: "uncertain",
      category: "uncertain",
      reasonCode: "insufficient-frames",
      counts: { allow: 0, blur: 0, block: 0, uncertain: 0 },
      confidence: 0,
    };
  }

  const unique = suppressDuplicateFrames(frames);
  const counts = { allow: 0, blur: 0, block: 0, uncertain: 0 };
  for (const frame of unique) {
    const decision = isPlainRecord(frame) && typeof frame.decision === "string" ? frame.decision : "uncertain";
    if (Object.hasOwn(counts, decision)) counts[decision] += 1;
    else counts.uncertain += 1;
  }

  const total = unique.length;
  let decision = "uncertain";
  let category = "uncertain";
  let reasonCode = "insufficient-evidence";

  if (counts.block > 0 && counts.block / total >= 0.5) {
    decision = "block";
    category = "explicit";
    reasonCode = "temporal-explicit-majority";
  } else if (counts.blur > 0 && (counts.blur + counts.block) / total >= 0.5) {
    decision = "blur";
    category = "suggestive";
    reasonCode = "temporal-suggestive-majority";
  } else if (counts.allow === total) {
    decision = "allow";
    category = "ordinary";
    reasonCode = "temporal-ordinary-all-frames";
  } else if (counts.uncertain > 0) {
    decision = "uncertain";
    category = "uncertain";
    reasonCode = "temporal-insufficient-evidence";
  }

  const confidence = total > 0 ? Math.max(counts.allow, counts.blur, counts.block, counts.uncertain) / total : 0;
  return {
    version: TEMPORAL_MODERATION_VERSION,
    frameCount: frames.length,
    uniqueFrameCount: unique.length,
    decision,
    category,
    reasonCode,
    counts,
    confidence: Math.round(confidence * 10000) / 10000,
  };
}