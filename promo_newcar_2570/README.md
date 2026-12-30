# โปรป้ายแดงแยกคัน (สไตล์น่ารัก)
4 คลิป 9:16 ตัดใหม่จากฟุตเทจเดือน ธ.ค. ไฟล์อยู่ใน `out/` แคปชันใน `caption.txt` แผนงานใน `boards/`

ตัวเลขโปรมาจากคลิปเดือน ธ.ค. ต้องยืนยันก่อนโพสต์: MU-X 169,000 / 0.99%, SPACE CAB 29,000, NLR 39,000 และของแถม

ทำซ้ำ (ใน `src/`, ฟุตเทจดิบไม่ได้เก็บใน repo): ตั้ง `WORK` เป็นโฟลเดอร์ที่มี `foot/*.mov`, `nlr/*.mov`, `hlg.cube`
1. `node times.cjs > $WORK/times.json`
2. `python3 plate.py` (เบลอป้ายทะเบียน NLR) แล้ว `python3 foot.py <mux|spc|cab4|nlr>`
3. `python3 mix.py <clip>` แล้ว `./final.sh <clip> <ชื่อไฟล์>`

`sheet.py` ดูตัวอย่างเฟรมก่อนเรนเดอร์จริง
