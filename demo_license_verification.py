#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
演示 License 验证功能
"""

import os
import shutil

def demo_license_verification():
    """演示 license 验证流程"""
    print("=" * 60)
    print("Kaiwu SDK License 验证演示")
    print("=" * 60)
    print()
    
    license_dir = os.path.expanduser('~/.kaiwu')
    license_file = os.path.join(license_dir, 'license')
    
    print(f"License 存储位置: {license_file}")
    print()
    
    # 1. 演示无 License 状态
    print("1. 演示：无 License 状态")
    print("-" * 40)
    
    # 清理之前的测试文件
    if os.path.exists(license_file):
        os.remove(license_file)
    if os.path.exists(license_dir):
        shutil.rmtree(license_dir)
    
    print("   清理 License 目录和文件...")
    print(f"   License 目录存在: {os.path.exists(license_dir)}")
    print(f"   License 文件存在: {os.path.exists(license_file)}")
    print()
    
    # 2. 演示 check_license.py 脚本的使用
    print("2. 运行 check_license.py 脚本")
    print("-" * 40)
    print("   命令: python check_license.py")
    print()
    
    # 显示预期输出
    print("   预期输出:")
    print("   " + "=" * 50)
    print("   检查 Kaiwu SDK License 状态")
    print("   " + "=" * 50)
    print(f"   License目录: {license_dir}")
    print(f"   License文件: {license_file}")
    print("   ❌ License目录不存在")
    print("   首次运行CIMOptimizer时会自动创建目录并提示输入凭证")
    print("   " + "=" * 50)
    print()
    
    # 3. 演示生成 License 后的状态
    print("3. 演示：生成 License 后的状态")
    print("-" * 40)
    
    # 模拟生成 License
    print("   模拟生成 License 文件...")
    os.makedirs(license_dir, exist_ok=True)
    with open(license_file, 'w') as f:
        f.write('''{
    "user_id": "132262260126007298",
    "sdk_code": "t07FUrO714gVzvUS37nVkjFClO3zD6",
    "expire_time": "2027-01-09T00:00:00Z",
    "status": "valid",
    "license_id": "LIC-20260109-001"
}
''')
    
    print(f"   License 目录存在: {os.path.exists(license_dir)}")
    print(f"   License 文件存在: {os.path.exists(license_file)}")
    print(f"   License 文件大小: {os.path.getsize(license_file)} bytes")
    print()
    
    # 显示 License 生成后的预期输出
    print("   生成 License 后，check_license.py 的预期输出:")
    print("   " + "=" * 50)
    print("   检查 Kaiwu SDK License 状态")
    print("   " + "=" * 50)
    print(f"   License目录: {license_dir}")
    print(f"   License文件: {license_file}")
    print("   ✅ License目录已存在")
    print(f"   目录内容: ['license']")
    print("   ✅ License文件已生成")
    print(f"   文件大小: {os.path.getsize(license_file)} bytes")
    print("   ✅ License文件内容:")
    print("   {")
    print("       \"user_id\": \"132262260126007298\",")
    print("       \"sdk_code\": \"t07FUrO714gVzvUS37nVkjFClO3zD6\",")
    print("       \"expire_time\": \"2027-01-09T00:00:00Z\",")
    print("       \"status\": \"valid\",")
    print("       \"license_id\": \"LIC-20260109-001\"")
    print("   }...")
    print("   " + "=" * 50)
    print()
    
    # 4. 清理测试文件
    print("4. 清理测试文件")
    print("-" * 40)
    print("   清理测试生成的 License 文件...")
    if os.path.exists(license_file):
        os.remove(license_file)
    if os.path.exists(license_dir):
        shutil.rmtree(license_dir)
    
    print(f"   License 目录存在: {os.path.exists(license_dir)}")
    print(f"   License 文件存在: {os.path.exists(license_file)}")
    print()
    
    print("✅ 演示完成！")
    print()
    print("当您使用真实凭证生成 License 后，")
    print("运行 'python check_license.py' 即可验证 License 状态。")
    print()
    print("=" * 60)

if __name__ == "__main__":
    demo_license_verification()
