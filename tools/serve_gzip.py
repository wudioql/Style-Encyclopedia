import http.server, socketserver, gzip, os, sys
ROOT=sys.argv[1]; PORT=int(sys.argv[2])
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a, directory=ROOT, **k)
    def do_GET(self):
        p=self.translate_path(self.path)
        if os.path.isdir(p): p=os.path.join(p,'index.html')
        if not os.path.exists(p): self.send_error(404); return
        body=open(p,'rb').read()
        if 'gzip' in self.headers.get('Accept-Encoding','') and p.endswith(('.html','.json','.js','.css')):
            body=gzip.compress(body); self.send_response(200); self.send_header('Content-Encoding','gzip')
        else: self.send_response(200)
        self.send_header('Content-Type', self.guess_type(p)); self.send_header('Content-Length', str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
with socketserver.ThreadingTCPServer(("127.0.0.1",PORT),H) as s: s.serve_forever()
