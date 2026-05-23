#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 check_license.py 脚本的功能
"""

import os
import subprocess

def test_check_license():
    """测试 check_license.py 脚本"""
    print("=" * 50)
    print("测试 check_license.py 功能")
    print("=" * 50)
    
    # 1. 测试脚本是否存在
    script_path = "check_license.py"
    if os.path.exists(script_path):
        print(f"✅ 脚本存在: {script_path}")
    else:
        print(f"❌ 脚本不存在: {script_path}")
        return
    
    # 2. 运行脚本并捕获输出
    print("\n运行 check_license.py 脚本...")
    result = subprocess.run(["python", script_path], capture_output=True, text=True)
    
    print(f"\n返回码: {result.returncode}")
    print(f"\n标准输出:")
    print(result.stdout)
    
    if result.stderr:
        print(f"\n标准错误:")
        print(result.stderr)
    
    print("\n" + "=" * 50)
    print("测试完成！")
    print("=" * 50)

if __name__ == "__main__":
    test_check_license()
