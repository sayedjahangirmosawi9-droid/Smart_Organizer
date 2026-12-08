import shutil
from pathlib import Path

target_folder = Path(".")

# تعریف دسته‌بندی‌ها با دیکشنری و لیست
CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".webp", ".svg"],
    "Documents": [".pdf", ".txt", ".docx", ".xlsx", ".csv"],
    "Videos": [".mp4", ".mkv", ".mov"],
    "3D_Models": [".stl", ".step", ".obj", ".gcode"],
    "Archives": [".zip", ".rar", ".7z"],
    "Audio": [".mp3", ".wav", ".flac"],
}

# لیستی برای ثبت گزارش هر فایل جابه‌جا شده
moved_logs = []

for item in target_folder.iterdir():
    if item.is_dir():
        continue

    ext = item.suffix.lower()

    # نادیده گرفتن فایل‌های پایتون و خود فایل گزارش
    if ext == ".py" or item.name == "report.txt":
        continue

    # پیدا کردن پوشه مناسب از داخل دیکشنری
    folder_name = "Others"
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            folder_name = category
            break

    dest_folder = target_folder / folder_name
    dest_folder.mkdir(exist_ok=True)

    shutil.move(str(item), str(dest_folder / item.name))

    log_entry = f"{item.name} -> {folder_name}/"
    moved_logs.append(log_entry)
    print(f"Moved: {log_entry}")

# ذخیره گزارش نهایی در فایل report.txt (اگر فایلی جابه‌جا شده باشد)
if len(moved_logs) > 0:
    report_path = target_folder / "report.txt"
    with open(report_path, "w", encoding="utf-8") as file:
        file.write(f"Total files organized: {len(moved_logs)}\n")
        file.write("-" * 30 + "\n")
        for line in moved_logs:
            file.write(line + "\n")
    print("\nReport saved to report.txt!")
else:
    print("No new files to organize.")
    