# Travel — Shane & Poon

แพลนเที่ยวของเราสองคน (เว็บ: travel.shanesri.com)

- `index.html` หน้ารวม: Next up / แยกปี (สถิติต่อปีคำนวณเอง) / Upcoming / Previous / Someday
- `trips.js` **ข้อมูลทริปทั้งหมด** — เพิ่มทริปใหม่แค่เพิ่ม 1 ก้อนในไฟล์นี้ แล้วสร้างโฟลเดอร์ชื่อเดียวกับ `slug`
- โฟลเดอร์ละทริป: `sichuan/` `philippines/` `bali/` `zhangjiajie/` `act/` `japan-2028/` `perhentian-2028/` `xinjiang-2028/` `lipe-2028/`
- `travel.css` `travel.js` ใช้ร่วมกันทุกหน้า

ทุกหน้าตั้ง `noindex` ไว้ ไม่ให้ Google ค้นเจอ

## ตัวเลขหลักแก้ที่ trips.js ที่เดียว
การ์ดหน้าแรกและกล่องสรุปบนหน้าย่อยอ่านจาก `trips.js` (หน้าย่อยผูกด้วย `<body data-slug>` + `data-t="..."`)
- ทริปมีวัน (`TRIPS`): `when` (ช่วงวันบนหัวเรื่อง), `days`, `cost` (กล่องงบ ~XXk), `start` (นับถอยหลัง)
- ทริป Someday (`SOMEDAY`): `days`, `price`, `peak`, `budgetMin` / `budgetMax` (กล่องรวมทั้งทริป + ตกคนละ)
- ทริป Someday ใช้ `months` (เลขเดือน 1–12 ที่เหมาะจะไป) วาดไทม์ไลน์หน้าแรก · ถ้าแก้ `peak` ต้องแก้ `months` ให้ตรงกัน
- ที่ยังต้องแก้ในหน้าย่อยเอง: ตารางแตกงบรายข้อ, ตารางรายวัน, ไฮไลต์ และกล่อง "รวมทั้งทริป" ของทริปที่มีวัน (เป็นยอดรวมของตาราง)

## Someday pages
หน้า Someday ทุกหน้า + บล็อก `window.SOMEDAY` ใน `trips.js` สร้างจาก `_tools/build_someday.py`
- เพิ่มทริป: ใส่ `dict(slug=...)` ในลิสต์ `TRIPS` + เลขเดือนใน `MONTHS` แล้วรัน `python3 _tools/build_someday.py` (ต้องขึ้น "ok N")
- แถว `money` ต้องรวมได้เท่ากับ `budgetMin` / `budgetMax` ไม่งั้นสคริปต์ฟ้อง
- ลบทริป: เอา dict กับ MONTHS ออก แล้ว `git rm -r <slug>`

## รูป (กันรูปหาย)
- Wikimedia จำกัดการดึงรูปไปโชว์เว็บอื่น (HTTP 429) หน้าที่มีรูปเยอะเลยหายเป็นแถบ → รูปทั้งหมดเก็บไว้ใน `img/wm/` เป็น WebP (รูปหัวหน้ากว้าง 1600 · รูปอื่น 1200) รวม ~60 MB
- เขียนหน้าใหม่ใส่ URL `thumb.wikimedia.org/.../1280px-...` ได้ตามปกติ (build_someday.py ก็ด้วย) ทุกครั้งที่ push ขึ้น main GitHub Actions (`localize-images`) จะดึงรูปมาเก็บแล้วเปลี่ยนลิงก์ให้เอง แล้ว commit กลับมา → **ก่อนแก้ครั้งต่อไปต้อง `git pull` ก่อนเสมอ**
- ความกว้างรูป thumb ต้องเป็นขนาดมาตรฐานเท่านั้น: 120 250 330 500 960 1280 1920 (ขนาดอื่นได้ 400)
- เช็กรูปก่อน push: `python3 _tools/check_images.py` (ต้องขึ้น "ok") · เช็กยิงจริง: `--net`
- ลิงก์เครดิต `commons.wikimedia.org/wiki/File:...` ไม่ต้องแตะ
