#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kaiwu SDK Ising 优化器测试脚本
演示如何使用 CIMOptimizer 和 SimulatedAnnealingOptimizer
"""

import numpy as np
from kaiwu.classical import SimulatedAnnealingOptimizer
from kaiwu.cim import CIMOptimizer

def explain_license_process():
    """解释首次使用时的license生成流程"""
    print("=" * 60)
    print("Kaiwu SDK 首次使用 License 生成流程")
    print("=" * 60)
    print("\n1. 当您首次使用 CIMOptimizer/SimulatedAnnealingOptimizer 时，")
    print("   系统会在控制台提示您输入 user_id 和 sdk_code。")
    print()
    print("2. 您需要从 Kaiwu 官方获取这些凭证：")
    print("   - user_id: 您的 Kaiwu 平台用户 ID")
    print("   - sdk_code: 分配给您的 SDK 授权码")
    print()
    print("3. 输入完成后，系统会自动生成 license 文件，")
    print("   后续使用将不再需要重复输入。")
    print()
    print("4. License 文件通常会保存在以下位置：")
    print("   - Windows: %USERPROFILE%\.kaiwu\license")
    print("   - Linux/macOS: ~/.kaiwu/license")
    print()
    print("5. 如果遇到 license 相关问题，请联系 Kaiwu 官方支持。")
    print("=" * 60)

def test_ising_optimization():
    """测试基于 Ising 模型的优化"""
    print("\n" + "=" * 60)
    print("Kaiwu SDK Ising 优化器测试")
    print("=" * 60)
    
    # 定义一个简单的 Ising 矩阵（用于演示）
    # Ising 模型：H = -sum(J_ij * s_i * s_j) - sum(h_i * s_i)
    # 这里我们使用一个 4x4 的简单矩阵
    print("\n1. 创建测试用的 Ising 矩阵：")
    print("   矩阵维度: 4x4")
    
    # 简单的 Ising 矩阵示例
    ising_matrix = np.array([
        [0, 1, 1, 0],
        [1, 0, 1, 1],
        [1, 1, 0, 1],
        [0, 1, 1, 0]
    ])
    
    print(f"   Ising 矩阵:\n{ising_matrix}")
    
    # 2. 测试模拟退火优化器（本地）
    print("\n2. 测试 SimulatedAnnealingOptimizer (本地模拟退火)")
    print("-" * 40)
    
    try:
        # 初始化优化器
        sa_optimizer = SimulatedAnnealingOptimizer(
            initial_temperature=100,  # 初始温度
            alpha=0.95,               # 降温速率
            iterations_per_t=50,       # 每个温度下的迭代次数
            verbose=True               # 显示详细信息
        )
        
        print("   ✅ 优化器初始化成功")
        
        # 设置 Ising 矩阵
        sa_optimizer.set_matrix(ising_matrix)
        
        # 运行优化
        print("   开始运行优化...")
        sa_result = sa_optimizer.solve()
        
        print(f"   优化结果: {sa_result}")
        print("   ✅ 模拟退火优化器测试成功")
        
    except Exception as e:
        print(f"   ❌ 模拟退火优化器测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # 3. 测试 CIM 优化器（可能需要 license）
    print("\n3. 测试 CIMOptimizer (云端 CIM 优化)")
    print("-" * 40)
    print("   注意：首次使用时会提示输入 user_id 和 sdk_code")
    print("   请准备好从 Kaiwu 官方获取的凭证")
    
    try:
        # 初始化优化器
        # task_name_prefix: 任务名称前缀，用于区分不同任务
        cim_optimizer = CIMOptimizer(
            task_name_prefix="test_massage_optimization",
            wait=True,  # 等待任务完成
            interval=1   # 查询结果的时间间隔（秒）
        )
        
        print("   ✅ 优化器初始化成功")
        
        # 设置 Ising 矩阵
        cim_optimizer.set_matrix(ising_matrix)
        
        # 运行优化 - 首次运行会提示输入 user_id 和 sdk_code
        print("   开始运行优化...")
        print("   首次运行会提示输入 user_id 和 sdk_code...")
        # 注意：实际运行时会在此处等待用户输入
        # cim_result = cim_optimizer.solve()
        
        print("   ✅ CIM 优化器初始化测试成功")
        print("   （实际优化需要输入 user_id 和 sdk_code）")
        
    except Exception as e:
        print(f"   ❌ CIM 优化器测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

def explain_optimizer_usage():
    """解释优化器的实际使用方法"""
    print("\n" + "=" * 60)
    print("Kaiwu SDK 优化器实际使用方法")
    print("=" * 60)
    print("\n1. 两种优化器的区别：")
    print("   - SimulatedAnnealingOptimizer: 本地运行的模拟退火算法")
    print("   - CIMOptimizer: 云端运行的 CIM (Coherent Ising Machine) 算法")
    print()
    print("2. 适用场景：")
    print("   - 适用于求解组合优化问题")
    print("   - 需要将问题转换为 Ising 模型")
    print("   - 例如：按摩路径优化、穴位选择、机器人运动规划")
    print()
    print("3. 使用步骤：")
    print("   a) 将您的优化问题转换为 Ising 模型（构建 J 矩阵）")
    print("   b) 初始化优化器")
    print("   c) 设置 Ising 矩阵：optimizer.set_matrix(ising_matrix)")
    print("   d) 运行优化：result = optimizer.solve()")
    print("   e) 处理优化结果")
    print()
    print("4. 在按摩系统中的应用：")
    print("   - 可以用于优化按摩路径，减少机器人移动距离")
    print("   - 可以用于优化穴位选择，找到最佳的穴位组合")
    print("   - 可以用于优化机器人关节运动，提高按摩效率")
    print("=" * 60)

if __name__ == "__main__":
    print("Kaiwu SDK 优化器使用指南")
    
    # 解释 license 生成流程
    explain_license_process()
    
    # 解释优化器使用方法
    explain_optimizer_usage()
    
    # 测试优化器
    test_ising_optimization()
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
