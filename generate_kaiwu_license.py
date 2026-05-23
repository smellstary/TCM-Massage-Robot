#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用提供的user_id和sdk_code生成Kaiwu SDK license
"""

import numpy as np
from kaiwu.classical import SimulatedAnnealingOptimizer
from kaiwu.cim import CIMOptimizer
import os

def generate_license():
    """使用提供的凭证生成license"""
    print("=" * 60)
    print("Kaiwu SDK License 生成脚本")
    print("=" * 60)
    print()
    
    # 首先测试本地优化器，确保SDK基本功能正常
    print("1. 测试本地优化器功能...")
    try:
        sa_optimizer = SimulatedAnnealingOptimizer()
        print("   ✅ 本地模拟退火优化器初始化成功")
        
        # 创建简单的Ising矩阵
        ising_matrix = np.array([[0, 1], [1, 0]])
        sa_optimizer.set_matrix(ising_matrix)
        result = sa_optimizer.solve()
        print("   ✅ 本地优化求解成功")
        print(f"   优化结果: {result}")
    except Exception as e:
        print(f"   ❌ 本地优化器测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("2. 生成License（CIM优化器需要License）...")
    print("   注意：首次运行会提示输入user_id和sdk_code")
    print("   请准备好您的凭证！")
    print()
    print("   您提供的凭证：")
    print("   user_id: 132262260126007298")
    print("   sdk_code: t07FUrO714gVzvUS37nVkjFClO3zD6")
    print()
    
    try:
        # 创建一个简单的 Ising 矩阵用于测试
        ising_matrix = np.array([
            [0, 1, 1, 0],
            [1, 0, 1, 1],
            [1, 1, 0, 1],
            [0, 1, 1, 0]
        ])
        
        print("   初始化 CIMOptimizer...")
        optimizer = CIMOptimizer(
            task_name_prefix="massage_optimization",
            wait=True,
            interval=1
        )
        
        print("   设置 Ising 矩阵...")
        optimizer.set_matrix(ising_matrix)
        
        print("   🔔 准备运行优化 - 即将提示输入凭证")
        print("   请在控制台提示时输入上面的user_id和sdk_code")
        print("   输入完成后，License将自动生成")
        print()
        print("   按回车键继续...")
        input()
        
        print("   运行优化求解...")
        print("   ⏳ 正在等待用户输入凭证...")
        
        # 运行优化 - 这将触发 license 生成流程
        # 首次运行会在控制台提示输入 user_id 和 sdk_code
        result = optimizer.solve()
        
        print("   ✅ CIM 优化求解成功！")
        print(f"   优化结果: {result}")
        
        # 检查License是否生成
        print()
        print("3. 检查 License 生成状态...")
        license_dir = os.path.expanduser('~/.kaiwu')
        license_file = os.path.join(license_dir, 'license')
        
        if os.path.exists(license_file):
            print(f"   ✅ License 文件已生成！")
            print(f"   存储位置: {license_file}")
            print(f"   文件大小: {os.path.getsize(license_file)} bytes")
        else:
            print(f"   ⚠️ License 文件未找到")
            print(f"   预期位置: {license_file}")
            print(f"   请检查是否正确输入了凭证")
            
    except Exception as e:
        print(f"   ❌ License 生成失败: {e}")
        print(f"   错误类型: {type(e).__name__}")
        import traceback
        traceback.print_exc()
    
    print()
    print("=" * 60)
    print("生成流程结束！")
    print("=" * 60)
    
if __name__ == "__main__":
    generate_license()
