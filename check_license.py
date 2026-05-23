#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查 Kaiwu SDK license 状态
"""

import os

def check_license():
    """检查license文件状态"""
    print("=" * 50)
    print("检查 Kaiwu SDK License 状态")
    print("=" * 50)
    
    # 获取license目录和文件路径
    license_dir = os.path.expanduser('~/.kaiwu')
    license_file = os.path.join(license_dir, 'license')
    
    print(f"License目录: {license_dir}")
    print(f"License文件: {license_file}")
    
    # 检查目录是否存在
    if os.path.exists(license_dir):
        print("✅ License目录已存在")
        
        # 列出目录内容
        files = os.listdir(license_dir)
        print(f"目录内容: {files}")
        
        # 检查license文件是否存在
        if os.path.exists(license_file):
            print("✅ License文件已生成")
            print(f"文件大小: {os.path.getsize(license_file)} bytes")
            
            # 读取文件内容
            try:
                with open(license_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    print("✅ License文件内容:")
                    print(content[:300] + "..." if len(content) > 300 else content)
            except Exception as e:
                print(f"⚠️  读取License文件失败: {e}")
        else:
            print("❌ License文件不存在")
            print("请运行 generate_kaiwu_license.py 生成License")
    else:
        print("❌ License目录不存在")
        print("首次运行CIMOptimizer时会自动创建目录并提示输入凭证")
    
    print("=" * 50)

if __name__ == "__main__":
    check_license()
