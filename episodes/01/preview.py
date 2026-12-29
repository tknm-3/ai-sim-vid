"""Read-only, single-directory screener for an authenticated Cloud preview port."""
import mimetypes,re,sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path

class Watch(BaseHTTPRequestHandler):
    def do_GET(self):
        name=urlsplit(self.path).path[1:] or 'index.html'
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]+',name):
            return self.send_error(404)
        file=out/name
        if not file.is_file() or file.is_symlink():return self.send_error(404)
        size=file.stat().st_size
        r=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers.get('Range',''))
        a,b=0,size-1
        if r:
            a=int(r[1])
            b=min(b,int(r[2] or b))
            if a>b:return self.send_error(416)
        self.send_response(206 if r else 200)
        if r:self.send_header('Content-Range',f'bytes {a}-{b}/{size}')
        self.send_header('Content-Type',mimetypes.guess_type(name)[0] or 'application/octet-stream')
        self.send_header('Content-Length',b-a+1)
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Cache-Control','private, no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        if self.command=='HEAD':return
        with file.open('rb') as f:
            f.seek(a)
            try:
                while a<=b:
                    block=f.read(min(65536,b-a+1))
                    if not block:break
                    self.wfile.write(block)
                    a+=len(block)
            except (BrokenPipeError,ConnectionResetError):pass
    do_HEAD=do_GET

if __name__=='__main__':
    out=Path(sys.argv[1]).resolve(strict=True)
    assert (out/'index.html').is_file()
    ThreadingHTTPServer(('0.0.0.0',3000),Watch).serve_forever()
