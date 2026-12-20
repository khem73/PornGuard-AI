// Temporal moderation helper for video frames.
//
// This module does not claim full video understanding. It aggregates a bounded
// list of frame-level moderation decisions and suppresses duplicate frames.

export const TEMPORAL_MODERATION_VERSION = "pornguard-temporal-moderation/2";

export const DEFAULT_MAX_FRAMES = 8;
export const DEFAULT_QUEUE_LIMIT = 32;

function isPlainRecord(value) {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

function frameKey(frame) {
  if (!isPlainRecord(frame)) return null;
  if (typeof frame.frameHash === "string" && frame.frameHash.length > 0) return frame.frameHash;
  if (typeof frame.dataUrl === "string" && frame.dataUrl.length > 0) return frame.dataUrl;
  if (typeof frame.url === "string" && frame.url.length > 0) return frame.url;
  return null;
}

export function suppressDuplicateFrames(frames, maxFrames = DEFAULT_MAX_FRAMES) {
  if (!Array.isArray(frames)) return [];
  const limit = Number.isInteger(maxFrames) && maxFrames > 0 ? maxFrames : DEFAULT_MAX_FRAMES;
  const seen = new Set();
  const out = [];
  for (const frame of frames) {
    const key = frameKey(frame);
    if (key && seen.has(key)) continue;
    if (key) seen.add(key);
    out.push(frame);
    if (out.length >= limit) break;
  }
  return out;
}

// A frame decision must be one of the known moderation decisions.
function normalizeDecision(frame) {
  if (!isPlainRecord(frame)) return "uncertain";
  const d = frame.decision;
  if (d === "allow" || d === "blur" || d === "block" || d === "uncertain") return d;
  // Back-compat: map legacy verdicts.
  if (d === "safe") return "allow";
  if (d === "suggestive") return "blur";
  if (d === "explicit") return "block";
  return "uncertain";
}

export function aggregateFrameDecisions(frames, options = {}) {
  const maxFrames = Number.isInteger(options.maxFrames) && options.maxFrames > 0 ? options.maxFrames : DEFAULT_MAX_FRAMES;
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

  const unique = suppressDuplicateFrames(frames, maxFrames);
  const counts = { allow: 0, blur: 0, block: 0, uncertain: 0 };
  for (const frame of unique) {
    counts[normalizeDecision(frame)] += 1;
  }

  const total = unique.length;
  let decision = "uncertain";
  let category = "uncertain";
  let reasonCode = "temporal-insufficient-evidence";

  const validFrames = counts.allow + counts.blur + counts.block;
  // Block only when a clear majority of *distinct* frames are block, and at
  // least two frames agree, so one low-quality frame cannot flag a whole video.
  if (total >= 1 && counts.block >= 2 && counts.block / total >= 0.5 && counts.block >= counts.blur + counts.allow) {
    decision = "block";
    category = "explicit";
    reasonCode = "temporal-explicit-majority";
  } else if (counts.block > 0 && counts.block / total >= 0.67) {
    // Strong majority of block frames even with few frames.
    decision = "block";
    category = "explicit";
    reasonCode = "temporal-explicit-majority";
  } else if ((counts.blur + counts.block) > 0 && (counts.blur + counts.block) / total >= 0.5) {
    decision = "blur";
    category = "suggestive";
    reasonCode = "temporal-suggestive-majority";
  } else if (counts.allow === total && total > 0) {
    decision = "allow";
    category = "ordinary";
    reasonCode = "temporal-ordinary-all-frames";
  } else if (counts.uncertain > 0 && validFrames === 0) {
    decision = "uncertain";
    category = "uncertain";
    reasonCode = "temporal-insufficient-evidence";
  } else if (counts.uncertain > 0) {
    // Mixed with uncertainty: keep uncertain unless a clear non-uncertain majority.
    if (validFrames / total >= 0.5) {
      // fall through handled above? already
    }
    decision = "uncertain";
    category = "uncertain";
    reasonCode = "temporal-insufficient-evidence";
  }

  // Ensure a single uncertain frame does not override a clear allow majority.
  if (counts.allow > 0 && counts.allow / total >= 0.5 && counts.block === 0 && counts.blur === 0) {
    decision = "allow";
    category = "ordinary";
    reasonCode = "temporal-ordinary-majority";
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

// Bounded frame queue helper.
export function createFrameQueue(limit = DEFAULT_QUEUE_LIMIT) {
  const q = [];
  const max = Number.isInteger(limit) && limit > 0 ? limit : DEFAULT_QUEUE_LIMIT;
  return {
    push(frame) {
      if (q.length >= max) return false;
      q.push(frame);
      return true;
    },
    shift() { return q.shift(); },
    length() { return q.length; },
    clear() { q.length = 0; },
    toArray() { return q.slice(); },
  };
}
