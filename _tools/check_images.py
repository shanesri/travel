#!/usr/bin/env python3
"""เช็กรูปทุกรูปบนเว็บว่าโหลดได้จริง: python3 _tools/check_images.py [--net]
ไม่ใส่ --net = เช็กแบบออฟไลน์ (รูปแบบ URL, ความกว้างมาตรฐาน, path hash, ไฟล์ในเครื่องมีจริง)
ใส่ --net = ยิงไปเช็กทุก URL จริง (ช้า เว้น 1 วิ/รูป ไม่ให้โดน Wikimedia บล็อก)"""
import re, sys, hashlib, urllib.parse, urllib.request, pathlib, time, json
ROOT = pathlib.Path(__file__).resolve().parent.parent
STD = {20,40,60,120,250,330,500,960,1280,1920,3840}
WM = re.compile(r"https://(thumb|upload)\.wikimedia\.org/wikipedia/commons/[^\"'\s)<>]+")
LOCAL = re.compile(r'''(?:src|href)=["']((?:\.\./)*img/[^"']+)["']''')
def urls():
    for f in sorted(ROOT.rglob('*')):
        if f.suffix not in ('.html', '.js', '.py') or '.git' in f.parts or f.name == 'check_images.py': continue
        s = f.read_text(errors='ignore')
        for m in WM.finditer(s):
            if not m.group(0).endswith('/thumb/'): yield f, m.group(0)
        if f.name == 'trips.js':
            T = re.search(r"const T='([^']+)'", s)
            if T:
                for m in re.finditer(r"T\+'([^']+)'", s): yield f, T.group(1) + m.group(1)
        for m in LOCAL.finditer(s): yield f, ('local', (f.parent / m.group(1)).resolve())
def offline(f, u):
    if isinstance(u, tuple): return None if u[1].exists() else 'ไม่มีไฟล์ ' + str(u[1])
    host = u.split('/')[2]; parts = u.split('/commons/')[1].split('/')
    if parts[0] == 'thumb':
        if len(parts) < 5: return 'URL thumb ไม่ครบ'
        w = re.match(r'(\d+)px-', parts[4])
        if not w or int(w.group(1)) not in STD: return 'ความกว้างไม่ใช่ขนาดมาตรฐาน (ใช้ได้แค่ %s)' % sorted(STD)
        h1, h2, name = parts[1:4]
    else:
        if host == 'thumb.wikimedia.org': return 'ไฟล์ต้นฉบับต้องใช้ upload.wikimedia.org ไม่ใช่ thumb'
        h1, h2, name = parts[0:3]
    md = hashlib.md5(urllib.parse.unquote(name).encode()).hexdigest()
    if (h1, h2) != (md[0], md[:2]): return 'path hash ผิด (ควรเป็น %s/%s) ชื่อไฟล์น่าจะพิมพ์ผิด' % (md[0], md[:2])
def online(u):
    if isinstance(u, tuple): return None
    req = urllib.request.Request(u, headers={'User-Agent': 'travel-site-image-check/1.0 (GitHub Actions)', 'Referer': 'https://travel.shanesri.com/'})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                ct = r.headers.get('content-type', '')
                return None if ct.startswith('image/') and r.geturl() == u else 'ไม่ใช่รูป (%s %s)' % (ct, r.geturl())
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(10 * (i + 1)); continue
            body = e.read(300).decode(errors='ignore').replace('\n', ' ')
            return 'HTTP %s %s' % (e.code, body[:160])
        except Exception as e: return repr(e)[:160]
    return 'HTTP 429 ตลอด'
if __name__ == '__main__':
    net = '--net' in sys.argv; bad = 0; seen = {}
    allu = list(urls())
    for f, u in allu:
        key = str(u)
        if key not in seen:
            err = offline(f, u)
            if not err and net: err = online(u); time.sleep(1)
            seen[key] = err
        if seen[key]: bad += 1; print('✗', f.relative_to(ROOT), '|', seen[key], '|', key)
    print(('ok' if not bad else 'BAD %d' % bad), len(seen), 'unique images')
    sys.exit(1 if bad else 0)
