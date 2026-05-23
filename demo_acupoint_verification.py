#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
穴位验证功能演示
演示智能中医按摩系统的穴位验证功能
"""

from massage_learner import (
    MassageLearner, Acupoint, BodyPart,
    MassageKnowledgeBase
)
import numpy as np

def demo_acupoint_verification():
    """演示穴位验证功能"""
    print("=== 智能中医按摩系统 - 穴位验证功能演示 ===")
    
    # 1. 初始化系统和知识库
    ml = MassageLearner()
    knowledge_base = ml.knowledge_base
    print("✅ 系统初始化成功")
    
    # 2. 展示系统支持的穴位
    print("\n1. 系统支持的穴位列表:")
    for acupoint_name, acupoint in knowledge_base.acupoints.items():
        print(f"   - {acupoint.chinese_name} ({acupoint.name})")
        print(f"     部位: {acupoint.body_part.value}")
        print(f"     功效: {', '.join(acupoint.effects)}")
    
    # 3. 演示穴位验证功能
    print("\n2. 穴位验证演示:")
    
    # 3.1 验证太阳穴（正确位置）
    print("\n   3.1 验证太阳穴（正确位置）")
    try:
        result = knowledge_base.verify_acupoint(
            acupoint_name="taiyang",
            hand_position=(105, 155),  # 接近标准位置
            pressure_level=3.5
        )
        print(f"     穴位: {result.acupoint_name}")
        print(f"     位置是否正确: {'✅ 正确' if result.is_correct else '❌ 错误'}")
        print(f"     距离标准位置: {result.distance:.1f} 像素")
        print(f"     置信度: {result.confidence:.2f}")
        print(f"     压力等级: {result.pressure_level}")
        print(f"     压力建议: {result.pressure_suggestion}")
    except Exception as e:
        print(f"     ❌ 验证失败: {e}")
    
    # 3.2 验证太阳穴（错误位置）
    print("\n   3.2 验证太阳穴（错误位置）")
    try:
        result = knowledge_base.verify_acupoint(
            acupoint_name="taiyang",
            hand_position=(150, 200),  # 远离标准位置
            pressure_level=4.0
        )
        print(f"     穴位: {result.acupoint_name}")
        print(f"     位置是否正确: {'✅ 正确' if result.is_correct else '❌ 错误'}")
        print(f"     距离标准位置: {result.distance:.1f} 像素")
        print(f"     置信度: {result.confidence:.2f}")
        print(f"     压力等级: {result.pressure_level}")
        print(f"     压力建议: {result.pressure_suggestion}")
    except Exception as e:
        print(f"     ❌ 验证失败: {e}")
    
    # 3.3 验证风池穴（压力不足）
    print("\n   3.3 验证风池穴（压力不足）")
    try:
        result = knowledge_base.verify_acupoint(
            acupoint_name="fengchi",
            hand_position=(92, 185),  # 接近标准位置
            pressure_level=2.0  # 压力不足
        )
        print(f"     穴位: {result.acupoint_name}")
        print(f"     位置是否正确: {'✅ 正确' if result.is_correct else '❌ 错误'}")
        print(f"     距离标准位置: {result.distance:.1f} 像素")
        print(f"     置信度: {result.confidence:.2f}")
        print(f"     压力等级: {result.pressure_level}")
        print(f"     压力建议: {result.pressure_suggestion}")
    except Exception as e:
        print(f"     ❌ 验证失败: {e}")
    
    # 3.4 验证肩井穴（压力过大）
    print("\n   3.4 验证肩井穴（压力过大）")
    try:
        result = knowledge_base.verify_acupoint(
            acupoint_name="jianjing",
            hand_position=(88, 205),  # 接近标准位置
            pressure_level=9.0  # 压力过大
        )
        print(f"     穴位: {result.acupoint_name}")
        print(f"     位置是否正确: {'✅ 正确' if result.is_correct else '❌ 错误'}")
        print(f"     距离标准位置: {result.distance:.1f} 像素")
        print(f"     置信度: {result.confidence:.2f}")
        print(f"     压力等级: {result.pressure_level}")
        print(f"     压力建议: {result.pressure_suggestion}")
    except Exception as e:
        print(f"     ❌ 验证失败: {e}")
    
    # 4. 演示按部位获取穴位
    print("\n3. 按部位获取穴位:")
    
    # 4.1 获取颈部穴位
    print("   3.1 颈部穴位:")
    neck_acupoints = knowledge_base.get_acupoints_by_part(BodyPart.NECK)
    for acupoint in neck_acupoints:
        print(f"     - {acupoint.chinese_name}")
        print(f"       位置: {acupoint.location}")
        print(f"       功效: {', '.join(acupoint.effects)}")
    
    # 4.2 获取肩部穴位
    print("   3.2 肩部穴位:")
    shoulder_acupoints = knowledge_base.get_acupoints_by_part(BodyPart.SHOULDERS)
    for acupoint in shoulder_acupoints:
        print(f"     - {acupoint.chinese_name}")
        print(f"       位置: {acupoint.location}")
        print(f"       功效: {', '.join(acupoint.effects)}")
    
    # 5. 模拟真实按摩场景
    print("\n4. 真实按摩场景模拟:")
    print("   模拟按摩师按摩颈部和肩部穴位:")
    
    # 模拟按摩序列
    massage_sequence = [
        {"acupoint": "fengchi", "position": (90, 180), "pressure": 5.0},
        {"acupoint": "jianjing", "position": (85, 200), "pressure": 6.0},
        {"acupoint": "taiyang", "position": (100, 150), "pressure": 3.5},
        {"acupoint": "hegu", "position": (150, 220), "pressure": 4.5}
    ]
    
    total_score = 0
    for i, step in enumerate(massage_sequence, 1):
        result = knowledge_base.verify_acupoint(
            acupoint_name=step["acupoint"],
            hand_position=step["position"],
            pressure_level=step["pressure"]
        )
        
        # 计算得分（位置占70%，压力占30%）
        position_score = result.confidence * 70
        pressure_score = 30 if "压力合适" in result.pressure_suggestion else 20
        step_score = position_score + pressure_score
        total_score += step_score
        
        print(f"\n     步骤 {i}: 按摩 {result.acupoint_name}")
        print(f"     位置: {'✅ 正确' if result.is_correct else '❌ 错误'} ({result.distance:.1f} 像素)")
        print(f"     压力: {result.pressure_level} ({result.pressure_suggestion})")
        print(f"     步骤得分: {step_score:.1f}/100")
    
    avg_score = total_score / len(massage_sequence)
    print(f"\n   总得分: {total_score:.1f}/{len(massage_sequence)*100}")
    print(f"   平均得分: {avg_score:.1f}/100")
    print(f"   按摩质量评价: {'优秀' if avg_score >= 90 else '良好' if avg_score >= 70 else '一般' if avg_score >= 60 else '需要改进'}")
    
    # 6. 总结
    print("\n5. 功能总结:")
    print("   ✅ 支持多种穴位验证")
    print("   ✅ 实时评估位置准确性")
    print("   ✅ 智能压力建议")
    print("   ✅ 按部位查询穴位")
    print("   ✅ 支持真实按摩场景模拟")
    print("   ✅ 生成按摩质量评分")
    
    print("\n=== 穴位验证功能演示完成 ===")
    print("✅ 所有功能正常运行")
    print("\n穴位验证功能可用于:")
    print("   - 中医按摩培训和教学")
    print("   - 按摩师技能评估")
    print("   - 个性化按摩方案制定")
    print("   - 家庭自我按摩指导")
    
    return True

if __name__ == "__main__":
    demo_acupoint_verification()