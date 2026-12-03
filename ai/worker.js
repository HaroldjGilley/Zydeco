/* Memory Lane Coloring Studio drawing worker: runs the ONNX models off the main thread so the app stays responsive. */
self.importScripts("ort.wasm.min.js");
ort.env.logLevel = "error"; ort.env.wasm.numThreads = 1; ort.env.wasm.simd = true; ort.env.wasm.proxy = false;
ort.env.wasm.wasmPaths = new URL("./", self.location.href).href;
const S = {}, opts = { executionProviders: ["wasm"], graphOptimizationLevel: "all" };
self.onmessage = async (e) => {
  const m = e.data;
  if (m.type === "init") {
    try { S.draw = await ort.InferenceSession.create(m.draw, opts); S.face = await ort.InferenceSession.create(m.face, opts); S.seg = await ort.InferenceSession.create(m.seg, opts); self.postMessage({ type: "ready" }); }
    catch (err) { self.postMessage({ type: "initError", error: String((err && err.message) || err) }); }
    return;
  }
  try {
    const s = S[m.model], r = await s.run({ [m.input]: new ort.Tensor("float32", m.data, m.dims) }), outs = {}, bufs = [];
    for (const k of s.outputNames) { outs[k] = { data: r[k].data, dims: r[k].dims }; bufs.push(r[k].data.buffer); }
    self.postMessage({ type: "done", outs }, bufs);
  } catch (err) { self.postMessage({ type: "error", error: String((err && err.message) || err) }); }
};
