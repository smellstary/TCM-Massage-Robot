#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
具身人形机器人按摩功能演示脚本
详细演示机器人按摩系统的各项功能
"""

from massage_learner import (
    MassageLearner, RobotMassageController, 
    MassageTechnique, BodyPart
)
import time

def demo_robot_massage_comprehensive():
    """综合演示机器人按摩功能"""
    print("=== 智能中医按摩系统 - 具身人形机器人按摩演示 ===")
    print("=" * 60)
    
    # 1. 初始化系统
    print("\n1. 初始化系统")
    ml = MassageLearner()
    robot_controller = RobotMassageController()
    print("✅ 系统初始化成功")
    print(f"   机器人控制器状态: {'已连接' if robot_controller.is_connected else '未连接'}")
    
    # 2. 连接机器人
    print("\n2. 连接机器人")
    if robot_controller.connect_to_robot():
        print("✅ 机器人连接成功")
        
        # 3. 显示机器人状态
        print("\n3. 机器人初始状态")
        robot_state = robot_controller.get_robot_state()
        print(f"   电池电量: {robot_state.battery_level:.1f}%")
        print(f"   系统温度: {robot_state.system_temperature:.1f}°C")
        print(f"   机器人状态: {robot_state.status}")
        
        # 4. 生成按摩序列演示
        print("\n4. 生成按摩序列演示")
        
        # 4.1 生成颈部按压按摩序列
        print("   4.1 生成颈部按压按摩序列")
        neck_press_seq = robot_controller.generate_massage_sequence(
            patient_id="PATIENT001",
            technique=MassageTechnique.PRESSING,
            body_part=BodyPart.NECK,
            duration=10.0
        )
        print(f"   序列ID: {neck_press_seq.sequence_id}")
        print(f"   描述: {neck_press_seq.description}")
        print(f"   总时长: {neck_press_seq.duration:.1f} 秒")
        print(f"   动作命令数: {len(neck_press_seq.commands)}")
        
        # 4.2 生成肩部揉捏按摩序列
        print("\n   4.2 生成肩部揉捏按摩序列")
        shoulder_knead_seq = robot_controller.generate_massage_sequence(
            patient_id="PATIENT001",
            technique=MassageTechnique.KNEADING,
            body_part=BodyPart.SHOULDERS,
            duration=8.0
        )
        print(f"   序列ID: {shoulder_knead_seq.sequence_id}")
        print(f"   描述: {shoulder_knead_seq.description}")
        print(f"   总时长: {shoulder_knead_seq.duration:.1f} 秒")
        print(f"   动作命令数: {len(shoulder_knead_seq.commands)}")
        
        # 5. 执行按摩演示
        print("\n5. 执行按摩演示")
        
        # 5.1 执行颈部按压按摩
        print("   5.1 执行颈部按压按摩")
        result = robot_controller.execute_action_sequence(neck_press_seq)
        print(f"   按摩结果: {result['status']}")
        print(f"   执行命令数: {result['total_commands']}")
        print(f"   成功命令数: {result['success_count']}")
        
        # 5.2 执行肩部揉捏按摩
        print("\n   5.2 执行肩部揉捏按摩")
        result = robot_controller.execute_action_sequence(shoulder_knead_seq)
        print(f"   按摩结果: {result['status']}")
        print(f"   执行命令数: {result['total_commands']}")
        print(f"   成功命令数: {result['success_count']}")
        
        # 6. 穴位按摩演示
        print("\n6. 穴位按摩演示")
        
        # 6.1 执行风池穴按摩
        print("   6.1 执行风池穴按摩")
        result = robot_controller.perform_acupoint_massage(
            patient_id="PATIENT001",
            acupoint="fengchi",
            duration=5.0
        )
        print(f"   按摩结果: {result['status']}")
        
        # 6.2 执行肩井穴按摩
        print("\n   6.2 执行肩井穴按摩")
        result = robot_controller.perform_acupoint_massage(
            patient_id="PATIENT001",
            acupoint="jianjing",
            duration=5.0
        )
        print(f"   按摩结果: {result['status']}")
        
        # 7. 安全状态检查
        print("\n7. 机器人安全状态检查")
        safety_status = robot_controller.get_safety_status()
        print(f"   整体安全状态: {safety_status['overall_status']}")
        print(f"   安全警告: {safety_status['warnings']}")
        print(f"   安全问题: {safety_status['issues']}")
        
        # 8. 检查机器人状态变化
        print("\n8. 机器人状态变化")
        robot_state = robot_controller.get_robot_state()
        print(f"   电池电量: {robot_state.battery_level:.1f}%")
        print(f"   系统温度: {robot_state.system_temperature:.1f}°C")
        
        # 9. 断开机器人连接
        print("\n9. 断开机器人连接")
        robot_controller.disconnect_from_robot()
        print("✅ 机器人断开成功")
        
    else:
        print("❌ 机器人连接失败")
        return False
    
    print("\n" + "=" * 60)
    print("✅ 具身人形机器人按摩演示完成")
    return True

def demo_robot_massage_simple():
    """简单演示机器人按摩功能"""
    print("=== 智能中医按摩系统 - 机器人按摩快速演示 ===")
    print("=" * 50)
    
    # 1. 初始化系统
    ml = MassageLearner()
    print("✅ 系统初始化成功")
    
    # 2. 连接机器人
    if ml.connect_robot():
        # 3. 执行简单按摩
        print("\n执行颈部按压按摩...")
        result = ml.perform_robot_massage(
            patient_id="TEST001",
            technique="按压",
            body_part="颈部",
            duration=8.0
        )
        
        print(f"\n按摩结果:")
        print(f"   状态: {result['status']}")
        print(f"   命令数: {result['total_commands']}")
        print(f"   成功数: {result['success_count']}")
        
        # 4. 断开连接
        ml.disconnect_robot()
        print("\n✅ 机器人按摩演示完成")
    
    else:
        print("❌ 机器人连接失败")

def demo_robot_massage_with_ml():
    """演示通过MassageLearner类使用机器人按摩"""
    print("\n" + "=" * 60)
    print("=== 通过MassageLearner使用机器人按摩 ===")
    print("=" * 60)
    
    # 1. 初始化MassageLearner
    ml = MassageLearner()
    
    # 2. 连接机器人
    print("\n1. 连接机器人")
    if ml.connect_robot():
        print("✅ 机器人连接成功")
        
        # 3. 执行多种按摩技术演示
        print("\n2. 执行多种按摩技术")
        
        # 3.1 按压按摩
        print("   2.1 肩部按压按摩")
        result = ml.perform_robot_massage(
            patient_id="PATIENT001",
            technique="按压",
            body_part="肩膀",
            duration=6.0
        )
        print(f"   结果: {result['status']}")
        
        # 3.2 揉捏按摩
        print("\n   2.2 背部揉捏按摩")
        result = ml.perform_robot_massage(
            patient_id="PATIENT001",
            technique="揉捏",
            body_part="背部",
            duration=6.0
        )
        print(f"   结果: {result['status']}")
        
        # 3.3 叩击按摩
        print("\n   2.3 背部叩击按摩")
        result = ml.perform_robot_massage(
            patient_id="PATIENT001",
            technique="叩击",
            body_part="背部",
            duration=6.0
        )
        print(f"   结果: {result['status']}")
        
        # 4. 穴位按摩
        print("\n3. 穴位按摩演示")
        
        # 4.1 太阳穴按摩
        print("   3.1 太阳穴按摩")
        result = ml.perform_robot_acupoint_massage(
            patient_id="PATIENT001",
            acupoint="taiyang",
            duration=4.0
        )
        print(f"   结果: {result['status']}")
        
        # 4.2 合谷穴按摩
        print("\n   3.2 合谷穴按摩")
        result = ml.perform_robot_acupoint_massage(
            patient_id="PATIENT001",
            acupoint="hegu",
            duration=4.0
        )
        print(f"   结果: {result['status']}")
        
        # 5. 断开连接
        ml.disconnect_robot()
        print("\n✅ 演示完成")
    
    else:
        print("❌ 机器人连接失败")

if __name__ == "__main__":
    # 执行综合演示
    demo_robot_massage_comprehensive()
    
    # 执行简单演示
    demo_robot_massage_simple()
    
    # 执行通过MassageLearner的演示
    demo_robot_massage_with_ml()
    
    print("\n" + "=" * 60)
    print("🎉 所有机器人按摩演示完成")
    print("✅ 具身人形机器人控制系统已成功集成")
    print("✅ 可以进行具体的按摩操作")
    print("=" * 60)