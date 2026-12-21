// Privacy-safe diagnostics helpers.

const SENSITIVE_KEYS = ["url", "imageUrl", "pageText", "pixels", "frame", "title", "hostname", "path"];

export function redactDiagnostics(obj) {
  if (obj === null || obj === undefined) return obj;
  if (Array.isArray(obj)) return obj.map(redactDiagnostics);
  if (typeof obj !== "object") return obj;
  const out = {};
  for (const [k, v] of Object.entries(obj)) {
    if (SENSITIVE_KEYS.includes(k)) {
      out[k] = "[redacted]";
    } else {
      out[k] = redactDiagnostics(v);
    }
  }
  return out;
}
