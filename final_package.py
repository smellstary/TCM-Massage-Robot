
import zipfile
import os
from datetime import datetime

# 工作目录
work_dir = r"d:\Users\51498\.venv\Lib\site-packages\image_eval\__pycache__\.venv\Lib\site-packages"

# 生成时间戳
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
zip_filename = f"TCM_Massage_System_{timestamp}.zip"
zip_path = os.path.join(work_dir, zip_filename)

print(f"正在创建压缩包: {zip_filename}")

# 需要排除的打包脚本文件
excluded_files = [
    "package_tcm_system.py",
    "create_zip.py", 
    "simple_zip.py", 
    "compress_project.py", 
    "create_tcm_package.py", 
    "打包优化系统.py",
    "package_tcm.ps1",
    "final_package.py"
]

# 所有文件的扩展名
extensions = [".py", ".html", ".md", ".ini", ".txt"]

# 创建压缩包
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    # 遍历所有文件
    for filename in os.listdir(work_dir):
        # 检查扩展名
        ext = os.path.splitext(filename)[1].lower()
        if ext in extensions and filename not in excluded_files:
            filepath = os.path.join(work_dir, filename)
            if os.path.isfile(filepath):
                zipf.write(filepath, filename)
                print(f"已添加: {filename}")
    
    print("压缩包创建完成!")
    print(f"位置: {zip_path}")
