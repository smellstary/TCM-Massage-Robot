
import os
import zipfile
from datetime import datetime

def create_tcm_package():
    source_dir = r'd:\Users\51498\.venv\Lib\site-packages\image_eval\__pycache__\.venv\Lib\site-packages'
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    zip_filename = f'TCM_Massage_System_{timestamp}.zip'
    zip_path = os.path.join(source_dir, zip_filename)
    
    extensions = ['.py', '.html', '.md', '.ini', '.txt']
    excluded_files = ['package_tcm_system.py', 'create_zip.py', 'simple_zip.py', 'compress_project.py', 'create_tcm_package.py', '打包优化系统.py']
    
    print('正在创建TCM按摩系统压缩包...')
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(source_dir):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in extensions and file not in excluded_files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, source_dir)
                    zf.write(file_path, arcname)
                    print(f'已添加: {arcname}')
        
        readme_content = '''
TCM Massage System - 中医按摩系统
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

创建时间：''' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        zf.writestr('README.txt', readme_content)
        print('已添加: README.txt')
    
    print(f'\n压缩包创建完成: {zip_path}')
    return zip_path

if __name__ == '__main__':
    create_tcm_package()
