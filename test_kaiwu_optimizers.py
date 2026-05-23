#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kaiwu SDK 优化器测试脚本
演示如何使用 CIMOptimizer 和 SimulatedAnnealingOptimizer
"""

import numpy as np
from kaiwu.classical import SimulatedAnnealingOptimizer
from kaiwu.cim import CIMOptimizer
import inspect

def print_optimizer_api():
    """打印优化器的API信息"""
    print("=" * 50)
    print("Kaiwu SDK 优化器 API 信息")
    print("=" * 50)
    
    # 打印 SimulatedAnnealingOptimizer 的签名
    print("1. SimulatedAnnealingOptimizer API:")
    print(f"   类定义: {SimulatedAnnealingOptimizer}")
    print(f"   初始化方法签名: {inspect.signature(SimulatedAnnealingOptimizer.__init__)}")
    
    # 打印 CIMOptimizer 的签名
    print("\n2. CIMOptimizer API:")
    print(f"   类定义: {CIMOptimizer}")
    print(f"   初始化方法签名: {inspect.signature(CIMOptimizer.__init__)}")
    
    # 打印可用的方法
    print("\n3. SimulatedAnnealingOptimizer 可用方法:")
    for method_name in dir(SimulatedAnnealingOptimizer):
        if not method_name.startswith('_'):
            method = getattr(SimulatedAnnealingOptimizer, method_name)
            if callable(method):
                print(f"   - {method_name}: {inspect.signature(method)}")
    
    print("\n4. CIMOptimizer 可用方法:")
    for method_name in dir(CIMOptimizer):
        if not method_name.startswith('_'):
            method = getattr(CIMOptimizer, method_name)
            if callable(method):
                print(f"   - {method_name}: {inspect.signature(method)}")

def test_simple_optimization():
    """测试简单的优化问题"""
    print("\n" + "=" * 50)
    print("测试 Kaiwu SDK 优化器")
    print("=" * 50)
    
    # 定义一个简单的目标函数：f(x) = (x-3)^2，最小值在 x=3
    def objective_function(x):
        return (x[0] - 3) ** 2
    
    # 定义搜索空间：x 在 [0, 10] 之间
    search_space = [
        {
            "name": "x",
            "type": "float",
            "bounds": [0, 10],
            "step": 0.1
        }
    ]
    
    # 1. 测试模拟退火优化器 - 使用正确的API
    print("\n1. 测试 SimulatedAnnealingOptimizer")
    print("-" * 30)
    
    try:
        # 初始化优化器 - 使用正确的参数名
        sa_optimizer = SimulatedAnnealingOptimizer(
            func=objective_function,
            search_space=search_space,
            maximize=False,  # 最小化问题
            initial_temperature=100.0,
            cooling_rate=0.95
        )
        
        # 运行优化
        sa_result = sa_optimizer.optimize(max_iterations=100)
        
        print(f"  优化结果: {sa_result}")
        print("  ✅ 模拟退火优化器测试成功")
    except Exception as e:
        print(f"  ❌ 模拟退火优化器测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # 2. 测试 CIM 优化器 - 使用正确的API
    print("\n2. 测试 CIMOptimizer")
    print("-" * 30)
    
    try:
        # 初始化优化器 - 使用正确的参数名
        cim_optimizer = CIMOptimizer(
            func=objective_function,
            search_space=search_space,
            maximize=False,  # 最小化问题
            num_neurons=100,
            dt=0.01
        )
        
        # 运行优化
        cim_result = cim_optimizer.optimize(max_iterations=100)
        
        print(f"  优化结果: {cim_result}")
        print("  ✅ CIM 优化器测试成功")
    except Exception as e:
        print(f"  ❌ CIM 优化器测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Kaiwu SDK 优化器测试")
    print("=" * 50)
    print("注意：首次使用时，系统会提示您输入 user_id 和 sdk_code")
    print("请准备好您从 Kaiwu 官方获取的凭证")
    print("=" * 50)
    print()
    
    # 打印优化器API信息
    print_optimizer_api()
    
    # 运行简单优化测试
    test_simple_optimization()
    
    print("\n" + "=" * 50)
    print("测试完成！")
    print("=" * 50)
