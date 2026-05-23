#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医诊断按摩系统 - 打包脚本
将所有系统文件打包成zip压缩包
"""

import zipfile
import os
from datetime import datetime

# 当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 要打包的文件列表
files_to_include = [
    # 核心程序文件
    "tcm_enhanced_system.py",
    "phase2_ml_visualization.py",
    "phase3_complete_system.py",
    
    # Web界面文件
    "tcm_web_interface.html",
    "tcm_mobile_app.html",
    
    # 测试文件
    "test_enhanced_system.py",
    "test_phase2.py",
    
    # 示例和演示
    "example_usage.py",
    "massage_learner.py",
    "massage_demo.py",
    "tcm_main.py",
    
    # 文档文件
    "README_TCM_INTEGRATION.md",
    "OPTIMIZATION_PHASE1.md",
    "PHASE2_SUMMARY.md",
    "PHASE2_COMPLETE.md",
    "PHASE3_COMPLETE.md",
    "PROJECT_SUMMARY.md",
    "FINAL_COMPLETE.md",
    "README_massage.md",
    "README_meridian.md",
    
    # 配置文件
    "requirements.txt",
    "massage_system.ini",
    
    # API和集成
    "api_integration.py",
    "rest_api.py",
]

# 要排除的目录
exclude_dirs = {
    "__pycache__",
    ".git",
    "node_modules",
    "venv",
    ".venv",
    "build",
    "dist",
}

def create_zip_package():
    """创建压缩包"""
    # 生成时间戳
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = f"tcm_massage_system_{timestamp}.zip"
    zip_path = os.path.join(current_dir, zip_filename)
    
    print(f"🔍 正在准备打包...")
    print(f"📁 目标文件: {zip_filename}")
    print("-" * 60)
    
    # 收集要打包的文件
    files_to_add = []
    for filename in files_to_include:
        filepath = os.path.join(current_dir, filename)
        if os.path.exists(filepath):
            files_to_add.append(filename)
            print(f"✅ 找到: {filename}")
        else:
            print(f"⚠️ 未找到: {filename}")
    
    # 扫描目录中的其他相关文件
    print("\n🔍 扫描其他相关文件...")
    for filename in os.listdir(current_dir):
        filepath = os.path.join(current_dir, filename)
        
        # 跳过目录
        if os.path.isdir(filepath):
            continue
            
        # 跳过已包含的文件
        if filename in files_to_include:
            continue
            
        # 添加Python文件
        if filename.endswith(".py") and filename.startswith(("tcm", "massage", "test")):
            files_to_add.append(filename)
            print(f"✅ 添加: {filename}")
            
        # 添加文档文件
        if filename.endswith((".md", ".txt", ".ini")):
            if filename not in files_to_add:
                files_to_add.append(filename)
                print(f"✅ 添加: {filename}")
                
        # 添加HTML文件
        if filename.endswith(".html"):
            if filename not in files_to_add:
                files_to_add.append(filename)
                print(f"✅ 添加: {filename}")
    
    # 创建ZIP文件
    print("\n📦 正在创建压缩包...")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        total_size = 0
        for filename in files_to_add:
            filepath = os.path.join(current_dir, filename)
            if os.path.exists(filepath):
                zipf.write(filepath, filename)
                file_size = os.path.getsize(filepath)
                total_size += file_size
                print(f"📄 已压缩: {filename} ({file_size} bytes)")
    
    # 显示完成信息
    zip_size = os.path.getsize(zip_path)
    print("\n" + "=" * 60)
    print(f"🎉 打包完成!")
    print("=" * 60)
    print(f"📦 文件: {zip_filename}")
    print(f"📄 文件数: {len(files_to_add)}")
    print(f"📊 总大小: {zip_size / 1024:.2f} KB")
    print(f"📍 位置: {zip_path}")
    print("=" * 60)
    
    return zip_path

def check_file_exists(filename):
    """检查文件是否存在"""
    filepath = os.path.join(current_dir, filename)
    exists = os.path.exists(filepath)
    print(f"{'✅' if exists else '❌'} {filename}: {'存在' if exists else '不存在'}")
    return exists

def main():
    """主函数"""
    print("=" * 60)
    print("        中医诊断按摩系统 - 打包工具")
    print("=" * 60)
    print()
    
    # 检查主要文件
    print("📋 检查核心文件...")
    check_file_exists("phase3_complete_system.py")
    check_file_exists("tcm_mobile_app.html")
    check_file_exists("tcm_web_interface.html")
    check_file_exists("FINAL_COMPLETE.md")
    print()
    
    # 创建压缩包
    zip_path = create_zip_package()
    
    # 创建解压说明
    readme_content = """
中医诊断按摩系统
================

📦 版本：3.0 (完整三阶段)
📅 日期：2024年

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

联系方式
--------

更多问题请查看文档文件。

"""
    
    readme_path = os.path.join(current_dir, "README_PACKAGE.txt")
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    # 添加到压缩包
    with zipfile.ZipFile(zip_path, 'a', zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(readme_path, "README.txt")
    
    print(f"\n✅ 已添加使用说明: README.txt")
    
    # 删除临时文件
    os.remove(readme_path)
    
    print("\n🎊 所有工作已完成!")
    print(f"\n📦 压缩包位置: {zip_path}")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断操作")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()

