import csv
import shutil
from pathlib import Path

user_path = input("Enter the folder path to organize: ").strip()
target_folder = Path(user_path)

if not target_folder.exists() or not target_folder.is_dir():
    print("Error: The path does not exist or is not a folder!")
    exit()

confirm = input(f"Are you sure you want to organize '{target_folder}'? (y/n): ")
if confirm.lower() != "y":
    print("Cancelled.")
    exit()

CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".webp", ".svg"],
    "Documents": [".pdf", ".txt", ".docx", ".xlsx", ".csv"],
    "Videos": [".mp4", ".mkv", ".mov"],
    "3D_Models": [".stl", ".step", ".obj", ".gcode"],
    "Archives": [".zip", ".rar", ".7z"],
    "Audio": [".mp3", ".wav", ".flac"],
}

# دیکشنری برای ذخیره تعداد و حجم کل هر دسته
stats = {}

for item in target_folder.iterdir():
    if item.is_dir():
        continue

    ext = item.suffix.lower()
    if ext == ".py" or item.name in ["report.txt", "summary.csv", ".gitignore", "README.md"]:
        continue

    folder_name = "Others"
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            folder_name = category
            break

    dest_folder = target_folder / folder_name
    dest_folder.mkdir(exist_ok=True)

    # جلوگیری از بازنویسی فایل هم‌نام در پوشه مقصد
    dest_file = dest_folder / item.name
    counter = 1
    while dest_file.exists():
        dest_file = dest_folder / f"{item.stem}_{counter}{item.suffix}"
        counter += 1

    size_mb = round(item.stat().st_size / 1048576, 2)

    # مدیریت خطا هنگام جابه‌جایی فایل
    try:
        shutil.move(str(item), str(dest_file))

        if folder_name not in stats:
            stats[folder_name] = {"count": 0, "size_mb": 0.0}
        stats[folder_name]["count"] += 1
        stats[folder_name]["size_mb"] = round(stats[folder_name]["size_mb"] + size_mb, 2)

        print(f"Moved: {item.name} -> {folder_name}/{dest_file.name} ({size_mb} MB)")
    except PermissionError:
        print(f"Skipped (File is open in another program): {item.name}")
    except Exception as e:
        print(f"Error moving {item.name}: {e}")

# ذخیره جدول نهایی در فایل summary.csv
if stats:
    with open(target_folder / "summary.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Category", "File_Count", "Total_Size_MB"])
        for cat, data in stats.items():
            writer.writerow([cat, data["count"], data["size_mb"]])
    print("\nSummary saved to summary.csv!")
else:
    print("No new files to organize.")