#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试license实际保存位置
"""

import os
import tempfile
import glob
from kaiwu.license import init

def is_license_file(file_path):
    """判断是否为license文件，排除Python脚本"""
    # 排除Python脚本文件
    if file_path.endswith('.py') or file_path.endswith('.pyc') or file_path.endswith('.pyd'):
        return False
    # 排除markdown文件
    if file_path.endswith('.md') or file_path.endswith('.MD'):
        return False
    # 包含license关键词的文件
    if 'license' in file_path.lower():
        return True
    # 名为license的文件，不区分大小写
    if os.path.basename(file_path).lower() == 'license':
        return True
    return False

def test_license_location():
    """测试license实际保存位置"""
    print("=" * 50)
    print("测试license保存位置")
    print("=" * 50)
    
    # 使用用户提供的凭证
    user_id = "132262260126007298"
    sdk_code = "t07FUrO714gVzvUS37nVkjFClO3zD6"
    
    # 获取用户主目录
    home_dir = os.path.expanduser("~")
    
    # 获取Python包安装目录
    import sys
    python_path = sys.executable
    python_dir = os.path.dirname(python_path)
    
    # 检查常见的license目录
    possible_dirs = [
        home_dir,
        os.path.join(home_dir, ".kaiwu"),
        os.path.join(home_dir, ".qboson"),
        os.path.join(home_dir, "qboson"),
        os.path.join(home_dir, "kaiwu"),
        os.path.join(home_dir, ".config"),
        os.path.join(home_dir, "AppData"),
        os.path.join(home_dir, "AppData", "Roaming"),
        os.path.join(home_dir, "AppData", "Local"),
        tempfile.gettempdir(),
        python_dir,
        os.path.join(python_dir, "Lib"),
        os.path.join(python_dir, "Lib", "site-packages"),
        os.path.join(python_dir, "Lib", "site-packages", "kaiwu"),
        ".",
    ]
    
    def find_license_files():
        """查找所有可能的license文件"""
        license_files = []
        for dir_path in possible_dirs:
            if os.path.exists(dir_path):
                # 查找包含license的文件
                for file_path in glob.glob(os.path.join(dir_path, "*license*")):
                    if is_license_file(file_path):
                        license_files.append(file_path)
                # 查找名为license的文件
                license_file_path = os.path.join(dir_path, "license")
                if os.path.exists(license_file_path):
                    license_files.append(license_file_path)
        return license_files
    
    print("\n生成license前，查找所有可能的license文件：")
    before_files = find_license_files()
    if before_files:
        for file_path in before_files:
            size = os.path.getsize(file_path)
            print(f"✓ 找到license文件: {file_path} ({size} bytes)")
    else:
        print("✗ 没有找到license文件")
    
    # 调用init函数生成license
    print("\n正在生成license...")
    try:
        init(user_id, sdk_code)
        print("✅ License生成成功！")
    except Exception as e:
        print(f"❌ License生成失败: {e}")
        return
    
    print("\n生成license后，查找所有可能的license文件：")
    after_files = find_license_files()
    if after_files:
        for file_path in after_files:
            if file_path not in before_files:
                size = os.path.getsize(file_path)
                print(f"✓ 新增license文件: {file_path} ({size} bytes)")
                # 尝试读取文件内容
                try:
                    with open(file_path, 'rb') as f:
                        content = f.read(200)
                        # 尝试解码为utf-8
                        try:
                            text_content = content.decode('utf-8')
                            print(f"  内容前200字符: {text_content}")
                        except UnicodeDecodeError:
                            # 二进制文件，显示十六进制
                            hex_content = content.hex()[:100] + "..." if len(content) > 100 else content.hex()
                            print(f"  二进制内容前100字节: {hex_content}")
                except Exception as e:
                    print(f"  无法读取文件: {e}")
            else:
                print(f"  已存在的文件: {file_path}")
    else:
        print("✗ 没有找到license文件")
    
    # 检查整个系统中的license文件
    print("\n检查系统中的license文件：")
    try:
        # 在用户目录中搜索
        user_license_files = glob.glob(os.path.join(home_dir, "**", "*license*"), recursive=True)
        user_license_files += glob.glob(os.path.join(home_dir, "**", "license"), recursive=True)
        
        # 过滤有效license文件
        valid_license_files = [f for f in user_license_files if is_license_file(f)]
        
        if valid_license_files:
            print(f"✓ 在用户目录中找到 {len(valid_license_files)} 个可能的license文件")
            for file_path in valid_license_files[:10]:  # 只显示前10个
                size = os.path.getsize(file_path)
                print(f"  - {file_path} ({size} bytes)")
            if len(valid_license_files) > 10:
                print(f"  ... 还有 {len(valid_license_files) - 10} 个文件未显示")
        else:
            print("✗ 在用户目录中没有找到license文件")
    except Exception as e:
        print(f"❌ 搜索文件失败: {e}")
    
    print("\n" + "=" * 50)
    print("测试结束")
    print("=" * 50)

if __name__ == "__main__":
    test_license_location()