#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
机器人平台支持测试脚本
Test script for Robot Platform Support
"""

import numpy as np
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from massage_learner import RobotMassageController, RobotConnector

def test_robot_platforms():
    """测试机器人平台支持功能"""
    print("🚀 开始测试机器人平台支持功能...")
    
    # 创建机器人按摩控制器实例
    robot_controller = RobotMassageController()
    
    # 测试1: 获取支持的平台列表
    print("\n=== 测试1: 获取支持的平台列表 ===")
    supported_platforms = robot_controller.get_supported_platforms()
    print(f"✅ 支持的机器人平台: {supported_platforms}")
    
    # 测试2: 设置不同的机器人平台
    print("\n=== 测试2: 设置不同的机器人平台 ===")
    test_platforms = ['ros2', 'nvidia_isaac', 'pyrobot', 'robodk']
    
    for platform in test_platforms:
        success = robot_controller.set_platform(platform)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  设置平台 {platform}: {status}")
    
    # 测试3: 设置平台配置
    print("\n=== 测试3: 设置平台配置 ===")
    config = {
        'ros_domain_id': 1,
        'node_name': 'test_massage_controller'
    }
    success = robot_controller.set_platform_config(config)
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"  设置平台配置: {status}")
    
    # 测试4: 获取平台配置
    print("\n=== 测试4: 获取平台配置 ===")
    platform_config = robot_controller.get_platform_config()
    print(f"✅ 当前平台配置: {platform_config}")
    
    # 测试5: 搜索不同平台的机器人
    print("\n=== 测试5: 搜索不同平台的机器人 ===")
    
    for platform in test_platforms:
        robot_controller.set_platform(platform)
        print(f"\n🔍 搜索平台 {platform} 上的机器人...")
        robots = robot_controller.search_robots(timeout=2.0)
        print(f"  发现 {len(robots)} 个机器人:")
        for robot in robots:
            print(f"    - {robot.name} ({robot.robot_id}) - {robot.ip_address}:{robot.port} - 状态: {robot.status}")
    
    # 测试6: 连接到机器人
    print("\n=== 测试6: 连接到机器人 ===")
    
    for platform in test_platforms:
        robot_controller.set_platform(platform)
        print(f"\n🔌 尝试连接平台 {platform} 上的机器人...")
        robots = robot_controller.search_robots(timeout=2.0)
        
        if robots:
            # 尝试连接第一个机器人
            success = robot_controller.connect_to_robot_by_id(robots[0].robot_id)
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"  连接到机器人 {robots[0].name}: {status}")
            
            # 断开连接
            if success:
                robot_controller.disconnect_from_robot()
                print("  ✅ 已断开连接")
        else:
            print(f"  ❌ 未发现可用机器人")
    
    # 测试7: 发送命令到机器人
    print("\n=== 测试7: 发送命令到机器人 ===")
    
    # 设置为自定义平台
    robot_controller.set_platform('custom')
    
    # 连接到自定义平台机器人
    robots = robot_controller.search_robots(timeout=2.0)
    if robots:
        success = robot_controller.connect_to_robot_by_id(robots[0].robot_id)
        if success:
            # 发送测试命令
            test_command = {
                'command_type': 'move',
                'target_position': [0.1, 0.2, 0.3],
                'pressure': 5.0,
                'speed': 0.2,
                'duration': 2.0,
                'technique': 'pressing'
            }
            
            command_success = robot_controller.send_command(test_command)
            status = "✅ PASS" if command_success else "❌ FAIL"
            print(f"  发送命令到机器人: {status}")
            
            # 断开连接
            robot_controller.disconnect_from_robot()
    
    print("\n" + "="*50)
    print("🎉 机器人平台支持功能测试完成！")
    print("="*50)

def test_robot_connector_directly():
    """直接测试RobotConnector类"""
    print("\n" + "="*50)
    print("🔧 直接测试RobotConnector类")
    print("="*50)
    
    connector = RobotConnector()
    
    # 测试获取支持的平台
    supported_platforms = connector.get_supported_platforms()
    print(f"✅ 支持的平台列表: {supported_platforms}")
    
    # 测试设置平台
    success = connector.set_platform('aws_robomaker')
    print(f"设置平台 aws_robomaker: {'✅ PASS' if success else '❌ FAIL'}")
    
    # 测试搜索机器人
    robots = connector.search_robots(timeout=2.0)
    print(f"从AWS RoboMaker搜索机器人: 发现 {len(robots)} 个机器人")
    
    # 测试发送命令
    test_command = {
        'command_type': 'move',
        'target_position': [0.5, 0.5, 0.5],
        'pressure': 5.0
    }
    
    # 先连接到机器人
    if robots:
        connector.connect_to_robot(robots[0])
        
        # 发送命令
        success = connector.send_command(test_command)
        print(f"发送命令: {'✅ PASS' if success else '❌ FAIL'}")
        
        # 断开连接
        connector.disconnect_from_robot()

def run_all_tests():
    """运行所有测试"""
    test_robot_platforms()
    test_robot_connector_directly()
    print("\n🎉 所有测试完成！")

if __name__ == "__main__":
    run_all_tests()