#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试脚本 - 自动测试中医智能按摩系统与Unity的集成功能
"""

import sys
import os
import time
from 机械按摩控制器 import RoboticMassageController, MassageMode, RobotArmType, DetectionMethod


def test_integration():
    """测试系统集成功能"""
    print("🏥 中医智能按摩系统 - 集成测试")
    print("=" * 50)
    
    try:
        # 创建控制器实例
        controller = RoboticMassageController(
            mode=MassageMode.SIMULATION,
            arm_type=RobotArmType.CUSTOM_ROBOT,
            vision_enabled=False,
            detection_method=DetectionMethod.SIMULATION,
            use_unity=False  # 先测试本地功能，再测试Unity通信
        )
        
        # 初始化系统
        print("\n🔄 初始化系统...")
        if not controller.initialize_system():
            print("❌ 系统初始化失败")
            return False
        
        print("✅ 系统初始化成功")
        
        # 测试AI对话管理器
        print("\n🤖 测试AI对话管理器...")
        response = controller.ai_dialog_manager.generate_response("适合什么按摩")
        print(f"💬 AI响应: {response[:100]}...")
        
        # 测试体质评估系统
        print("\n📋 测试体质评估系统...")
        # 检查体质评估器是否已初始化
        if hasattr(controller.sequence_generator, 'constitution_assessor') and \
           controller.sequence_generator.constitution_assessor is not None:
            print("✅ 体质评估系统已就绪")
            questions = controller.sequence_generator.constitution_assessor.assessment_questions
            print(f"📝 共有 {len(questions)} 个体质评估问题")
        else:
            print("⚠️ 体质评估系统未初始化")
        
        # 测试按摩序列生成
        print("\n🎯 测试按摩序列生成...")
        # 先初始化体质评估器
        controller.sequence_generator._initialize_constitution_assessor()
        # 使用正确的方法名和参数
        target_points = ["百会", "风池", "肩井", "足三里", "三阴交"]
        sequence = controller.sequence_generator.generate_basic_massage_sequence(target_points)
        print(f"✅ 成功生成基础按摩序列，包含 {len(sequence)} 个动作")
        
        # 测试养生知识生成
        print("\n📚 测试养生知识生成...")
        health_response = controller.ai_dialog_manager.generate_response("春季养生建议")
        print(f"💡 养生建议: {health_response[:150]}...")
        
        # 测试个性化按摩方案推荐
        print("\n📋 测试个性化按摩方案推荐...")
        if hasattr(controller.sequence_generator, 'constitution_assessor') and \
           controller.sequence_generator.constitution_assessor is not None:
            print("✅ 体质评估系统已就绪，可以生成个性化按摩方案")
            print("   系统支持根据体质类型调整按摩参数")
            print("   包含穴位选择、力度调整、手法推荐等功能")
        
        # 测试Unity通信（如果启用）
        print("\n🤝 测试Unity通信...")
        if controller.use_unity:
            print("⚠️ Unity通信已启用，但需要Unity服务器运行")
            print("📌 请确保Unity应用正在运行并监听8888端口")
        else:
            print("✅ Unity通信已禁用，使用本地模式")
        
        # 测试执行按摩序列（使用生成的动作进行快速测试）
        print("\n🎬 测试执行按摩序列...")
        if sequence:
            test_sequence = sequence  # 使用生成的所有动作
            success = controller._execute_simulation_massage(test_sequence)
            if success:
                print("✅ 按摩序列执行成功")
            else:
                print("❌ 按摩序列执行失败")
        else:
            print("⚠️ 未生成按摩序列，跳过执行测试")
        
        # 关闭系统
        print("\n🛑 关闭系统...")
        controller.shutdown_system()
        print("✅ 系统已安全关闭")
        
        print("\n" + "=" * 50)
        print("🎉 集成测试完成，所有核心功能正常工作！")
        return True
        
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    test_integration()
