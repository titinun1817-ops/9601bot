# คลิปโปรรถมือสอง คันละคลิป (493 / 9950 / 1701)

ข้อความ เวลา และช็อตของทุกคันอยู่ใน `cars.js` ไฟล์เดียว ฟุตเทจอยู่ใน Google Drive ไม่ได้เก็บในรีโป

    node extract.cjs <footage> <frames> [car]        # footage: v493/ v9950/ v1701/
    node render.cjs <car> <frames> <out> at 3.2,10   # ภาพนิ่งไว้ตรวจ
    node render.cjs <car> <frames> <out> <k> <n>     # รัน k=0..n-1 พร้อมกัน
    python3 mix.py <car> vo/<car>.mp3 mix.wav
    bash master.sh <out> clip.mp4 mix.wav

เวอร์ชันน่ารัก: ใส่ `STYLE=cute` หน้า `node render.cjs` (ใช้ `clip_cute.html`) และเติม `cute` ท้ายคำสั่ง `mix.py`
