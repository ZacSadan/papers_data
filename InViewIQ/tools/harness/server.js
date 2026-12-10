// Local static server for the browser harness (http://localhost is a secure context, required by the Prompt API
// and WebGPU). Serves tools/harness/public at /, tools/pipeline at /pipeline, tools/models at /models-js,
// models/ at /models. Usage: node server.js [port]  (default 8765). Bound to 127.0.0.1 only.
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const MOUNTS = [['/pipeline/', path.join(ROOT, 'tools', 'pipeline')], ['/models-js/', path.join(ROOT, 'tools', 'models')],
                ['/models/', path.join(ROOT, 'models')], ['/', path.join(__dirname, 'public')]];
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
                '.onnx': 'application/octet-stream', '.wasm': 'application/wasm', '.txt': 'text/plain' };
const port = Number(process.argv[2] || 8765);
http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split('?')[0]);
  for (const [pre, dir] of MOUNTS) {
    if (!url.startsWith(pre)) continue;
    const f = path.normalize(path.join(dir, url.slice(pre.length) || 'index.html'));
    if (!f.startsWith(dir)) break;                                      // no path traversal
    if (fs.existsSync(f) && fs.statSync(f).isFile()) {
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream',
                           'Cross-Origin-Opener-Policy': 'same-origin', 'Cross-Origin-Embedder-Policy': 'credentialless' });
      return fs.createReadStream(f).pipe(res);
    }
  }
  res.writeHead(404); res.end('not found');
}).listen(port, '127.0.0.1', () => console.log(`harness on http://localhost:${port}/`));
