#!/usr/bin/env python3
"""ดึงรูป Wikimedia มาเก็บใน repo (img/wm/ เป็น WebP) แล้วเปลี่ยนลิงก์ในเว็บให้ชี้ไฟล์ในเครื่อง
ทำไม: Wikimedia จำกัดการดึงรูปไปโชว์เว็บอื่น (HTTP 429) หน้าไหนมีรูปเยอะรูปจะหายเป็นแถบ
รันอัตโนมัติทุกครั้งที่ push ขึ้น main (.github/workflows/images.yml) ไม่ต้องรันเอง
- เขียนหน้าใหม่ใช้ URL Wikimedia ได้ตามปกติ (รวมถึง build_someday.py) เดี๋ยว CI แปลงให้
- ลิงก์เครดิต commons.wikimedia.org/wiki/File:... ไม่แตะ
- รูปที่ดึงไม่ได้ (429) จะคง URL เดิมไว้ รอบหน้าดึงใหม่"""
import re, sys, hashlib, pathlib, time, urllib.request, urllib.error, io
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'img' / 'wm'; OUT.mkdir(parents=True, exist_ok=True)
WM = re.compile(r"https://(?:thumb|upload)\.wikimedia\.org/wikipedia/commons/[^\"'\s)<>]+\.(?:jpe?g|png|gif|webp)", re.I)
TJS = re.compile(r"T\+'([^']+)'")
UA = {'User-Agent': 'travel-site-image-cache/1.0 (GitHub Actions; one-time copy of CC images)'}
def local_name(url):
    ext = 'webp'  # แปลงทุกรูปเป็น WebP ประหยัดที่
    stem = re.sub(r'[^A-Za-z0-9]+', '-', url.rsplit('/', 1)[-1].rsplit('.', 1)[0])[:60].strip('-')
    return f"{stem}-{hashlib.md5(url.encode()).hexdigest()[:8]}.{ext}"
def fetch(url, dest):
    req = urllib.request.Request(url, headers=UA)
    for i in range(8):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                if not r.headers.get('content-type', '').startswith('image/'): return 'not image'
                data = r.read()
            # แปลงเป็น WebP: รูปหัวหน้า (1920px) ย่อเหลือกว้าง 1600 · รูปอื่นเหลือ 1200 (เว็บกว้างสุด 780px พอสำหรับจอ retina)
            from PIL import Image, ImageOps
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
            if im.mode not in ('RGB', 'RGBA'): im = im.convert('RGBA' if im.mode in ('P', 'LA') else 'RGB')
            hero = '/1920px-' in url; mw = 1600 if hero else 1200
            if im.width > mw: im = im.resize((mw, round(im.height * mw / im.width)), Image.LANCZOS)
            b = io.BytesIO(); im.save(b, 'WEBP', quality=72 if hero else 70, method=6); data = b.getvalue()
            dest.write_bytes(data); return None
        except urllib.error.HTTPError as e:
            if e.code in (429, 503): time.sleep(min(15 * (i + 1), 90)); continue
            return f'HTTP {e.code}'
        except Exception as e: time.sleep(5); err = repr(e)
    return 'gave up (429)'
def main():
    files = [p for p in ROOT.rglob('*') if p.suffix in ('.html', '.js') and '.git' not in p.parts]
    failed, got, changed = [], 0, 0
    for f in files:
        s = f.read_text(); orig = s
        T = re.search(r"const T='([^']+)'", s) if f.name == 'trips.js' else None
        def sub(url):
            nonlocal got
            dest = OUT / local_name(url)
            if not dest.exists():
                err = fetch(url, dest); time.sleep(1.5)
                if err: failed.append((url, err)); return None
                got += 1
            return '/img/wm/' + dest.name
        s = WM.sub(lambda m: sub(m.group(0)) or m.group(0), s)
        if T: s = TJS.sub(lambda m: (lambda l: f"'{l}'" if l else m.group(0))(sub(T.group(1) + m.group(1))), s)
        if s != orig: f.write_text(s); changed += 1
    print(f'downloaded {got} · files changed {changed} · failed {len(failed)}')
    for u, e in failed: print('  ✗', e, u)
if __name__ == '__main__': main()
