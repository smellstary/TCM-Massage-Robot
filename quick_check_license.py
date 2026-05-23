#!/usr/bin/env python3
# 简单的License检查脚本
import os

# 获取License目录和文件路径
license_dir = os.path.expanduser('~/.kaiwu')
license_file = os.path.join(license_dir, 'license')

print("✅ 检查 License 实际状态:")
print(f"   License目录: {license_dir}")
print(f"   目录存在: {os.path.exists(license_dir)}")
print(f"   License文件: {license_file}")
print(f"   文件存在: {os.path.exists(license_file)}")

if os.path.exists(license_file):
    print(f"   文件大小: {os.path.getsize(license_file)} bytes")
    # 读取文件内容
    try:
        with open(license_file, 'r') as f:
            content = f.read()
            print(f"   文件内容: {content[:100]}...")
        print("✅ License 生成成功！")
    except Exception as e:
        print(f"⚠️  读取文件失败: {e}")
else:
    print("❌ License 未生成")
    print("\n请按照以下步骤生成 License:")
    print("1. 运行命令: python simple_license_gen.py")
    print("2. 首次运行会提示输入凭证")
    print("3. 输入您提供的 user_id 和 sdk_code")
    print("4. 完成后重新运行此脚本检查")
