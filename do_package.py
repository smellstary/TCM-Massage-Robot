
import zipfile
import os
from datetime import datetime

work_dir = r"d:\Users\51498\.venv\Lib\site-packages\image_eval\__pycache__\.venv\Lib\site-packages"
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
zip_filename = f"TCM_Massage_System_{timestamp}.zip"
zip_path = os.path.join(work_dir, zip_filename)

excluded = [
    "package_tcm_system.py", "create_zip.py", "simple_zip.py", 
    "compress_project.py", "create_tcm_package.py", "打包优化系统.py",
    "package_tcm.ps1", "final_package.py", "do_package.py"
]

extensions = [".py", ".html", ".md", ".ini", ".txt"]

# 创建zip文件
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    for filename in os.listdir(work_dir):
        ext = os.path.splitext(filename)[1].lower()
        if ext in extensions and filename not in excluded:
            filepath = os.path.join(work_dir, filename)
            if os.path.isfile(filepath):
                zf.write(filepath, filename)

print("Done:", zip_path)
