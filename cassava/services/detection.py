import base64
from collections.abc import Callable
from io import BytesIO
from typing import Any

from PIL import Image, UnidentifiedImageError

from cassava.config import MAX_IMAGE_PIXELS


class InvalidImageError(ValueError):
    pass


DISEASE_DETAILS = {
    "Healthy": {
        "name_th": "ใบมันสำปะหลังที่แข็งแรง",
        "treatment": "ไม่มีการดูแลรักษาที่จำเป็น",
    },
    "CBSD": {
        "name_th": "โรคแผลขีดสีน้ำตาล",
        "treatment": "CBSD มีการใช้เครื่องมือในการจัดการยังคงมีการสำรวจเพื่อควบคุม และความคืบหน้ายังช้า จำเป็นต้องมีการพัฒนามันสำปะหลังให้ต้านทานทั้ง CMD และ CBSD",
    },
    "CGM": {
        "name_th": "โรคไรเขียวมันสำปะหลัง",
        "treatment": "ควรใช้มาตรการเชิงปฏิบัติเพื่อป้องกันการแพร่กระจายต่อไป เมื่อใดก็ตามที่พันธุ์มันสำปะหลังถูกย้ายระหว่างประเทศ ควรใช้พันธุ์ต้นมันสำปะหลังที่ผ่านการทดสอบเชื้อโรคที่ปลูกในอาหารปลอดเชื้อ ตามแนวทางทางเทคนิคของ FAO/IBPGR เพื่อการเคลื่อนย้ายเชื้อพันธุ์มันสำปะหลังอย่างปลอดภัย",
    },
    "CMD": {
        "name_th": "โรคใบด่างบนมันสำปะหลัง",
        "treatment": "หากพบมันสำปะหลังที่แสดงอาการมากกว่า 10 ต้นต่อไร่ ควรทำการถอนทำลายต้นมันสำปะหลังทิ้งทั้งแปลง จากนั้นทำการฝังกลบในหลุมลึกไม่น้อยกว่า 2–3 เมตร ราดด้วยสารกำจัดวัชพืช อะมีทรีน 80% WG และกลบด้วยดินหนาไม่น้อยกว่า 0.5 เมตร ทำการพ่นด้วยสารฆ่าแมลงเพื่อกำจัดแมลงหวี่ขาวยาสูบ ด้วยสารเคมี  อิมิดาโคลพริด 70 % WG อัตรา 12 กรัมต่อน้ำ 20 ลิตร หรือ ไดโนฟูแรน 10% SL อัตรา 20 มิลลิลิตร ต่อน้ำ 20 ลิตร หรือ ไทอะมีโทแซม 25% WG อัตรา 12 กรัมต่อน้ำ 20 ลิตร บนต้นมันสำปะหลังในแปลงที่พบอาการใบด่าง และแปลงข้างเคียง",
    },
    "CBB": {
        "name_th": "โรคใบไหม้ของมันสำปะหลัง",
        "treatment": "เลือกใช้ท่อนพันธุ์ที่ปราศจากโรคใบไหม้ เตรียมแปลงปลูกให้มีการระบายน้ำที่ดี วางระยะปลูกให้เหมาะสมไม่ควรปลูกหนาแน่นเกินไป กำจัดชิ้นส่วนมันสำปะหลังที่เป็นโรคออกจากแปลง",
    },
    "none": {
        "name_th": "ไม่สามารถตรวจจับได้",
        "treatment": "โปรดอัพโหลดรูปใหม่",
    },
}


def run_detection(image_contents: bytes, model: Callable[..., Any]) -> dict[str, Any]:
    try:
        image = Image.open(BytesIO(image_contents))
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise InvalidImageError("Uploaded file is not a valid image") from error

    if image.width * image.height > MAX_IMAGE_PIXELS:
        raise InvalidImageError("Image dimensions exceed the allowed limit")

    try:
        image.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise InvalidImageError("Uploaded file is not a valid image") from error

    results = model(image, size=640)
    results.render()

    rendered_image = Image.fromarray(results.ims[0])
    image_buffer = BytesIO()
    rendered_image.save(image_buffer, format="jpeg")
    encoded_image = base64.b64encode(image_buffer.getvalue()).decode("utf-8")

    detections = (
        results.pandas()
        .xyxy[0]
        .groupby("name")[["confidence"]]
        .max()
        .reset_index()
        .values.tolist()
    )
    labels = []
    for class_name, confidence in detections:
        details = DISEASE_DETAILS.get(class_name, DISEASE_DETAILS["none"])
        labels.append([class_name, details["name_th"], details["treatment"], confidence])

    return {
        "image": f"data:image/jpeg;base64,{encoded_image}",
        "labels": labels,
    }
