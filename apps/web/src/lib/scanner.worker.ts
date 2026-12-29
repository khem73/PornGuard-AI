/// <reference lib="webworker" />
import { validateImageInput } from "./image-input";

type WorkerRequest = { requestId: string; file: File };
type WorkerResponse = {
  requestId: string;
  status: "unavailable" | "error";
  reasonCode: string;
};

const workerScope: DedicatedWorkerGlobalScope = self as unknown as DedicatedWorkerGlobalScope;

workerScope.addEventListener("message", (event: MessageEvent<WorkerRequest>) => {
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
