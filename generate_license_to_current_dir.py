#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将 Kaiwu SDK License 生成到当前目录的脚本
"""

import os
import shutil
from kaiwu.license import init as init_license

# 配置用户凭证
USER_ID = "132262260126007298"
SDK_CODE = "t07FUrO714gVzvUS37nVkjFClO3zD6"

def generate_license():
    """生成license并复制到当前目录"""
    print("=" * 50)
    print("生成 Kaiwu SDK License 到当前目录")
    print("=" * 50)
    
    try:
        # 生成license文件到默认位置
        print(f"正在生成license...")
        print(f"user_id: {USER_ID}")
        print(f"sdk_code: {SDK_CODE}")
        print()
        init_license(USER_ID, SDK_CODE)
        print("✅ License生成成功！")
        
        # 获取默认license文件路径
        license_dir = os.path.expanduser('~/.kaiwu')
        default_license_path = os.path.join(license_dir, 'license')
        
        # 复制到当前目录
        current_dir = os.getcwd()
        current_license_path = os.path.join(current_dir, 'kaiwu_license')
        
        if os.path.exists(default_license_path):
            shutil.copy2(default_license_path, current_license_path)
            print(f"✅ License已复制到当前目录：{current_license_path}")
            print(f"文件大小：{os.path.getsize(current_license_path)} bytes")
        else:
            print(f"❌ 无法找到默认license文件：{default_license_path}")
            
    except Exception as e:
        print(f"\n❌ 生成失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("=" * 50)

if __name__ == "__main__":
    generate_license()