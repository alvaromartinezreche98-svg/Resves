"""Serves the staged site the way Vercel will (vercel.json): clean URLs (/x/ → /x/index.html),
/x → /x/ (308, trailingSlash), every missing URL gets /404.html with status 404, the headers
from vercel.json, gzip for text. Preview only.
usage: python3 tools/serve.py <staged-dir> [port]
"""
import gzip, json, mimetypes, pathlib, re, sys
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote, urlsplit

ROOT = pathlib.Path(sys.argv[1]).resolve()
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8100
CONF = json.loads((ROOT / 'vercel.json').read_text())
RULES = [(re.compile('^' + re.sub(r'\(\.\*\)', '(.*)', r['source']) + '$'), r['headers']) for r in CONF.get('headers', [])]
mimetypes.add_type('font/woff2', '.woff2'); mimetypes.add_type('image/webp', '.webp'); mimetypes.add_type('text/javascript', '.js')
TEXT = ('text/', 'application/json', 'image/svg+xml', 'application/xml')

class H(BaseHTTPRequestHandler):
    server_version = 'preview'
    def log_message(self, *a): pass
    def resolve(self, path):
        f = (ROOT / path.lstrip('/')).resolve()
        if ROOT not in f.parents and f != ROOT: return None
        if f.is_dir():
            f = f / 'index.html'
        return f if f.is_file() else None
    def send(self, status, f, path, head_only):
        body = f.read_bytes()
        ctype = mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
        if ctype.startswith('text/') or ctype == 'image/svg+xml': ctype += '; charset=utf-8'
        rng = re.match(r'bytes=(\d*)-(\d*)$', self.headers.get('Range', '') or '')
        if rng and status == 200 and not ctype.startswith(TEXT):   # byte ranges, as Vercel serves media (seeking / looping)
            a, b = rng.groups(); n = len(body)
            start = int(a) if a else max(0, n - int(b)); end = int(b) if (a and b) else n - 1
            end = min(end, n - 1); body = body[start:end + 1]; status = 206
            self.send_response(206); self.send_header('Content-Range', f'bytes {start}-{end}/{n}')
        else:
            self.send_response(status)
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Type', ctype)
        for rx, hs in RULES:
            if rx.match(path):
                for h in hs: self.send_header(h['key'], h['value'])
        if ctype.startswith(TEXT) and 'gzip' in self.headers.get('Accept-Encoding', '') and len(body) > 1024:
            body = gzip.compress(body, 6); self.send_header('Content-Encoding', 'gzip'); self.send_header('Vary', 'Accept-Encoding')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if not head_only: self.wfile.write(body)
    def handle_any(self, head_only):
        path = unquote(urlsplit(self.path).path)
        q = urlsplit(self.path).query
        try:   # re-read on every request: a new stage's redirects apply without a restart
            conf = json.loads((ROOT / 'vercel.json').read_text())
        except (OSError, ValueError):
            conf = CONF
        for r in conf.get('redirects', []):
            src = r['source'].rstrip('/') or '/'
            if (path.rstrip('/') or '/') == src:
                self.send_response(308 if r.get('permanent') else 307); self.send_header('Location', r['destination']); self.send_header('Content-Length', '0'); self.end_headers(); return
        f = self.resolve(path)
        last = path.rsplit('/', 1)[-1]
        if CONF.get('trailingSlash') and not path.endswith('/') and '.' not in last and (ROOT / path.lstrip('/')).is_dir():
            self.send_response(308); self.send_header('Location', path + '/' + ('?' + q if q else '')); self.send_header('Content-Length', '0'); self.end_headers(); return
        if f: return self.send(200, f, path, head_only)
        self.send(404, ROOT / '404.html', path, head_only)
    def do_GET(self): self.handle_any(False)
    def do_HEAD(self): self.handle_any(True)

if __name__ == '__main__':
    print(f'serving {ROOT} on http://127.0.0.1:{PORT}/', flush=True)
    ThreadingHTTPServer(('0.0.0.0', PORT), H).serve_forever()
