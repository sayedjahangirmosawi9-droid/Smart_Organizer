import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ۱. اتصال امن به Gemini API با کلید داخل .env
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# ۲. بررسی درایو شبکه و گرفتن ورودی
base_dir = Path(r"Z:\LAB 289")
if not base_dir.exists():
    print("خطا: درایو شبکه Z:\\LAB 289 در دسترس نیست!")
    exit()

project_name = input("نام پوشه پروژه داخل Z:\\LAB 289 (مثلاً Statik 1): ").strip()
topic = input("موضوع اصلی ویدئو برای تولید ۳ ایده Shorts/Reels: ").strip()

# ۳. پرامپت ساخت‌یافته برای خروجی JSON خالص
prompt = f"""
برای کانال یوتیوب و اینستاگرام «LAB 289» (آموزش مهندسی، مکانیک، استاتیک، پایتون و اتوماسیون صنعتی)،
بر اساس موضوع زیر، دقیقاً ۳ ایده و سناریوی کوتاه (۳۰ تا ۴۵ ثانیه‌ای) برای YouTube Shorts و Instagram Reels بساز.

موضوع: {topic}

خروجی را دقیقاً به صورت یک JSON با این ساختار برگردان:
{{
  "shorts": [
    {{
      "title": "عنوان کوتاه و جذاب",
      "hook": "جمله قلاب ۳ ثانیه اول برای نگه داشتن مخاطب",
      "script": "متن کامل گفتاری کوتاه با زمان‌بندی [0-5s] ...",
      "visual_idea": "پیشنهاد تصویر یا انیمیشن ساده برای پس‌زمینه",
      "caption": "کپشن کوتاه به همراه ۵ هشتگ مرتبط"
    }}
  ]
}}
"""

# ۴. ارسال درخواست با سوییچ خودکار بین مدل‌های جدید
models_to_try = ["gemini-4-neon", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
response = None

print("\nدر حال تولید ۳ ایده و سناریوی Shorts/Reels...")
for model_name in models_to_try:
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        print(f"پاسخ با موفقیت از مدل {model_name} دریافت شد!")
        break
    except Exception:
        print(f"مدل {model_name} در دسترس نبود، تلاش با مدل بعدی...")

if response is None:
    print("خطا: هیچ‌کدام از مدل‌ها الان پاسخ ندادند. یک دقیقه دیگر دوباره تلاش کن.")
    exit()

# ۵. نمایش پیش‌نمایش و تأیید نهایی (Human-in-the-Loop)
data = json.loads(response.text)

print("\n" + "=" * 50)
for i, item in enumerate(data["shorts"], start=1):
    print(f"ایده {i}: {item['title']}")
    print(f"قلاب (Hook): {item['hook']}")
    print(f"سناریو: {item['script']}")
    print(f"پیشنهاد بصری: {item['visual_idea']}")
    print("-" * 50)

choice = input("تأیید می‌کنی در پوشه پروژه روی Z:\\ ذخیره شود؟ (y/n): ").strip().lower()
if choice == "y":
    output_dir = base_dir / project_name / "ready_to_upload"
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "shorts_ideas.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"ذخیره شد! مسیر فایل: {json_path}")
else:
    print("لغو شد؛ فایلی ذخیره نشد.")