#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的Kaiwu SDK License生成脚本
"""

import numpy as np
import kaiwu as kw
from kaiwu.cim import CIMOptimizer
from kaiwu.license import init

def simple_license_gen():
    """简单生成license"""
    print("=" * 50)
    print("简单 License 生成脚本")
    print("=" * 50)
    
    # 使用用户提供的凭证
    user_id = "132262260126007298"
    sdk_code = "t07FUrO714gVzvUS37nVkjFClO3zD6"
    
    print(f"\n使用以下凭证生成license：")
    print(f"user_id: {user_id}")
    print(f"sdk_code: {sdk_code}")
    print()
    
    try:
        # 1. 首先调用init函数初始化license
        init(user_id, sdk_code)
        print(f"✅ 已初始化license")
        
        # 2. 设置CheckpointManager的save_dir
        import tempfile
        save_dir = tempfile.mkdtemp()
        kw.common.CheckpointManager.save_dir = save_dir
        print(f"✅ 已设置CheckpointManager.save_dir = {save_dir}")
        
        # 3. 创建一个简单的Ising矩阵
        ising_matrix = np.array([[0, 1], [1, 0]])
        print(f"✅ 已创建Ising矩阵")
        
        # 4. 初始化CIMOptimizer
        optimizer = CIMOptimizer(task_name_prefix="test_license")
        optimizer.set_matrix(ising_matrix)
        print(f"✅ 已初始化CIMOptimizer")
        
        # 5. 调用solve()方法，这会触发真正的license验证和生成
        print(f"\n📡 正在调用solve()方法，这将触发license生成...")
        print(f"   这可能需要几秒钟时间...")
        result = optimizer.solve()
        print(f"✅ solve()方法调用成功！")
        print(f"   结果: {result}")
        
        print(f"\n✅ License生成成功！")
        print(f"✅ 可以开始使用Kaiwu SDK了！")
        
        # 5. 检查license文件是否存在
        import os
        license_dir = os.path.expanduser('~/.kaiwu')
        license_file = os.path.join(license_dir, 'license')
        
        if os.path.exists(license_file):
            print(f"\n📁 License文件位置：{license_file}")
            print(f"📄 文件大小：{os.path.getsize(license_file)} bytes")
            
            # 6. 复制到当前目录
            current_dir = os.getcwd()
            current_license_path = os.path.join(current_dir, 'kaiwu_license')
            import shutil
            shutil.copy2(license_file, current_license_path)
            print(f"📋 License已复制到当前目录：{current_license_path}")
        else:
            print(f"\n⚠️  License文件不存在于默认位置：{license_file}")
            print("   但SDK可能已经在内存中验证成功")
            
    except Exception as e:
        print(f"\n❌ 运行失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 50)
    print("生成流程结束")
    print("=" * 50)

if __name__ == "__main__":
    simple_license_gen()
