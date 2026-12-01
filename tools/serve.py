import http.server, socketserver, os, sys, mimetypes, urllib.request, urllib.error

mimetypes.add_type('image/svg+xml', '.svg')
mimetypes.add_type('font/woff2', '.woff2')
mimetypes.add_type('text/javascript', '.js')
mimetypes.add_type('text/css', '.css')
mimetypes.add_type('image/webp', '.webp')

# The itch build keeps its art, fonts and music on the CDN; only index.html,
# js/freelance.js, the css and the flags were downloaded locally. Serve those
# locally and stream everything else from the same upload dir, so the game
# looks right without mirroring 1,700 files.
CDN = os.environ.get('FREELANCE_CDN',
    'https://html-classic.itch.zone/html/19553766-2555880').rstrip('/')
ROOT = sys.argv[2] if len(sys.argv) > 2 else 'game'
os.chdir(ROOT)

CACHE = {}

class H(http.server.SimpleHTTPRequestHandler):
    def guess_type(self, path):
        ext = os.path.splitext(path)[1].lower()
        m = {'.svg': 'image/svg+xml', '.js': 'text/javascript', '.css': 'text/css',
             '.webp': 'image/webp', '.woff2': 'font/woff2',
             '.html': 'text/html; charset=utf-8', '.json': 'application/json'}
        if ext in m:
            return m[ext]
        return super().guess_type(path)

    def log_message(self, *a):
        pass

    def send_head(self):
        path = self.translate_path(self.path)
        if os.path.exists(path) or os.path.isdir(path):
            return super().send_head()
        rel = self.path.lstrip('/').split('?')[0]
        if not rel or rel.startswith('..'):
            return super().send_head()
        return self._from_cdn(rel)

    def _from_cdn(self, rel):
        query = self.path.split('?', 1)[1] if '?' in self.path else ''
        url = CDN + '/' + rel + ('?' + query if query else '')
        if url in CACHE:
            body, ctype = CACHE[url]
        else:
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=20) as r:
                    body = r.read()
                    ctype = r.headers.get('Content-Type', 'application/octet-stream')
            except Exception:
                self.send_error(404, 'Not found locally or on the CDN')
                return None
            if len(body) < 4_000_000:
                CACHE[url] = (body, ctype)
        if ctype.startswith('text/') or ctype.endswith('xml') or ctype == 'application/json':
            ctype = ctype.split(';')[0] + '; charset=utf-8'
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'public, max-age=3600')
        self.end_headers()
        return body

    def do_GET(self):
        # favicon：本地没有这个文件，CDN 也没有，直接给个空图标，避免控制台 404 噪音
        if self.path.split('?')[0].endswith('/favicon.ico'):
            ico = bytes.fromhex(
                '00000100010001010000010018003000000016000000'
                '2800000001000000020000000100180000000000040000'
                '00000000000000000000000000000000'
            )
            self.send_response(200)
            self.send_header('Content-Type', 'image/x-icon')
            self.send_header('Content-Length', str(len(ico)))
            self.end_headers()
            self.wfile.write(ico)
            return
        body = self.send_head()
        if body is None:
            return
        if isinstance(body, bytes):
            self.wfile.write(body)
            return
        try:
            self.copyfile(body, self.wfile)
        finally:
            body.close()

socketserver.TCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer(('127.0.0.1', int(sys.argv[1])), H) as httpd:
    print(f'serving {os.getcwd()} on http://127.0.0.1:{sys.argv[1]}/  (missing files streamed from {CDN})', flush=True)
    httpd.serve_forever()
