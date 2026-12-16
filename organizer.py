import csv
import shutil
import socket
from datetime import datetime
from pathlib import Path

# تنظیمات شبکه و مسیرها
SERVER_IP = "192.168.10.1"
SMB_PORT = 445
YOUTUBE_ROOT = Path(r"\\192.168.10.1\youtube")
SOURCE_FOLDER = Path(".")
CSV_REPORT = SOURCE_FOLDER / "summary.csv"

# فایل‌های سیستمی و پروژه که نباید جابه‌جا شوند
IGNORED_FILES = {".gitignore", "README.md", "report.txt", "summary.csv"}

# دسته‌بندی فایل‌های یوتیوب (انتقال به سرور Ubuntu از طریق LAN)
YOUTUBE_CATEGORIES = {
    "Raw_Videos": [".mp4", ".mov", ".mkv"],
    "Editing_Projects": [".drp"],
    "Audio": [".mp3", ".wav", ".flac"],
    "Thumbnails": [".jpg", ".jpeg", ".png", ".webp"],
}

# دسته‌بندی فایل‌های معمولی (نگهداری روی لپ‌تاپ)
LOCAL_CATEGORIES = {
    "Documents": [".pdf", ".txt", ".docx", ".xlsx"],
    "3D_Models": [".stl", ".step", ".obj", ".gcode"],
    "Archives": [".zip", ".rar", ".7z"],
}


def is_server_online(ip: str, port: int, timeout: float = 2.0) -> bool:
    """بررسی آنلاین بودن سرور Ubuntu و در دسترس بودن سرویس Samba."""
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return YOUTUBE_ROOT.exists()
    except OSError:
        return False


def get_destination(ext: str) -> tuple[str, bool]:
    """تشخیص دسته‌بندی فایل و تعیین اینکه آیا مربوط به یوتیوب است یا خیر."""
    for category, extensions in YOUTUBE_CATEGORIES.items():
        if ext in extensions:
            return category, True

    for category, extensions in LOCAL_CATEGORIES.items():
        if ext in extensions:
            return category, False

    return "Others", False


def save_csv_report(records: list[dict], csv_path: Path) -> None:
    """ثبت گزارش فایل‌های منتقل‌شده و حجم آن‌ها در فایل CSV."""
    if not records:
        return

    file_exists = csv_path.exists()
    fieldnames = ["Timestamp", "File_Name", "Category", "Target", "Size_MB"]

    with open(csv_path, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerows(records)


def organize_files() -> None:
    server_ready = is_server_online(SERVER_IP, SMB_PORT)
    print(f"Ubuntu LAN Server ({SERVER_IP}): {'ONLINE' if server_ready else 'OFFLINE'}")

    moved_records = []

    for item in SOURCE_FOLDER.iterdir():
        if item.is_dir():
            continue

        ext = item.suffix.lower()
        if ext == ".py" or item.name in IGNORED_FILES:
            continue

        category, is_youtube = get_destination(ext)

        if is_youtube:
            if not server_ready:
                print(f"Skipped (Server Offline): {item.name}")
                continue
            dest_dir = YOUTUBE_ROOT / category
            target_label = f"Ubuntu_LAN/{category}"
        else:
            dest_dir = SOURCE_FOLDER / category
            target_label = f"Local/{category}"

        dest_dir.mkdir(parents=True, exist_ok=True)

        # محاسبه حجم فایل به مگابایت قبل از انتقال
        size_mb = round(item.stat().st_size / (1024 * 1024), 2)

        shutil.move(str(item), str(dest_dir / item.name))

        moved_records.append({
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "File_Name": item.name,
            "Category": category,
            "Target": target_label,
            "Size_MB": size_mb,
        })
        print(f"Moved: {item.name} -> {target_label} ({size_mb} MB)")

    if moved_records:
        save_csv_report(moved_records, CSV_REPORT)
        total_mb = round(sum(r["Size_MB"] for r in moved_records), 2)
        print(f"\nDone! {len(moved_records)} files moved ({total_mb} MB). Logged to {CSV_REPORT.name}")
    else:
        print("\nNo new files to organize.")


if __name__ == "__main__":
    organize_files()
    