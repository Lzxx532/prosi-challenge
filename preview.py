"""Local static preview with byte ranges so audio seeking works like GitHub Pages."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parent/'dist'
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT),**kwargs)
    def send_head(self):
        self.remaining=None
        path=Path(self.translate_path(self.path))
        header=self.headers.get('Range')
        if not header or not path.is_file():return super().send_head()
        m=re.fullmatch(r'bytes=(\d+)-(\d*)',header)
        size=path.stat().st_size
        if not m or int(m[1])>=size:
            self.send_response(416);self.send_header('Content-Range',f'bytes */{size}');self.end_headers();return None
        start=int(m[1]);end=min(int(m[2]) if m[2] else size-1,size-1)
        if end<start:self.send_error(416);return None
        f=path.open('rb');f.seek(start);self.remaining=end-start+1
        self.send_response(206);self.send_header('Content-Type',self.guess_type(str(path)))
        self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(self.remaining))
        self.send_header('Content-Range',f'bytes {start}-{end}/{size}');self.end_headers();return f
    def copyfile(self,source,output):
        if self.remaining is None:return super().copyfile(source,output)
        while self.remaining:
            chunk=source.read(min(self.remaining,65536))
            if not chunk:break
            output.write(chunk);self.remaining-=len(chunk)
if __name__=='__main__':
    print('ProSI preview: http://127.0.0.1:7862/',flush=True)
    ThreadingHTTPServer(('127.0.0.1',7862),Handler).serve_forever()
