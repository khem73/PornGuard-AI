// Shared serial queue with a bounded size.
// Used by the offscreen runtime and by research/test harnesses so both
// exercise the same orchestration.

export function createQueue(maxQueue = 8) {
  let queueLength = 0;
  const chain = { tail: Promise.resolve() };

  function enqueue(task) {
    if (queueLength >= maxQueue) return Promise.resolve({ error: "busy" });
    queueLength += 1;
    const run = chain.tail.then(task, task);
    chain.tail = run.then(
      () => undefined,
      () => undefined
    );
    return run.finally(() => {
      queueLength -= 1;
    });
  }

  function getLength() {
    return queueLength;
  }

  return { enqueue, getLength, maxQueue };
}
