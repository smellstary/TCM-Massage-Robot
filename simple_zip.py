import zipfile
import os
from datetime import datetime

current_dir = os.path.dirname(os.path.abspath(__file__))
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
zip_filename = f"tcm_massage_system_{timestamp}.zip"
zip_path = os.path.join(current_dir, zip_filename)

print("=" * 60)
print("        中医诊断按摩系统 - 打包工具")
print("=" * 60)
print()

core_files = [
    "tcm_enhanced_system.py",
    "phase2_ml_visualization.py",
    "phase3_complete_system.py",
    "tcm_web_interface.html",
    "tcm_mobile_app.html",
    "test_enhanced_system.py",
    "test_phase2.py",
    "example_usage.py",
    "massage_learner.py",
    "massage_demo.py",
    "tcm_main.py",
    "README_TCM_INTEGRATION.md",
    "OPTIMIZATION_PHASE1.md",
    "PHASE2_SUMMARY.md",
    "PHASE2_COMPLETE.md",
    "PHASE3_COMPLETE.md",
    "PROJECT_SUMMARY.md",
    "FINAL_COMPLETE.md",
    "README_massage.md",
    "README_meridian.md",
    "requirements.txt",
    "massage_system.ini",
    "api_integration.py",
    "rest_api.py",
]

files_to_add = []

print("📋 检查核心文件...")
for filename in core_files:
    filepath = os.path.join(current_dir, filename)
    if os.path.exists(filepath):
        files_to_add.append(filename)
        print(f"✅ 找到: {filename}")
    else:
        print(f"⚠️ 未找到: {filename}")

print("\n🔍 扫描其他相关文件...")
for filename in os.listdir(current_dir):
    filepath = os.path.join(current_dir, filename)
    
    if os.path.isdir(filepath):
        continue
    
    if filename in core_files:
        continue
    
    if filename.endswith(".py") and filename.startswith(("tcm", "massage", "test")):
        files_to_add.append(filename)
        print(f"✅ 添加: {filename}")
    
    if filename.endswith((".md", ".txt", ".ini")):
        if filename not in files_to_add:
            files_to_add.append(filename)
            print(f"✅ 添加: {filename}")
    
    if filename.endswith(".html"):
        if filename not in files_to_add:
            files_to_add.append(filename)
            print(f"✅ 添加: {filename}")

readme_content = """中医诊断按摩系统
================

📦 版本：3.0 (完整三阶段)
📅 日期：""" + datetime.now().strftime("%Y-%m-%d") + """

说明
----

本压缩包包含完整的中医诊断按摩系统，包含：

核心程序
--------
phase3_complete_system.py     - 第三阶段完整系统
phase2_ml_visualization.py    - 第二阶段系统
tcm_enhanced_system.py        - 第一阶段系统

Web界面
--------
tcm_mobile_app.html          - 移动端PWA应用（推荐）
tcm_web_interface.html       - 桌面端Web界面

测试文件
--------
test_phase2.py               - 第二阶段测试
test_enhanced_system.py      - 第一阶段测试

文档
--------
FINAL_COMPLETE.md            - 最终总结文档
PHASE3_COMPLETE.md           - 第三阶段文档
PHASE2_COMPLETE.md           - 第二阶段文档
其他*.md文件                 - 相关文档

其他文件
--------
requirements.txt             - Python依赖
massage_system.ini           - 配置文件

使用方法
--------

1. 快速使用（推荐）：
   直接双击打开 tcm_mobile_app.html 或 tcm_web_interface.html

2. Python API使用：
   确保安装了Python，然后运行
   from phase3_complete_system import Phase3IntegratedSystem
   system = Phase3IntegratedSystem()
   system.initialize("mobile")

3. 运行测试：
   pip install pytest
   pytest test_phase2.py -v

系统功能
--------

第一阶段：数据库、缓存、REST API、错误处理
第二阶段：机器学习、数据可视化、Web界面、单元测试
第三阶段：移动端PWA、AI助手、硬件集成、多模态诊断
"""

readme_path = os.path.join(current_dir, "README_PACKAGE.txt")
with open(readme_path, 'w', encoding='utf-8') as f:
    f.write(readme_content)

print("\n📦 正在创建压缩包...")
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for filename in files_to_add:
        filepath = os.path.join(current_dir, filename)
        if os.path.exists(filepath):
            zipf.write(filepath, filename)
            print(f"📄 已压缩: {filename}")
    
    zipf.write(readme_path, "README.txt")

os.remove(readme_path)

zip_size = os.path.getsize(zip_path)
print("\n" + "=" * 60)
print("🎉 打包完成!")
print("=" * 60)
print(f"📦 文件: {zip_filename}")
print(f"📄 文件数: {len(files_to_add) + 1}")
print(f"📊 总大小: {zip_size / 1024:.2f} KB")
print(f"📍 位置: {zip_path}")
print("=" * 60)
print("\n🎊 所有工作已完成!")
print(f"Zip path: {zip_path}")
