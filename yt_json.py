import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ۱. اتصال به API با کلید داخل فایل .env
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# ۲. گرفتن یادداشت ویدئو از خودت در ترمینال
note = input("یادداشت خام ویدئو را وارد کن: ")

# ۳. درخواست به جمینای با اجبار به فرمت JSON خالص
prompt = f"""
از روی این یادداشت یوتیوب برای کانال LAB 289، یک JSON با کلیدهای زیر بساز:
- title (عنوان جذاب و سئو شده)
- tags (لیست ۷ تگ مرتبط)
- description (توضیحات کوتاه و حرفه‌ای)

یادداشت: {note}
"""

response = client.models.generate_content(
    model="gemini-4-helium",
    contents=prompt,
    config=types.GenerateContentConfig(
        response_mime_type="application/json"
    )
)

# ۴. تبدیل متن JSON به دیکشنری واقعی پایتون
data = json.loads(response.text)

# ۵. چاپ تمیز عنوان و ذخیره کل نتیجه در فایل video_seo.json
print("\nعنوان پیشنهادی:", data["title"])

with open("video_seo.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("فایل video_seo.json با موفقیت ساخته شد!")
