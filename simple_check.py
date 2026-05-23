#!/usr/bin/env python3
# 最简单的License检查脚本
import os

license_dir = os.path.expanduser('~/.kaiwu')
license_file = os.path.join(license_dir, 'license')

dir_exists = os.path.exists(license_dir)
file_exists = os.path.exists(license_file)

print('License目录存在:', dir_exists)
print('License文件存在:', file_exists)

if file_exists:
    size = os.path.getsize(license_file)
    print('License文件大小:', size, 'bytes')
    with open(license_file, 'r') as f:
        content = f.read()
        print('License内容前100字符:', content[:100])
    print('✅ License生成成功！')
else:
    print('❌ License未生成')
