export type LocalScanResponse =
  | { status: "unavailable"; reasonCode: string }
  | { status: "error"; reasonCode: string };

type WorkerResponse = LocalScanResponse & { requestId: string };

export function scanImageInLocalWorker(file: File): Promise<LocalScanResponse> {
  if (typeof Worker === "undefined") {
    return Promise.resolve({ status: "unavailable", reasonCode: "WORKER_UNSUPPORTED" });
  }

  return new Promise((resolve) => {
    const requestId = crypto.randomUUID();
    let worker: Worker;
    try {
      worker = new Worker(new URL("./scanner.worker.ts", import.meta.url), { type: "module", name: "pornguard-local-scanner" });
    } catch {
      resolve({ status: "unavailable", reasonCode: "WORKER_START_FAILED" });
      return;
    }

    const finish = (result: LocalScanResponse) => {
      clearTimeout(timeout);
      worker.terminate();
      resolve(result);
    };
    const timeout = setTimeout(() => finish({ status: "error", reasonCode: "WORKER_TIMEOUT" }), 8000);

    worker.addEventListener("message", (event: MessageEvent<WorkerResponse>) => {
      if (event.data?.requestId !== requestId) return;
      finish({ status: event.data.status, reasonCode: event.data.reasonCode });
    });
    worker.addEventListener("error", () => finish({ status: "error", reasonCode: "WORKER_RUNTIME_ERROR" }), { once: true });
    worker.postMessage({ requestId, file });
  });
}
