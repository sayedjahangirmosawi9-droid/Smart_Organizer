import asyncio
import csv
import json
import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ================= تنظیمات ثابت سیستم =================
BASE_DIR = Path(r"Z:\LAB 289")
CSV_REPORT = Path("summary.csv")
MODELS_TO_TRY = ["gemini-4-neon", "gemini-3.8-flash", "gemini-3.5-flash-lite"]

IGNORED_FILES = {
    ".gitignore", ".env", "README.md", "report.txt", "summary.csv"
}

PROJECT_CATEGORIES = {
    "Raw_Videos": [".mp4", ".mov", ".mkv", ".avi"],
    "Editing_Projects": [".drp"],
    "Images": [".jpg", ".jpeg", ".png", ".webp", ".svg"],
    "Documents": [".pdf", ".txt", ".docx", ".xlsx", ".pptx", ".xopp"],
    "Audio": [".mp3", ".wav", ".flac"],
    "3D_Models": [".stl", ".step", ".obj", ".gcode"],
    "Archives": [".zip", ".rar", ".7z"],
}


# ================= ۱. توابع کمکی و امنیتی =================
def check_system() -> genai.Client:
    """بررسی سلامت اتصال به سرور اوبونتو و کلید API."""
    if not BASE_DIR.exists():
        print("خطا: درایو شبکه Z:\\LAB 289 در دسترس نیست! ابتدا اتصال LAN/Samba را چک کن.")
        exit(1)

    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("خطا: کلید GEMINI_API_KEY در فایل .env پیدا نشد!")
        exit(1)

    return genai.Client(api_key=api_key)


def get_unique_path(dest_dir: Path, filename: str) -> Path:
    """جلوگیری از بازنویسی فایل‌های هم‌نام با اضافه کردن _1, _2."""
    target = dest_dir / filename
    stem, suffix = target.stem, target.suffix
    counter = 1
    while target.exists():
        target = dest_dir / f"{stem}_{counter}{suffix}"
        counter += 1
    return target


def get_category(ext: str) -> str:
    for category, extensions in PROJECT_CATEGORIES.items():
        if ext in extensions:
            return category
    return "Others"


def save_csv_report(records: list[dict]) -> None:
    if not records:
        return
    file_exists = CSV_REPORT.exists()
    with open(CSV_REPORT, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(
            f, fieldnames=["Date", "Project", "File", "Category", "Size_MB"]
        )
        if not file_exists:
            writer.writeheader()
        writer.writerows(records)


# ================= ۲. مرحله اول: مرتب‌سازی و انتقال فایل‌ها =================
def step_organize_files(project_name: str, project_dir: Path) -> None:
    src_input = input(
        "\nمسیر پوشه فایل‌های خام برای انتقال به Z:\\ (اگر فایلی نداری فقط Enter بزن): "
    ).strip()
    if not src_input:
        print("مرحله انتقال فایل رد شد.")
        return

    src_dir = Path(src_input)
    if not src_dir.exists() or not src_dir.is_dir():
        print("هشدار: مسیر واردشده معتبر نیست. مرحله انتقال رد شد.")
        return

    records = []
    for item in src_dir.iterdir():
        if item.is_dir() or item.suffix.lower() == ".py" or item.name in IGNORED_FILES:
            continue

        category = get_category(item.suffix.lower())
        dest_folder = project_dir / category
        dest_folder.mkdir(parents=True, exist_ok=True)

        try:
            size_mb = round(item.stat().st_size / 1_048_576, 2)
            target_path = get_unique_path(dest_folder, item.name)
            shutil.move(str(item), str(target_path))
            print(f"منتقل شد: {item.name} -> {category}/ ({size_mb} MB)")
            records.append({
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Project": project_name,
                "File": target_path.name,
                "Category": category,
                "Size_MB": size_mb,
            })
        except Exception as e:
            print(f"خطا در انتقال {item.name}: {e}")

    save_csv_report(records)
    print(f"جمع فایل‌های منتقل‌شده: {len(records)}")


# ================= ۳. مرحله دوم: تولید بسته محتوایی AI =================
def step_generate_content(client: genai.Client, output_dir: Path) -> dict | None:
    topic = input("\nموضوع یا یادداشت اصلی ویدئو (اگر نمی‌خواهی بسازی Enter بزن): ").strip()
    if not topic:
        existing = output_dir / "content_pack.json"
        if existing.exists():
            print("از فایل content_pack.json قبلی همین پروژه استفاده می‌شود.")
            return json.loads(existing.read_text(encoding="utf-8"))
        return None

    prompt = f"""
برای کانال یوتیوب و اینستاگرام «LAB 289» (مهندسی، مکانیک، استاتیک، پایتون و اتوماسیون صنعتی)،
بر اساس موضوع زیر، یک بسته کامل محتوایی تولید کن.

موضوع: {topic}

خروجی را دقیقاً به صورت JSON با این ساختار برگردان:
{{
  "youtube_seo": {{
    "title": "عنوان جذاب و سئو شده یوتیوب",
    "description": "توضیحات حرفه‌ای ویدئو",
    "tags": ["تگ1", "تگ2", "تگ3", "تگ4", "تگ5", "تگ6", "تگ7"]
  }},
  "shorts": [
    {{
      "title": "عنوان کوتاه و جذاب شورت",
      "hook": "جمله قلاب ۳ ثانیه اول",
      "script": "متن گفتاری کوتاه (۳۰ تا ۴۵ ثانیه) با زمان‌بندی [0-5s] ...",
      "visual_idea": "پیشنهاد بصری برای پس‌زمینه",
      "caption": "کپشن اینستاگرام و یوتیوب به همراه ۵ هشتگ"
    }}
  ]
}}
حتماً دقیقاً ۳ مورد در لیست shorts تولید کن.
"""

    response = None
    print("\nدر حال تولید بسته کامل (SEO یوتیوب + ۳ ایده Shorts/Reels)...")
    for model_name in MODELS_TO_TRY:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                ),
            )
            print(f"پاسخ با موفقیت از مدل {model_name} دریافت شد!")
            break
        except Exception:
            print(f"مدل {model_name} شلوغ بود، سوییچ به مدل بعدی...")

    if response is None:
        print("خطا: هیچ‌کدام از مدل‌ها پاسخ ندادند.")
        return None

    data = json.loads(response.text)

    # پیش‌نمایش برای تأیید انسانی
    print("\n" + "=" * 55)
    print(f"عنوان یوتیوب: {data['youtube_seo']['title']}")
    print("تگ‌ها:", ", ".join(data["youtube_seo"]["tags"]))
    print("-" * 55)
    for i, item in enumerate(data["shorts"], start=1):
        print(f"شورت {i}: {item['title']}")
        print(f"  قلاب: {item['hook']}")
    print("=" * 55)

    confirm = input("تأیید می‌کنی در پوشه پروژه روی Z:\\ ذخیره شود؟ (y/n): ").strip().lower()
    if confirm != "y":
        print("ذخیره محتوا لغو شد.")
        return None

    output_dir.mkdir(parents=True, exist_ok=True)
    pack_path = output_dir / "content_pack.json"
    pack_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # ذخیره نسخه متنی خوانا برای کپی سریع در یوتیوب
    seo = data["youtube_seo"]
    seo_txt = (
        f"TITLE:\n{seo['title']}\n\n"
        f"DESCRIPTION:\n{seo['description']}\n\n"
        f"TAGS:\n{', '.join(seo['tags'])}\n"
    )
    (output_dir / "youtube_seo.txt").write_text(seo_txt, encoding="utf-8")
    print(f"بسته محتوایی ذخیره شد: {output_dir}")
    return data


