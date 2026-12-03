# MY AI DRESS ROOM
Your Personal AI Virtual Dressing Room — เว็บไซต์ทดลองแต่งตัวด้วย AI ส่วนตัว

## เริ่มต้นใช้งาน (Windows 11)

### 1) Backend (FastAPI)
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 2) Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
```
เปิด http://localhost:3000

### 3) ทดลองแบบ Offline (ระยะที่ 1)
ยังไม่ต้องเชื่อม Google Drive — วางรูปไว้ใน `backend/storage/wardrobe/` ตามโฟลเดอร์
`07_MY_MODEL` (รูปหุ่น), `01_TOPS` … `06_ACCESSORIES` (เสื้อผ้า)
โหมดนี้ AI เป็น `mock` (คืนรูปหุ่นเดิม) เพื่อทดสอบ UI / Finish Look / Save

## ระยะที่ 2: เชื่อม Google Drive
1. Google Cloud Console → สร้าง Project → เปิด **Google Drive API**
2. สร้าง OAuth 2.0 Client ID ประเภท *Desktop app* → ดาวน์โหลดเป็น `backend/storage/client_secret.json`
3. สร้างโฟลเดอร์ `MY_AI_DRESS_ROOM` ใน Drive พร้อมโฟลเดอร์ย่อย 01–08 แล้วคัดลอก Folder ID ใส่ `DRIVE_ROOT_FOLDER_ID` ใน `.env`
4. `cd backend && python google_auth_setup.py` (ล็อกอินครั้งเดียว ได้ `token.json`)

## ระยะที่ 3: AI Virtual Try-On (Cloud GPU)
ตั้งค่า `.env`: `TRYON_PROVIDER=replicate`, `REPLICATE_API_TOKEN`, `REPLICATE_MODEL_VERSION` (เช่น IDM-VTON)
ระบบจะสวมเสื้อผ้าทีละชิ้น (เสื้อ → กางเกง/กระโปรง) ลงบนหุ่น
หมายเหตุ: โมเดล VTON ส่วนใหญ่รองรับเฉพาะเสื้อผ้า — รองเท้า/กระเป๋า/เครื่องประดับยังไม่ถูกนำไปประมวลผล

## API
| Method | Path | หน้าที่ |
|---|---|---|
| GET | `/api/wardrobe` | รายการหุ่นและเสื้อผ้าทุกหมวด |
| GET | `/api/image/{id}` | ส่งรูปภาพ (Drive หรือ local) |
| POST | `/api/finish-look` | ประมวลผล AI → คืน PNG และบันทึกลง `08_FINISH_LOOK` + SQLite |
