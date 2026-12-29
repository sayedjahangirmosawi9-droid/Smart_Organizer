import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ۱. اتصال به Gemini با کلید داخل .env
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# ۲. مسیر ثابت روی درایو شبکه Z:
Z_ROOT = Path(r"Z:\LAB 289")
if not Z_ROOT.exists():
    print("خطا: درایو شبکه Z:\\LAB 289 در دسترس نیست! اتصال LAN/Samba را چک کن.")
    exit()

folder_name = input("نام پوشه پروژه داخل Z:\\LAB 289 را وارد کن (مثلاً Statik 1): ").strip().strip('"')
project_dir = Z_ROOT / folder_name

if not project_dir.exists() or not project_dir.is_dir():
    print(f"خطا: پوشه '{project_dir}' پیدا نشد!")
    exit()

# ۳. پیدا کردن اولین فایل PDF و SVG در پوشه پروژه
pdf_files = list(project_dir.glob("*.pdf"))
svg_files = list(project_dir.glob("*.svg"))

if not pdf_files:
    print("خطا: هیچ فایل PDF در این پوشه پیدا نشد!")
    exit()

pdf_path = pdf_files[0]
svg_reference = svg_files[0].read_text(encoding="utf-8") if svg_files else "ندارد"
print(f"\nفایل PDF پیدا شد: {pdf_path.name}")

pdf_part = types.Part.from_bytes(
    data=pdf_path.read_bytes(),
    mime_type="application/pdf"
)

# ۴. تولید سناریوی کوتاه و کپشن
print("\nدر حال تولید سناریوی کوتاه و کپشن...")
text_prompt = """
تو طراح محتوای فنی کانال LAB 289 هستی.
این فایل PDF تمرین استاتیک را بخوان و یک JSON خالص با این ۲ کلید بساز:
- short_script: سناریوی کوتاه و جذاب ۳۰ تا ۴۵ ثانیه‌ای برای Instagram Reels و TikTok (به فارسی روان با زمان‌بندی داخل براکت [ ])
- caption: کپشن کوتاه + ۵ هشتگ مرتبط
"""

text_res = client.models.generate_content(
    model="gemini-4-helium",
    contents=[pdf_part, text_prompt],
    config=types.GenerateContentConfig(response_mime_type="application/json")
)
data = json.loads(text_res.text)

# ۵. نمایش پیش‌نمایش و تأیید انسانی
print("\n" + "=" * 45)
print("سناریوی کوتاه (Reels/TikTok):\n", data["short_script"])
print("\nکپشن:\n", data["caption"])
print("=" * 45)

choice = input("\nآیا سناریو و کپشن را تأیید می‌کنی تا روی Z: ذخیره شوند؟ (y/n): ").strip().lower()
if choice == "y":
    out_dir = project_dir / "ready_to_upload"
    out_dir.mkdir(exist_ok=True)
    script_out = out_dir / "reel_script.txt"
    script_out.write_text(data["short_script"] + "\n\n" + data["caption"], encoding="utf-8")
    print(f"\nتأیید شد! متن سناریو و کپشن در '{script_out}' ذخیره شد.")
else:
    print("\nلغو شد.")