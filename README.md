<div align="center">

# 🌿 Cassava AI

### ผู้ช่วยคัดกรองโรคใบมันสำปะหลังด้วย AI

เว็บแอปสำหรับอัปโหลดภาพใบมันสำปะหลัง รับผลการคัดกรองจากโมเดล YOLO และเรียนรู้อาการของแต่ละคลาสผ่านคู่มือประกอบ

<img src="https://img.shields.io/badge/Python-3.10-3776AB?logo=python&logoColor=white" alt="Python 3.10">
<img src="https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white" alt="FastAPI">
<img src="https://img.shields.io/badge/YOLOv5-image%20detection-9B59B6" alt="YOLOv5">

</div>

---

## ✨ ทำอะไรได้บ้าง

- อัปโหลดภาพใบมันสำปะหลังเพื่อให้โมเดลช่วยคัดกรอง
- แสดงภาพผลตรวจพร้อมกรอบและป้ายกำกับที่โมเดลตรวจพบ
- แสดงชื่อคลาส ความมั่นใจ และข้อมูลประกอบภาษาไทย
- เรียนรู้อาการเบื้องต้นผ่านคู่มือและแกลเลอรีตัวอย่าง
- รองรับ 5 คลาส:

| คลาส | รายละเอียด |
|---|---|
| **Healthy** | ใบมันสำปะหลังสุขภาพดี |
| **CBB** | โรคใบไหม้ |
| **CBSD** | โรคแผลขีดสีน้ำตาล |
| **CGM** | ความเสียหายจากไรเขียวมันสำปะหลัง |
| **CMD** | โรคใบด่าง |

> **หมายเหตุ:** ผลจาก AI ใช้เพื่อการคัดกรองและการเรียนรู้เบื้องต้นเท่านั้น ไม่ใช่การวินิจฉัยจากผู้เชี่ยวชาญ ควรตรวจสอบอาการในแปลงและปรึกษาเจ้าหน้าที่เกษตรเมื่อจำเป็น

## 🚀 เริ่มใช้งาน

### สิ่งที่ต้องมี

- Python 3.10
- ไฟล์โมเดล `model/best.pt` และโฟลเดอร์ `yolov5/` ในโปรเจกต์

### ติดตั้งและเปิดเว็บ

```bash
git clone https://github.com/NainutButter/Detect_Cassava_Disease_Class.git
cd Detect_Cassava_Disease_Class

python -m venv .venv
```

เปิดใช้งาน virtual environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

ติดตั้งแพ็กเกจและเริ่มเซิร์ฟเวอร์:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn main:app --reload
```

เปิดเว็บที่ <http://127.0.0.1:8000>
เอกสาร API แบบโต้ตอบอยู่ที่ <http://127.0.0.1:8000/docs>

## 🧭 หน้าต่าง ๆ ในเว็บ

| เส้นทาง | หน้า |
|---|---|
| `/Home` | หน้าแรกและภาพรวมคลาส |
| `/Detect` | อัปโหลดภาพเพื่อคัดกรอง |
| `/About` | ข้อมูลโครงการ |
| `/Healthy` | คู่มือใบสุขภาพดี |
| `/CBB` | คู่มือโรคใบไหม้ |
| `/CBSD` | คู่มือโรคแผลขีดสีน้ำตาล |
| `/CGM` | คู่มือไรเขียวมันสำปะหลัง |
| `/CMD` | คู่มือโรคใบด่าง |

## 🔌 Detection API

ส่งภาพเป็น `multipart/form-data` โดยใช้ชื่อฟิลด์ `file`:

```bash
curl -X POST http://127.0.0.1:8000/detectImage \
  -F "file=@path/to/cassava-leaf.jpg"
```

ตัวอย่างรูปแบบคำตอบ:

```json
{
  "image": "data:image/jpeg;base64,...",
  "labels": [
    ["CBB", "โรคใบไหม้ของมันสำปะหลัง", "คำแนะนำภาษาไทย", 0.94]
  ]
}
```

แต่ละรายการใน `labels` มีรูปแบบ `[ชื่อคลาส, ชื่อภาษาไทย, คำแนะนำ, confidence]` หากไม่พบคลาส ระบบจะส่งรายการ `labels` ว่างกลับมา

## ⚙️ ข้อจำกัดการอัปโหลด

กำหนดค่าได้ผ่าน environment variables โดยค่าต้องเป็นจำนวนเต็มบวก:

| ตัวแปร | ค่าเริ่มต้น | ความหมาย |
|---|---:|---|
| `MAX_IMAGE_UPLOAD_BYTES` | `10485760` | ขนาดไฟล์สูงสุด 10 MiB |
| `MAX_IMAGE_PIXELS` | `12000000` | จำนวนพิกเซลสูงสุดของภาพ |

ไฟล์ที่เกินขนาดอัปโหลดจะได้สถานะ `413`; ภาพที่อ่านไม่ได้หรือเกินจำนวนพิกเซลจะได้สถานะ `400`

## 🧪 ทดสอบ

```bash
python -m unittest discover -s tests -v
```

## 🧰 เทคโนโลยี

- **FastAPI** สำหรับเว็บแอปและ REST API
- **YOLOv5 / PyTorch** สำหรับตรวจจับภาพ
- **Pillow** สำหรับตรวจสอบและประมวลผลภาพ
- HTML, CSS และ JavaScript สำหรับหน้าเว็บ

## 📁 โครงสร้างโปรเจกต์

```text
.
├── cassava/
│   ├── api/                 # Detection API
│   ├── presentation/        # Routes, templates, styles และภาพประกอบ
│   └── services/            # Image validation และ model inference
├── model/
│   └── best.pt              # น้ำหนักโมเดล
├── tests/                   # Automated tests
├── yolov5/                  # YOLOv5 code ที่ใช้โหลดโมเดล
├── main.py                  # จุดเริ่มต้นของแอป
├── requirements.txt
├── Dockerfile
└── Procfile
```

---

<div align="center">

สร้างขึ้นเพื่อสนับสนุนการเรียนรู้และการคัดกรองสุขภาพใบมันสำปะหลัง 🌱

</div>
# Detect_Cassava_Disease_Class