# ================= ۴. مرحله سوم: ساخت ویدئوی عمودی =================
async def _tts_save(text: str, out_mp3: Path) -> None:
    communicate = edge_tts.Communicate(text, voice="fa-IR-FaridNeural")
    await communicate.save(str(out_mp3))


def render_single_short(index: int, item: dict, output_dir: Path) -> None:
    # ذخیره فایل متنی شورت
    txt_path = output_dir / f"short_{index}_script.txt"
    txt_content = (
        f"TITLE:\n{item['title']}\n\n"
        f"HOOK:\n{item['hook']}\n\n"
        f"SCRIPT:\n{item['script']}\n\n"
        f"VISUAL IDEA:\n{item['visual_idea']}\n\n"
        f"CAPTION:\n{item['caption']}\n"
    )
    txt_path.write_text(txt_content, encoding="utf-8")

    # تمیز کردن متن و ساخت صدا
    spoken_text = re.sub(r"\[.*?\]", "", item["script"]).strip()
    temp_audio = Path(f"temp_short_{index}.mp3")

    print(f"\n[{index}] در حال ساخت صدای فارسی...")
    asyncio.run(_tts_save(spoken_text, temp_audio))

    # رندر ویدئوی عمودی 9:16
    video_path = output_dir / f"short_{index}.mp4"
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe, "-y",
        "-f", "lavfi", "-i", "color=c=#0f172a:s=1080x1920:r=30",
        "-i", str(temp_audio),
        "-c:v", "libx264", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "192k",
        "-pix_fmt", "yuv420p", "-shortest",
        str(video_path),
    ]
    print(f"[{index}] در حال رندر ویدئو روی Z:\\ ...")
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    temp_audio.unlink(missing_ok=True)
    print(f"[{index}] آماده شد -> {video_path.name}")


def step_render_videos(data: dict | None, output_dir: Path) -> None:
    if not data or "shorts" not in data:
        return

    shorts = data["shorts"]
    choice = input("\nکدام شورت به ویدئو تبدیل شود؟ (1 / 2 / 3 / all / Enter برای رد شدن): ").strip().lower()
    if not choice:
        return

    if choice == "all":
        for i, item in enumerate(shorts, start=1):
            render_single_short(i, item, output_dir)
    elif choice in {"1", "2", "3"}:
        idx = int(choice)
        if idx <= len(shorts):
            render_single_short(idx, shorts[idx - 1], output_dir)
    else:
        print("انتخاب نامعتبر بود؛ مرحله رندر رد شد.")


# ================= اجرای اصلی خط تولید =================
def main() -> None:
    print("=== خط تولید یکپارچه LAB 289 (Smart Organizer + AI + Video) ===")
    client = check_system()

    project_name = input("نام پوشه پروژه داخل Z:\\LAB 289 (مثلاً Statik 1): ").strip()
    if not project_name:
        print("نام پروژه نمی‌تواند خالی باشد!")
        return

    project_dir = BASE_DIR / project_name
    output_dir = project_dir / "ready_to_upload"

    step_organize_files(project_name, project_dir)
    data = step_generate_content(client, output_dir)
    step_render_videos(data, output_dir)

    print("\nهمه مراحل با موفقیت به پایان رسید!")


if __name__ == "__main__":
    main()