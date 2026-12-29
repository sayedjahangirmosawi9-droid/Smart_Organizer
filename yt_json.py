import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ۱. اتصال امن به Gemini با کلید داخل .env
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# ۲. پوشه مخصوص محتواهای تأییدشده برای آپلود آینده
APPROVED_DIR = Path("ready_to_upload")
APPROVED_DIR.mkdir(exist_ok=True)

note = input("یادداشت خام ویدئو را وارد کن: ")
feedback = ""

while True:
    # ۳. ساخت پرامپت (با در نظر گرفتن اصلاحات احتمالی تو)
    prompt = f"""
از روی این یادداشت یوتیوب برای کانال LAB 289، یک JSON با کلیدهای زیر بساز:
- title (عنوان جذاب و سئو شده)
- tags (لیست ۷ تگ مرتبط)
- description (توضیحات کوتاه و حرفه‌ای)

یادداشت: {note}
{f'اصلاحات درخواستی کاربر: {feedback}' if feedback else ''}
"""

    print("\nدر حال تولید محتوا با هوش مصنوعی...")
    response = client.models.generate_content(
        model="gemini-4-helium",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    data = json.loads(response.text)

    # ۴. نمایش کامل پیش‌نمایش برای بررسی تو
    print("\n" + "=" * 40)
    print("عنوان:", data["title"])
    print("\nتوضیحات:\n", data["description"])
    print("\nتگ‌ها:", ", ".join(data["tags"]))
    print("=" * 40)

    # ۵. گرفتن تصمیم نهایی از تو
    choice = input("\nتأیید می‌کنی؟ (y=ذخیره برای آپلود | r=اصلاح | n=لغو): ").strip().lower()

    if choice == "y":
        data["status"] = "approved"
        output_file = APPROVED_DIR / "video_seo.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"\nتأیید شد! فایل در {output_file} آماده آپلود ذخیره شد.")
        break
    elif choice == "r":
        feedback = input("چه تغییری باید بده؟ ")
    else:
        print("\nلغو شد. هیچ فایلی ذخیره نشد.")
        break