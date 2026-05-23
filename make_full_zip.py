
import zipfile
import os
from datetime import datetime

work_dir = r"d:\Users\51498\.venv\Lib\site-packages\image_eval\__pycache__\.venv\Lib\site-packages"

# 收集所有需要的文件
all_files = []

# 收集.py文件
for filename in os.listdir(work_dir):
    if filename.endswith('.py'):
        all_files.append(filename)

# 收集.html文件
for filename in os.listdir(work_dir):
    if filename.endswith('.html'):
        all_files.append(filename)

# 收集.md文件
for filename in os.listdir(work_dir):
    if filename.endswith('.md'):
        all_files.append(filename)

# 收集.ini和.txt文件
for filename in os.listdir(work_dir):
    if filename.endswith('.ini') or filename.endswith('.txt'):
        all_files.append(filename)

# 排除打包相关的脚本
exclude_list = [
    "package_tcm_system.py", "create_zip.py", "simple_zip.py",
    "compress_project.py", "create_tcm_package.py", "打包优化系统.py",
    "package_tcm.ps1", "final_package.py", "do_package.py", "zip_creator.py",
    "make_full_zip.py"
]

files_to_zip = [f for f in all_files if f not in exclude_list]

# 生成时间戳
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
zip_filename = f"TCM_Massage_System_{timestamp}.zip"
zip_filepath = os.path.join(work_dir, zip_filename)

print(f"正在创建压缩包...")

# 创建ZIP文件
with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
    count = 0
    for filename in files_to_zip:
        filepath = os.path.join(work_dir, filename)
        if os.path.exists(filepath):
            zipf.write(filepath, filename)
            count += 1
            print(f"添加: {filename}")
    
    # 添加README.txt
    readme_content = """TCM Massage System - 中医按摩系统
==================================

文件说明：
- *.py: Python源代码文件
- *.html: 网页界面文件
- *.md: Markdown文档
- *.ini: 配置文件
- *.txt: 文本文件

主要功能：
1. 中医按摩系统
2. 穴位定位与视觉定位
3. 压力传感器控制
4. 语音引导
5. 健康画像管理
6. 多端接口
7. 等等...

使用方法：
1. 解压到任意目录
2. 确保安装了requirements.txt中的依赖
3. 运行tcm_main.py或main.py启动系统

创建时间：""" + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    zipf.writestr("README.txt", readme_content.encode('utf-8'))
    count += 1
    print(f"添加: README.txt")

print("\n" + "="*50)
print(f"压缩包创建成功!")
print(f"文件名: {zip_filename}")
print(f"位置: {zip_filepath}")
print(f"包含文件数: {count}")
print("="*50)
