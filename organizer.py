import csv
import shutil
import socket
from datetime import datetime
from pathlib import Path

# تنظیمات شبکه و مسیر هارد دسکتاپ Ubuntu
SERVER_IP = "192.168.10.1"
SMB_PORT = 445
PROJECTS_ROOT = Path(r"\\192.168.10.1\youtube\LAB 289")
SOURCE_FOLDER = Path(".")
CSV_REPORT = SOURCE_FOLDER / "summary.csv"

# فایل‌های سیستمی و پروژه که نباید جابه‌جا شوند
IGNORED_FILES = {".gitignore", "README.md", "report.txt", "summary.csv"}

# دسته‌بندی تمام فایل‌های یک پروژه
PROJECT_CATEGORIES = {
    "Raw_Videos": [".mp4", ".mov", ".mkv", ".avi"],
    "Editing_Projects": [".drp"],
    "Images": [".jpg", ".jpeg", ".png", ".webp", ".svg"],
    "Documents": [".pdf", ".txt", ".docx", ".xlsx", ".pptx", ".xopp"],
    "Audio": [".mp3", ".wav", ".flac"],
    "3D_Models": [".stl", ".step", ".obj", ".gcode"],
    "Archives": [".zip", ".rar", ".7z"],
}


def is_server_online(ip: str, port: int, timeout: float = 2.0) -> bool:
    """بررسی آنلاین بودن سرور Ubuntu و در دسترس بودن پوشه LAB 289."""
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return PROJECTS_ROOT.exists()
    except OSError:
        return False


def get_category(ext: str) -> str:
    """تشخیص پوشه دسته‌بندی بر اساس پسوند فایل."""
    for category, extensions in PROJECT_CATEGORIES.items():
        if ext in extensions:
            return category
    return "Others"


def get_unique_path(dest_dir: Path, filename: str) -> Path:
    """جلوگیری از بازنویسی فایل هم‌نام با افزودن _1، _2 و..."""
    target = dest_dir / filename
    if not target.exists():
        return target

    stem = target.stem
    suffix = target.suffix
    counter = 1
    while target.exists():
        target = dest_dir / f"{stem}_{counter}{suffix}"
        counter += 1
    return target


def save_csv_report(records: list[dict], csv_path: Path) -> None:
    """ثبت گزارش فایل‌های منتقل‌شده همراه با نام پروژه در فایل CSV."""
    if not records:
        return

    file_exists = csv_path.exists()
    fieldnames = ["Timestamp", "Project", "File_Name", "Category", "Size_MB"]

    with open(csv_path, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerows(records)


def organize_project() -> None:
    if not is_server_online(SERVER_IP, SMB_PORT):
        print(f"ERROR: Ubuntu Server ({SERVER_IP}) or '{PROJECTS_ROOT}' is OFFLINE.")
        return

    print(f"Ubuntu LAN Server ({SERVER_IP}): ONLINE")
    project_name = input("Enter project name (e.g. Lap289 Statik): ").strip()

    if not project_name:
        print("Cancelled: Project name cannot be empty.")
        return

    project_dir = PROJECTS_ROOT / project_name
    moved_records = []

    for item in SOURCE_FOLDER.iterdir():
        if item.is_dir():
            continue

        ext = item.suffix.lower()
        if ext == ".py" or item.name in IGNORED_FILES:
            continue

        category = get_category(ext)
        dest_dir = project_dir / category
        dest_dir.mkdir(parents=True, exist_ok=True)

        size_mb = round(item.stat().st_size / (1024 * 1024), 2)
        final_path = get_unique_path(dest_dir, item.name)

        shutil.move(str(item), str(final_path))

        moved_records.append({
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Project": project_name,
            "File_Name": final_path.name,
            "Category": category,
            "Size_MB": size_mb,
        })
        print(f"Moved: {item.name} -> LAB 289/{project_name}/{category}/{final_path.name} ({size_mb} MB)")

    if moved_records:
        save_csv_report(moved_records, CSV_REPORT)
        total_mb = round(sum(r["Size_MB"] for r in moved_records), 2)
        print(f"\nDone! {len(moved_records)} files moved to '{project_name}' ({total_mb} MB).")
    else:
        print("\nNo new files found to move.")


if __name__ == "__main__":
    organize_project()
    