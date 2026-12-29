import asyncio
import json
import re
import subprocess
from pathlib import Path
import edge_tts
import imageio_ffmpeg

# ۱. پیدا کردن فایل shorts_ideas.json روی درایو Z:\
base_dir = Path(r"Z:\LAB 289")
if not base_dir.exists():
    print("خطا: درایو شبکه Z:\\LAB 289 در دسترس نیست!")
    exit()

project_name = input("نام پوشه پروژه داخل Z:\\LAB 289 (مثلاً Statik 1): ").strip()
output_dir = base_dir / project_name / "ready_to_upload"
json_path = output_dir / "shorts_ideas.json"

if not json_path.exists():
    print(f"خطا: فایل '{json_path}' پیدا نشد! اول shorts_generator.py را اجرا کن.")
    exit()

# ۲. نمایش لیست ۳ ایده و انتخاب توسط کاربر
data = json.loads(json_path.read_text(encoding="utf-8"))
shorts = data["shorts"]

print("\nایده‌های موجود:")
for i, item in enumerate(shorts, start=1):
    print(f"{i}. {item['title']}")

choice = int(input("\nکدام شماره به ویدئو تبدیل شود؟ (1/2/3): ").strip())
selected = shorts[choice - 1]

# ۳. ذخیره متن تمیز (عنوان + سناریو + کپشن) برای کپی در یوتیوب/اینستاگرام
txt_path = output_dir / f"short_{choice}_script.txt"
txt_content = (
    f"TITLE:\n{selected['title']}\n\n"
    f"HOOK:\n{selected['hook']}\n\n"
    f"SCRIPT:\n{selected['script']}\n\n"
    f"VISUAL IDEA:\n{selected['visual_idea']}\n\n"
    f"CAPTION:\n{selected['caption']}\n"
)
txt_path.write_text(txt_content, encoding="utf-8")

# ۴. تمیز کردن متن (حذف زمان‌بندی‌های [0-5s]) و ساخت صدا با edge-tts
spoken_text = re.sub(r"\[.*?\]", "", selected["script"]).strip()
temp_audio = Path("temp_short_voice.mp3")

async def create_voice():
    communicate = edge_tts.Communicate(spoken_text, voice="fa-IR-FaridNeural")
    await communicate.save(str(temp_audio))

print("\nدر حال تولید صدای گوینده فارسی...")
asyncio.run(create_voice())

# ۵. ساخت ویدئوی عمودی 9:16 (1080x1920) با FFmpeg و ذخیره روی Z:\
video_path = output_dir / f"short_{choice}.mp4"
ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

cmd = [
    ffmpeg_exe, "-y",
    "-f", "lavfi", "-i", "color=c=#0f172a:s=1080x1920:r=30",
    "-i", str(temp_audio),
    "-c:v", "libx264", "-tune", "stillimage",
    "-c:a", "aac", "-b:a", "192k",
    "-pix_fmt", "yuv420p", "-shortest",
    str(video_path)
]

print("در حال رندر ویدئوی عمودی (.mp4) روی درایو Z:\\ ...")
subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
temp_audio.unlink(missing_ok=True)

print(f"\nانجام شد!")
print(f"متن آماده آپلود: {txt_path}")
print(f"ویدئوی عمودی: {video_path}")