// Spoke's ticket router in the browser: tokenizer + transformer, no dependencies.
// Load router.json once, then call route(text) -> {intent, probs}.
(function (root) {
  const SPLIT = / ?[A-Za-z]+| ?\d| ?[^\sA-Za-z\d]+|\s+/g;  // same rule as the Python tokenizer

  function b64(s, Type) {
    const bin = typeof atob === "function" ? atob(s) : Buffer.from(s, "base64").toString("binary");
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new Type(bytes.buffer);
  }

  function loadTensors(doc) {
    const W = {};
    for (const [k, t] of Object.entries(doc.tensors)) {
      if (t.int8) {  // int8 weights, one scale per column: dequantize once at load
        const q = b64(t.int8, Int8Array), s = b64(t.scale, Float32Array), cols = t.shape[1];
        const w = new Float32Array(q.length);
        for (let i = 0; i < q.length; i++) w[i] = q[i] * s[i % cols];
        W[k] = { data: w, shape: t.shape };
      } else W[k] = { data: b64(t.f32, Float32Array), shape: t.shape };
    }
    return W;
  }

  function makeTokenizer(merges) {
    const rank = new Map();
    merges.forEach(([a, b], i) => rank.set(a + "," + b, 256 + i));
    const cache = new Map(), enc = new TextEncoder();
    function word(w) {
      if (cache.has(w)) return cache.get(w);
      let seq = Array.from(enc.encode(w));
      while (seq.length > 1) {
        let best = null, bestRank = Infinity;
        for (let i = 0; i + 1 < seq.length; i++) {
          const r = rank.get(seq[i] + "," + seq[i + 1]);
          if (r !== undefined && r < bestRank) { bestRank = r; best = [seq[i], seq[i + 1]]; }
        }
        if (!best) break;
        const out = [];
        for (let i = 0; i < seq.length; i++) {
          if (i + 1 < seq.length && seq[i] === best[0] && seq[i + 1] === best[1]) { out.push(bestRank); i++; }
          else out.push(seq[i]);
        }
        seq = out;
      }
      cache.set(w, seq);
      return seq;
    }
    return (text) => (text.match(SPLIT) || []).flatMap(word);
  }

  function matmul(x, T, w, n, m) {  // x: T x n, w: n x m
    const y = new Float32Array(T * m);
    for (let t = 0; t < T; t++)
      for (let i = 0; i < n; i++) {
        const v = x[t * n + i];
        if (v === 0) continue;
        for (let j = 0; j < m; j++) y[t * m + j] += v * w[i * m + j];
      }
    return y;
  }

  function layernorm(x, T, d, w, b) {
    const y = new Float32Array(T * d);
    for (let t = 0; t < T; t++) {
      let mu = 0, v = 0;
      for (let i = 0; i < d; i++) mu += x[t * d + i];
      mu /= d;
      for (let i = 0; i < d; i++) v += (x[t * d + i] - mu) ** 2;
      const inv = 1 / Math.sqrt(v / d + 1e-5);
      for (let i = 0; i < d; i++) y[t * d + i] = (x[t * d + i] - mu) * inv * w[i] + b[i];
    }
    return y;
  }

  function forward(W, cfg, ids) {
    const d = cfg.d, H = cfg.heads, hd = d / H, T = ids.length;
    let x = new Float32Array(T * d);
    for (let t = 0; t < T; t++)
      for (let i = 0; i < d; i++) x[t * d + i] = W.wte.data[ids[t] * d + i] + W.wpe.data[t * d + i];
    for (let l = 0; l < cfg.layers; l++) {
      const g = (n) => W[l + "." + n].data;
      const h = layernorm(x, T, d, g("ln1.w"), g("ln1.b"));
      const q = matmul(h, T, g("q"), d, d), k = matmul(h, T, g("k"), d, d), v = matmul(h, T, g("v"), d, d);
      const y = new Float32Array(T * d);
      for (let hh = 0; hh < H; hh++)
        for (let t = 0; t < T; t++) {
          const s = new Float32Array(t + 1);  // causal: only positions 0..t
          let mx = -Infinity;
          for (let u = 0; u <= t; u++) {
            let dot = 0;
            for (let i = 0; i < hd; i++) dot += q[t * d + hh * hd + i] * k[u * d + hh * hd + i];
            s[u] = dot / Math.sqrt(hd);
            mx = Math.max(mx, s[u]);
          }
          let sum = 0;
          for (let u = 0; u <= t; u++) { s[u] = Math.exp(s[u] - mx); sum += s[u]; }
          for (let u = 0; u <= t; u++)
            for (let i = 0; i < hd; i++) y[t * d + hh * hd + i] += (s[u] / sum) * v[u * d + hh * hd + i];
        }
      const o = matmul(y, T, g("o"), d, d);
      for (let i = 0; i < x.length; i++) x[i] += o[i];
      const h2 = layernorm(x, T, d, g("ln2.w"), g("ln2.b"));
      const f = matmul(h2, T, g("fc"), d, 4 * d), fb = g("fc.b");
      for (let i = 0; i < f.length; i++) {
        const z = f[i] + fb[i % (4 * d)];
        f[i] = 0.5 * z * (1 + Math.tanh(Math.sqrt(2 / Math.PI) * (z + 0.044715 * z * z * z)));
      }
      const pr = matmul(f, T, g("proj"), 4 * d, d), pb = g("proj.b");
      for (let i = 0; i < x.length; i++) x[i] += pr[i] + pb[i % d];
    }
    const hf = layernorm(x, T, d, W["lnf.w"].data, W["lnf.b"].data);
    const pooled = new Float32Array(d);
    for (let t = 0; t < T; t++) for (let i = 0; i < d; i++) pooled[i] += hf[t * d + i] / T;
    const n = W.head.shape[1], logits = matmul(pooled, 1, W.head.data, d, n);
    for (let j = 0; j < n; j++) logits[j] += W["head.b"].data[j];
    return logits;
  }

  function load(doc) {
    const W = loadTensors(doc), tokenize = makeTokenizer(doc.merges), cfg = doc.config;
    return function route(text) {
      const ids = tokenize(text).slice(0, cfg.ctx);
      if (ids.length === 0) return { intent: null, probs: [] };
      const z = forward(W, cfg, ids), mx = Math.max(...z);
      const e = Array.from(z, (v) => Math.exp(v - mx)), s = e.reduce((a, b) => a + b, 0);
      const probs = e.map((v) => v / s);
      return { intent: doc.intents[probs.indexOf(Math.max(...probs))], probs };
    };
  }

  const api = { load };
  if (typeof module !== "undefined") module.exports = api; else root.SpokeRouter = api;
})(this);
