#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
残障支持测试脚本
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from 机械按摩控制器 import RoboticMassageController, UserProfile, ConstitutionType, MassageMode, RobotArmType, DetectionMethod

def test_disability_support():
    """测试残障支持功能"""
    print("🏥 开始测试残障支持功能")
    print("=" * 50)
    
    # 测试1: 盲人用户支持
    print("\n1. 测试盲人用户支持")
    print("-" * 40)
    try:
        # 创建盲人用户配置
        blind_user = UserProfile(
            age=45,
            gender="male",
            personality="introvert",
            constitution_type=ConstitutionType.BALANCED,
            disability_type="瞎子"
        )
        
        # 创建控制器
        controller = RoboticMassageController(
            mode=MassageMode.SIMULATION,
            arm_type=RobotArmType.CUSTOM_ROBOT,
            vision_enabled=True,
            detection_method=DetectionMethod.SIMULATION,
            use_unity=False,
            user_profile=blind_user
        )
        
        # 初始化系统
        success = controller.initialize_system()
        print(f"✅ 盲人用户初始化{'成功' if success else '失败'}")
        print(f"   语音引导启用: {controller.disability_support['blind']['voice_guidance']}")
        print(f"   振动反馈启用: {controller.disability_support['blind']['vibration_feedback']}")
        print(f"   紧急按钮引导: {controller.disability_support['blind']['emergency_button_guided']}")
        
        # 关闭系统
        controller.shutdown_system()
        
    except Exception as e:
        print(f"❌ 盲人用户测试失败: {e}")
    
    # 测试2: 聋人用户支持
    print("\n2. 测试聋人用户支持")
    print("-" * 40)
    try:
        # 创建聋人用户配置
        deaf_user = UserProfile(
            age=55,
            gender="female",
            personality="extrovert",
            constitution_type=ConstitutionType.YIN_DEFICIENCY,
            disability_type="聋子"
        )
        
        # 创建控制器
        controller = RoboticMassageController(
            mode=MassageMode.SIMULATION,
            arm_type=RobotArmType.CUSTOM_ROBOT,
            vision_enabled=True,
            detection_method=DetectionMethod.SIMULATION,
            use_unity=False,
            user_profile=deaf_user
        )
        
        # 初始化系统
        success = controller.initialize_system()
        print(f"✅ 聋人用户初始化{'成功' if success else '失败'}")
        print(f"   大UI启用: {controller.disability_support['deaf']['large_ui']}")
        print(f"   闪烁提示启用: {controller.disability_support['deaf']['flashing_alerts']}")
        print(f"   视觉反馈启用: {controller.disability_support['deaf']['visual_feedback']}")
        
        # 关闭系统
        controller.shutdown_system()
        
    except Exception as e:
        print(f"❌ 聋人用户测试失败: {e}")
    
    # 测试3: 哑巴用户支持
    print("\n3. 测试哑巴用户支持")
    print("-" * 40)
    try:
        # 创建哑巴用户配置
        mute_user = UserProfile(
            age=35,
            gender="male",
            personality="calm",
            constitution_type=ConstitutionType.QI_DEFICIENCY,
            disability_type="哑巴"
        )
        
        # 创建控制器
        controller = RoboticMassageController(
            mode=MassageMode.SIMULATION,
            arm_type=RobotArmType.CUSTOM_ROBOT,
            vision_enabled=True,
            detection_method=DetectionMethod.SIMULATION,
            use_unity=False,
            user_profile=mute_user
        )
        
        # 初始化系统
        success = controller.initialize_system()
        print(f"✅ 哑巴用户初始化{'成功' if success else '失败'}")
        print(f"   预设按钮启用: {controller.disability_support['mute']['preset_buttons']}")
        print(f"   手势支持启用: {controller.disability_support['mute']['gesture_support']}")
        print(f"   紧急按钮优先级: {controller.disability_support['mute']['emergency_button_priority']}")
        
        # 关闭系统
        controller.shutdown_system()
        
    except Exception as e:
        print(f"❌ 哑巴用户测试失败: {e}")
    
    # 测试4: 正常用户
    print("\n4. 测试正常用户")
    print("-" * 40)
    try:
        # 创建正常用户配置
        normal_user = UserProfile(
            age=30,
            gender="female",
            personality="friendly",
            constitution_type=ConstitutionType.BALANCED,
            disability_type="无"
        )
        
        # 创建控制器
        controller = RoboticMassageController(
            mode=MassageMode.SIMULATION,
            arm_type=RobotArmType.CUSTOM_ROBOT,
            vision_enabled=True,
            detection_method=DetectionMethod.SIMULATION,
            use_unity=False,
            user_profile=normal_user
        )
        
        # 初始化系统
        success = controller.initialize_system()
        print(f"✅ 正常用户初始化{'成功' if success else '失败'}")
        
        # 关闭系统
        controller.shutdown_system()
        
    except Exception as e:
        print(f"❌ 正常用户测试失败: {e}")
    
    print("\n" + "=" * 50)
    print("🏥 残障支持功能测试完成")

if __name__ == "__main__":
    test_disability_support()
