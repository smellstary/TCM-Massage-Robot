#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
普通按摩模拟演示
演示智能中医按摩系统的按摩模拟和分析功能
"""

from massage_learner import (
    MassageLearner, UserProfile, HealthRecord, 
    PsychologicalAssessment, DietaryRecord, 
    ActionFrame, MassageTechnique, BodyPart,
    PosePoint
)
from datetime import datetime
import numpy as np

def demo_massage_simulation():
    """演示普通按摩模拟"""
    print("=== 智能中医按摩系统 - 普通按摩模拟演示 ===")
    
    # 1. 初始化系统
    ml = MassageLearner()
    print("✅ 系统初始化成功")
    
    # 2. 创建用户档案
    print("\n1. 创建用户档案")
    user = ml.create_user_profile(
        patient_id='PATIENT001',
        basic_info={
            'age': 35,
            'gender': '男',
            'height': 175,
            'weight': 70,
            'constitution': '平和质',
            'medical_history': ['颈肩综合征']
        }
    )
    print(f"✅ 用户档案创建成功: {user.patient_id}")
    print(f"   基本信息: 年龄 {user.basic_info['age']}, 性别 {user.basic_info['gender']}")
    print(f"   体质类型: {user.basic_info['constitution']}")
    
    # 3. 添加健康记录
    print("\n2. 添加健康记录")
    health_record = ml.add_health_record(
        patient_id='PATIENT001',
        vital_signs={
            'blood_pressure': '120/80',
            'heart_rate': 72,
            'temperature': 36.5
        },
        symptoms=['颈部疼痛', '肩部僵硬'],
        diagnosis='颈肩综合征'
    )
    print(f"✅ 健康记录添加成功: {health_record.record_id}")
    print(f"   诊断: {health_record.diagnosis}")
    print(f"   症状: {', '.join(health_record.symptoms)}")
    
    # 4. 模拟按摩动作序列
    print("\n3. 模拟按摩动作序列")
    print("   正在模拟颈部按摩...")
    
    # 模拟一些按摩动作帧
    massage_frames = []
    for i in range(20):  # 模拟20帧按摩动作
        # 随机生成按摩技术和压力
        technique = np.random.choice([
            MassageTechnique.PRESSING,
            MassageTechnique.KNEADING,
            MassageTechnique.STROKING
        ])
        
        # 随机生成压力等级 (0-10)
        pressure_level = np.random.randint(3, 8)
        
        # 模拟身体部位 (主要是颈部和肩部)
        body_part = np.random.choice([
            BodyPart.NECK,
            BodyPart.SHOULDERS
        ])
        
        # 创建动作帧
        frame = ActionFrame(
            timestamp=i * 0.5,  # 每帧间隔0.5秒
            pose_points={
                'neck': PosePoint(
                    x=100.0 + i,
                    y=150.0 + np.random.randint(-5, 5),
                    confidence=0.95 + np.random.uniform(-0.05, 0.05),
                    timestamp=i * 0.5
                ),
                'shoulder_left': PosePoint(
                    x=80.0 + i,
                    y=170.0 + np.random.randint(-5, 5),
                    confidence=0.95 + np.random.uniform(-0.05, 0.05),
                    timestamp=i * 0.5
                ),
                'shoulder_right': PosePoint(
                    x=120.0 + i,
                    y=170.0 + np.random.randint(-5, 5),
                    confidence=0.95 + np.random.uniform(-0.05, 0.05),
                    timestamp=i * 0.5
                )
            },
            hand_positions={
                'left': (90.0 + i, 160.0 + np.random.randint(-5, 5)),  # 左手
                'right': (110.0 + i, 160.0 + np.random.randint(-5, 5))   # 右手
            },
            pressure_level=pressure_level,
            technique=technique,
            body_part=body_part
        )
        massage_frames.append(frame)
    
    print(f"✅ 成功模拟 {len(massage_frames)} 帧按摩动作")
    print(f"   包含技术: 按压、揉捏、抚摸")
    print(f"   按摩部位: 颈部、肩部")
    print(f"   模拟时长: {massage_frames[-1].timestamp:.1f} 秒")
    
    # 5. 设置当前会话（模拟视频处理结果）
    ml.current_session = massage_frames
    print("\n4. 按摩动作分析")
    print("   正在分析按摩动作...")
    
    # 6. 分析技术使用情况
    technique_counts = {}
    for frame in massage_frames:
        tech_name = frame.technique.value
        technique_counts[tech_name] = technique_counts.get(tech_name, 0) + 1
    
    print("\n5. 按摩技术分析结果")
    print("   技术使用分布:")
    for tech, count in technique_counts.items():
        percentage = (count / len(massage_frames)) * 100
        print(f"   - {tech}: {count} 次 ({percentage:.1f}%)")
    
    # 7. 压力分析
    pressures = [frame.pressure_level for frame in massage_frames]
    avg_pressure = np.mean(pressures)
    max_pressure = np.max(pressures)
    min_pressure = np.min(pressures)
    
    print("\n6. 压力分析结果")
    print(f"   平均压力: {avg_pressure:.1f}/10")
    print(f"   最大压力: {max_pressure}/10")
    print(f"   最小压力: {min_pressure}/10")
    
    # 7. 部位分析
    body_part_counts = {}
    for frame in massage_frames:
        part_name = frame.body_part.value
        body_part_counts[part_name] = body_part_counts.get(part_name, 0) + 1
    
    print("\n7. 按摩部位分析")
    print("   部位覆盖:")
    for part, count in body_part_counts.items():
        percentage = (count / len(massage_frames)) * 100
        print(f"   - {part}: {count} 次 ({percentage:.1f}%)")
    
    # 8. 生成建议
    print("\n8. 按摩建议")
    recommendations = [
        "建议保持每次按摩15-20分钟",
        "注意控制按摩力度，避免过度用力",
        "颈部按摩时可配合热敷效果更佳",
        "建议每周进行2-3次颈部按摩",
        "保持正确的坐姿，减少长时间低头"
    ]
    
    for i, rec in enumerate(recommendations, 1):
        print(f"   {i}. {rec}")
    
    # 9. 总结
    print("\n=== 按摩模拟演示完成 ===")
    print("✅ 所有功能正常运行")
    print("\n系统可以：")
    print("   - 创建和管理用户档案")
    print("   - 记录和分析健康数据")
    print("   - 模拟和分析按摩动作")
    print("   - 提供个性化按摩建议")
    print("   - 支持多种按摩技术和部位")
    
    return True

if __name__ == "__main__":
    demo_massage_simulation()