// Serves the built site (_site) at /cs329z-learning-notes/, the path it has on
// GitHub Pages, and answers a missing page with 404.html as GitHub Pages does.
import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { extname, join, normalize, resolve } from 'node:path';

const ROOT = resolve(import.meta.dirname, '../../_site');
const BASE = '/cs329z-learning-notes/';
const PORT = Number(process.env.PORT || 8765);
const TYPES = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.ico': 'image/x-icon', '.xml': 'application/xml',
  '.woff2': 'font/woff2', '.txt': 'text/plain; charset=utf-8',
};

async function file(path) {
  try {
    const info = await stat(path);
    return info.isDirectory() ? file(join(path, 'index.html')) : path;
  } catch {
    return null;
  }
}

createServer(async (req, res) => {
  const url = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (url === '/' || url === BASE.slice(0, -1)) {
    res.writeHead(301, { location: BASE }).end();
    return;
  }
  const rel = url.startsWith(BASE) ? normalize(url.slice(BASE.length)) : null;
  let path = rel !== null && !rel.startsWith('..') ? await file(join(ROOT, rel)) : null;
  if (path && !url.endsWith('/') && path.endsWith('index.html') && !rel.endsWith('index.html')) {
    res.writeHead(301, { location: url + '/' }).end();
    return;
  }
  const status = path ? 200 : 404;
  path ??= join(ROOT, '404.html');
  res.writeHead(status, { 'content-type': TYPES[extname(path)] || 'application/octet-stream' });
  res.end(await readFile(path));
}).listen(PORT, '127.0.0.1', () => console.log(`Serving ${ROOT} at http://127.0.0.1:${PORT}${BASE}`));
