"""Local practice API. Provided infrastructure; not part of the exercise."""
import argparse
import json
import math
import struct
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

COLORS = {'red': (205,48,48), 'blue': (48,95,205), 'green': (38,147,82),
          'white': (255,255,255), 'orange': (238,134,30)}
LANDMARKS = [
    {'id':'park-3','name':'Bay Park','coordinate':[-122.392,37.781],'kind':'park'},
    {'id':'cafe-1','name':'Harbor Cafe','coordinate':[-122.393,37.781],'kind':'cafe'},
    {'id':'park-1','name':'Hill Park','coordinate':[-122.394,37.781],'kind':'park'},
    {'id':'park-2','name':'Market Park','coordinate':[-122.420,37.790],'kind':'park'},
]


def valid_point(point):
    return (isinstance(point, list) and len(point) == 2 and
            all(type(v) in (float,int) and math.isfinite(v) for v in point) and
            -180 <= point[0] <= 180 and -90 <= point[1] <= 90)


def validate(payload):
    if not isinstance(payload, dict):
        raise ValueError('Expected an object')
    markers, paths = payload.get('markers', []), payload.get('paths', [])
    if not isinstance(markers,list) or not isinstance(paths,list) or not (markers or paths):
        raise ValueError('Expected at least one marker or path')
    for marker in markers:
        if (not isinstance(marker,dict) or not valid_point(marker.get('coordinate')) or
                marker.get('color') not in COLORS or not isinstance(marker.get('label',''),str)):
            raise ValueError('Invalid marker')
    for path in paths:
        if (not isinstance(path,dict) or not isinstance(path.get('coordinates'),list) or
                len(path['coordinates']) < 2 or not all(valid_point(p) for p in path['coordinates']) or
                path.get('color') not in COLORS):
            raise ValueError('Invalid path')
    return markers, paths


def png_for(payload):
    markers, paths = validate(payload)
    points = [m['coordinate'] for m in markers] + [p for path in paths for p in path['coordinates']]
    lowx, highx = min(p[0] for p in points), max(p[0] for p in points)
    lowy, highy = min(p[1] for p in points), max(p[1] for p in points)
    w = h = 240
    img = bytearray((232,237,240) * (w*h))
    def xy(p):
        x = 120 if highx == lowx else round(15 + 210*(p[0]-lowx)/(highx-lowx))
        y = 120 if highy == lowy else round(225 - 210*(p[1]-lowy)/(highy-lowy))
        return x,y
    def dot(x,y,c,r):
        for yy in range(max(0,y-r),min(h,y+r+1)):
            for xx in range(max(0,x-r),min(w,x+r+1)):
                if (xx-x)**2+(yy-y)**2 <= r*r:
                    i=3*(yy*w+xx); img[i:i+3]=bytes(c)
    for path in paths:
        for a,b in zip(path['coordinates'],path['coordinates'][1:]):
            x,y=xy(a); u,v=xy(b); n=max(abs(u-x),abs(v-y),1)
            for i in range(n+1):
                dot(round(x+(u-x)*i/n),round(y+(v-y)*i/n),COLORS[path['color']],2)
    for m in markers:
        x,y=xy(m['coordinate']); dot(x,y,(40,40,40),6); dot(x,y,COLORS[m['color']],4)
    def chunk(name,data):
        return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
    raw=b''.join(b'\0'+bytes(img[i*w*3:(i+1)*w*3]) for i in range(h))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')


class Handler(BaseHTTPRequestHandler):
    def send(self,status,body,content_type):
        self.send_response(status); self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    def send_json(self,status,data):
        self.send(status,json.dumps(data).encode(),'application/json')
    def do_GET(self):
        url=urlsplit(self.path)
        if url.path!='/landmarks':
            return self.send_json(404,{'error':'Unknown endpoint'})
        kind=parse_qs(url.query).get('kind',[None])[0]
        if kind not in (None,'park','cafe'):
            return self.send_json(400,{'error':'Unknown kind'})
        self.send_json(200,{'landmarks':[l for l in LANDMARKS if kind is None or l['kind']==kind]})
    def do_POST(self):
        if urlsplit(self.path).path!='/map.png':
            return self.send_json(404,{'error':'Unknown endpoint'})
        try:
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':
                raise ValueError('Expected JSON content type')
            data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            png=png_for(data)
        except (ValueError,TypeError,KeyError,OverflowError) as exc:
            return self.send_json(400,{'error':str(exc)})
        self.send(200,png,'image/png')
    def log_message(self,format,*args):
        pass

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8765)
    args=parser.parse_args()
    print(f'Map service on http://127.0.0.1:{args.port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
