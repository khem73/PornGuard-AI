type WorkerRequest = { requestId: string; file: File };
type WorkerResponse = {
  requestId: string;
  status: "unavailable" | "error";
  reasonCode: string;
};
type WorkerScope = {
  addEventListener(type: "message", listener: (event: MessageEvent<WorkerRequest>) => void): void;
  postMessage(message: WorkerResponse): void;
};

const workerScope = self as unknown as WorkerScope;

workerScope.addEventListener("message", (event) => {
  const { requestId, file } = event.data;
  if (!requestId || !file) return;

  const validation = validateImageInput(file);
  const response: WorkerResponse = validation.valid
    ? { requestId, status: "unavailable", reasonCode: "MODEL_NOT_CONFIGURED" }
    : { requestId, status: "error", reasonCode: `INVALID_IMAGE_${validation.reason.toUpperCase()}` };

  // Deliberately no image decoding, network access, or model loading in this
  // placeholder worker. A future approved provider must preserve local-only IO.
  workerScope.postMessage(response);
});

function validateImageInput(file: { type: string; size: number }):
  | { valid: true }
  | { valid: false; reason: "unsupported_type" | "empty_file" | "too_large" } {
  const maxBytes = 20 * 1024 * 1024;
  if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) return { valid: false, reason: "unsupported_type" };
  if (!Number.isFinite(file.size) || file.size < 1) return { valid: false, reason: "empty_file" };
  if (file.size > maxBytes) return { valid: false, reason: "too_large" };
  return { valid: true };
}
