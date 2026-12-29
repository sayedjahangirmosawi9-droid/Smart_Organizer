import asyncio
import re
import shutil
import subprocess
from pathlib import Path
import edge_tts
import imageio_ffmpeg

# ۱. تنظیم مسیر پروژه روی درایو شبکه Z:
Z_ROOT = Path(r"Z:\LAB 289")
if not Z_ROOT.exists():
    print("خطا: درایو شبکه Z:\\LAB 289 در دسترس نیست!")
    exit()

folder_name = input("نام پوشه پروژه داخل Z:\\LAB 289 را وارد کن (مثلاً Statik 1): ").strip().strip('"')
project_dir = Z_ROOT / folder_name
out_dir = project_dir / "ready_to_upload"
script_path = out_dir / "reel_script.txt"

# پیدا کردن عکس (اول در پوشه پروژه روی Z:، اگر نبود در پوشه فعلی لپ‌تاپ)
img_path = next((p for p in [
    project_dir / "reel_image.jpg",
    project_dir / "reel_image.png",
    Path("reel_image.jpg"),
    Path("reel_image.png"),
] if p.exists()), None)

if not img_path:
    print("خطا: فایل reel_image.jpg یا reel_image.png پیدا نشد!")
    exit()

if not script_path.exists():
    print(f"خطا: فایل '{script_path}' پیدا نشد!")
    exit()

# ۲. تمیز کردن متن سناریو (خواندن کل بخش‌های زمان‌بندی‌شده و حذف کپشن)
raw_text = script_path.read_text(encoding="utf-8")
script_blocks = [b for b in raw_text.split("\n\n") if b.strip().startswith("[")]
spoken_text = re.sub(r"\[.*?\]", "", " ".join(script_blocks)).strip()

# ۳. تولید صدای گوینده فارسی (مرد: Farid | زن: Dilara)
VOICE = "fa-IR-FaridNeural"
AUDIO_FILE = "preview_voice.mp3"
VIDEO_FILE = "reel_preview.mp4"

async def generate_voice():
    communicate = edge_tts.Communicate(spoken_text, VOICE)
    await communicate.save(AUDIO_FILE)

print("در حال تولید صدای گوینده فارسی...")
asyncio.run(generate_voice())

# ۴. چسباندن عکس و صدا با FFmpeg برای ساخت ویدئوی واقعی MP4
print("در حال ساخت ویدئوی MP4...")
ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
cmd = [
    ffmpeg_exe, "-y",
    "-loop", "1",
    "-i", str(img_path),
    "-i", AUDIO_FILE,
    "-c:v", "libx264",
    "-tune", "stillimage",
    "-c:a", "aac",
    "-b:a", "192k",
    "-pix_fmt", "yuv420p",
    "-shortest",
    VIDEO_FILE
]
subprocess.run(cmd, check=True)

print(f"\nویدئوی پیش‌نمایش در '{VIDEO_FILE}' ساخته شد!")
print("برای تماشا در PowerShell بزن: start reel_preview.mp4")

# ۵. تأیید نهایی تو (Human-in-the-Loop) و ذخیره .mp4 کنار متن روی Z:
choice = input("\nآیا ویدئو را تأیید می‌کنی تا کنار متن در Z: ذخیره شود؟ (y/n): ").strip().lower()
if choice == "y":
    out_video = out_dir / "final_reel.mp4"
    shutil.copy(VIDEO_FILE, out_video)
    print(f"تأیید شد! ویدئو ({out_video.name}) کنار متن ({script_path.name}) در '{out_dir}' آماده آپلود است.")
else:
    print("لغو شد.")