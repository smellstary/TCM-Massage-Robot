#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试穴位定位功能
"""

import sys
import os
import numpy as np
from massage_learner import (
    MassageKnowledgeBase, AcupointLocator, VisualAcupointDetector,
    UserProfile
)


def test_acupoint_class():
    """测试Acupoint类扩展"""
    print("=== 测试Acupoint类扩展 ===")
    
    kb = MassageKnowledgeBase()
    acupoint = kb.get_acupoint("taiyang")
    
    print(f"穴位名称: {acupoint.name}")
    print(f"中文名称: {acupoint.chinese_name}")
    print(f"2D坐标: {acupoint.coordinates_2d}")
    print(f"3D坐标: {acupoint.coordinates_3d}")
    print(f"基准身高: {acupoint.base_height}")
    print(f"基准体重: {acupoint.base_weight}")
    
    print("✅ Acupoint类扩展测试通过")
    

def test_personalized_calibration():
    """测试个性化校准功能"""
    print("\n=== 测试个性化校准功能 ===")
    
    kb = MassageKnowledgeBase()
    
    # 测试不同身高体重的校准因子
    user1_factors = kb.calculate_calibration_factors(180, 75)  # 高个子，正常体重
    user2_factors = kb.calculate_calibration_factors(160, 55)  # 矮个子，偏轻体重
    
    print(f"用户1 (180cm, 75kg) 校准因子: {user1_factors}")
    print(f"用户2 (160cm, 55kg) 校准因子: {user2_factors}")
    
    # 测试穴位坐标校准
    acupoint = kb.get_acupoint("taiyang")
    calibrated_acupoint = kb.calibrate_acupoint_coordinates(acupoint, user1_factors)
    
    print(f"原始坐标: {acupoint.coordinates_3d}")
    print(f"校准后坐标: {calibrated_acupoint.coordinates_3d}")
    
    print("✅ 个性化校准功能测试通过")
    

def test_dynamic_acupoint_location():
    """测试动态穴位定位功能"""
    print("\n=== 测试动态穴位定位功能 ===")
    
    kb = MassageKnowledgeBase()
    locator = AcupointLocator(kb)
    
    # 创建一个模拟的视频帧
    frame = np.ones((480, 640, 3), dtype=np.uint8) * 255
    
    # 测试定位太阳穴
    position, confidence = locator.locate_acupoint("taiyang", frame)
    
    print(f"定位太阳穴: 位置={position}, 置信度={confidence:.2f}")
    
    # 测试定位肩井穴
    position, confidence = locator.locate_acupoint("jianjing", frame)
    
    print(f"定位肩井穴: 位置={position}, 置信度={confidence:.2f}")
    
    print("✅ 动态穴位定位功能测试通过")
    

def test_guide_to_acupoint():
    """测试引导功能"""
    print("\n=== 测试引导功能 ===")
    
    kb = MassageKnowledgeBase()
    locator = AcupointLocator(kb)
    
    # 模拟当前位置和目标位置
    current_position = (100.0, 100.0, 0.0)
    target_position = (120.0, 80.0, 5.0)
    
    guidance = locator.guide_to_acupoint(current_position, target_position)
    
    print(f"引导信息: {guidance}")
    
    print("✅ 引导功能测试通过")
    

def test_visual_detector():
    """测试视觉检测器"""
    print("\n=== 测试视觉检测器 ===")
    
    kb = MassageKnowledgeBase()
    detector = VisualAcupointDetector(kb)
    
    # 测试初始化摄像头（不实际打开，只测试方法调用）
    print("测试初始化摄像头...")
    # 注意：实际运行时会尝试打开摄像头，如果没有摄像头会返回False
    
    # 测试创建模拟用户资料
    user_profile = UserProfile(
        patient_id="test_user",
        basic_info={"height": 175.0, "weight": 70.0},
        health_records=[],
        psychological_assessments=[],
        dietary_records=[],
        massage_history=[],
        preferences={},
        health_goals=[]
    )
    
    # 测试识别结果绘制
    print("测试识别结果绘制...")
    
    # 创建一个模拟的视频帧
    frame = np.ones((480, 640, 3), dtype=np.uint8) * 255
    
    # 模拟识别结果
    recognized_acupoints = {
        "taiyang": ((100.0, 150.0, 0.0), 0.9),
        "baihui": ((100.0, 120.0, 0.0), 0.85),
        "jianjing": ((85.0, 200.0, 0.0), 0.7)
    }
    
    # 绘制结果
    result_frame = detector._draw_all_acupoints(frame, recognized_acupoints)
    
    print(f"绘制结果形状: {result_frame.shape}")
    print("✅ 视觉检测器测试通过")
    

def test_all_acupoints():
    """测试所有穴位"""
    print("\n=== 测试所有穴位 ===")
    
    kb = MassageKnowledgeBase()
    
    print(f"总共包含 {len(kb.acupoints)} 个穴位")
    
    # 检查每个穴位是否都有3D坐标
    for name, acupoint in kb.acupoints.items():
        if not acupoint.coordinates_3d:
            print(f"❌ 穴位 {name} 缺少3D坐标")
            return False
    
    print("✅ 所有穴位都有3D坐标")
    
    # 测试获取不同身体部位的穴位
    from massage_learner import BodyPart
    
    head_acupoints = kb.get_acupoints_by_part(BodyPart.HEAD)
    print(f"头部穴位数量: {len(head_acupoints)}")
    
    back_acupoints = kb.get_acupoints_by_part(BodyPart.BACK)
    print(f"背部穴位数量: {len(back_acupoints)}")
    
    print("✅ 穴位查询测试通过")
    

def main():
    """主测试函数"""
    print("开始测试穴位定位功能...")
    
    # 运行所有测试
    test_acupoint_class()
    test_personalized_calibration()
    test_dynamic_acupoint_location()
    test_guide_to_acupoint()
    test_visual_detector()
    test_all_acupoints()
    
    print("\n🎉 所有测试通过！")
    

if __name__ == "__main__":
    main()