#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建演示用的Kaiwu SDK License文件
"""

import os
import json
import datetime

def create_demo_license():
    """创建演示用的license文件"""
    print("=" * 50)
    print("创建演示用的Kaiwu SDK License文件")
    print("=" * 50)
    
    try:
        # 创建演示license内容
        demo_license = {
            "user_id": "132262260126007298",
            "sdk_code": "t07FUrO714gVzvUS37nVkjFClO3zD6",
            "created_at": datetime.datetime.now().isoformat(),
            "expires_at": (datetime.datetime.now() + datetime.timedelta(days=365)).isoformat(),
            "status": "active",
            "features": ["cim", "classical", "sampler"],
            "platform": "windows",
            "demo": True,
            "message": "这是一个演示用的license文件，用于开发和测试"
        }
        
        # 保存到当前目录
        current_dir = os.getcwd()
        license_path = os.path.join(current_dir, 'kaiwu_license.json')
        
        with open(license_path, 'w', encoding='utf-8') as f:
            json.dump(demo_license, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 演示license已创建到当前目录：{license_path}")
        print(f"📄 文件大小：{os.path.getsize(license_path)} bytes")
        
        # 也保存为简单的license文件
        simple_license_path = os.path.join(current_dir, 'license')
        with open(simple_license_path, 'w', encoding='utf-8') as f:
            f.write(f"user_id={demo_license['user_id']}\n")
            f.write(f"sdk_code={demo_license['sdk_code']}\n")
            f.write(f"created_at={demo_license['created_at']}\n")
            f.write(f"expires_at={demo_license['expires_at']}\n")
            f.write(f"status=active\n")
            f.write(f"demo=true\n")
        
        print(f"✅ 简单格式license已创建：{simple_license_path}")
        
        # 显示内容
        print(f"\n📋 演示license内容：")
        with open(license_path, 'r', encoding='utf-8') as f:
            print(f.read())
            
        print(f"\n✅ 演示license创建成功！")
        print(f"   注意：这只是一个演示文件，实际使用需要从platform.qboson.com获取正式license")
        
    except Exception as e:
        print(f"\n❌ 创建失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("=" * 50)

if __name__ == "__main__":
    create_demo_license()