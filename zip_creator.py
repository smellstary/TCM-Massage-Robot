
import zipfile
import os
from datetime import datetime

# 工作目录
work_dir = r"d:\Users\51498\.venv\Lib\site-packages\image_eval\__pycache__\.venv\Lib\site-packages"
# 生成时间戳
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
zip_filename = f"TCM_Massage_System_{timestamp}.zip"
zip_path = os.path.join(work_dir, zip_filename)

print(f"开始创建压缩包: {zip_path}")

# 需要排除的打包脚本
exclude_list = [
    "package_tcm_system.py", "create_zip.py", "simple_zip.py", 
    "compress_project.py", "create_tcm_package.py", "打包优化系统.py",
    "package_tcm.ps1", "final_package.py", "do_package.py", "zip_creator.py"
]

# 需要包含的文件扩展名
extensions = [".py", ".html", ".md", ".ini", ".txt"]

# 创建ZIP文件
try:
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        count = 0
        # 遍历工作目录中的所有文件
        for filename in os.listdir(work_dir):
            file_ext = os.path.splitext(filename)[1].lower()
            if file_ext in extensions and filename not in exclude_list:
                filepath = os.path.join(work_dir, filename)
                if os.path.isfile(filepath):
                    zf.write(filepath, filename)
                    count += 1
                    print(f"已添加 {count}: {filename}")
        
        print(f"\n压缩包创建成功！")
        print(f"文件总数: {count}")
        print(f"压缩包位置: {zip_path}")
except Exception as e:
    print(f"创建压缩包时出错: {e}")
