#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医健康画像测试脚本
"""

from tcm_health_portrait import (
    TCMHealthPortraitManager,
    Region,
    SubhealthIndex,
    DigitalDiagnosisResults,
    TongueDiagnosisResult,
    FaceDiagnosisResult
)
from constitution_massage import simulate_constitution_assessment
import json
import random


def test_health_portrait():
    """测试中医健康画像功能"""
    print("🏥 中医健康画像功能测试开始")
    print("=" * 50)
    
    # 创建健康画像管理器
    portrait_manager = TCMHealthPortraitManager()
    print("✅ 创建健康画像管理器成功")
    
    # 创建测试用户基本信息
    user_basic_info = {
        "age": 35,
        "gender": "男",
        "region": Region.NORTH.value,
        "occupation": "办公室职员",
        "height": 175,
        "weight": 70
    }
    print("✅ 创建测试用户基本信息成功")
    
    # 创建健康画像
    portrait = portrait_manager.create_portrait("test_user_001", user_basic_info)
    print("✅ 创建健康画像成功")
    
    # 模拟三次诊断记录
    for i in range(3):
        print(f"\n🔍 开始第{i+1}次诊断...")
        
        # 模拟体质评估
        constitution_result = simulate_constitution_assessment()
        print(f"   ✅ 模拟体质评估: {constitution_result['constitution_type'].value}")
        
        # 创建数字化诊断结果
        diagnosis_results = DigitalDiagnosisResults()
        
        # 模拟舌诊结果
        tongue_diagnosis = TongueDiagnosisResult(
            tongue_substance={
                "type": "淡红舌", 
                "score": 0.9, 
                "description": "舌质淡红，荣润有神"
            },
            tongue_coating={
                "type": "薄白苔", 
                "score": 0.85, 
                "description": "舌苔薄白，正常表现"
            },
            tongue_shape={
                "type": "正常舌形", 
                "score": 0.92, 
                "description": "舌形端正，大小适中"
            },
            confidence=0.95
        )
        diagnosis_results.tongue_diagnosis = tongue_diagnosis
        print("   ✅ 模拟舌诊结果成功")
        
        # 模拟面诊结果
        face_diagnosis = FaceDiagnosisResult(
            complexion={
                "color": "红润", 
                "brightness": 0.85, 
                "moisture": 0.75, 
                "description": "面色红润"
            },
            eyes={
                "brightness": 0.8, 
                "redness": 0.1, 
                "swelling": 0.05, 
                "description": "眼神明亮"
            },
            lips={
                "color": "红润", 
                "moisture": 0.7, 
                "description": "唇色红润"
            },
            facial_lines={
                "forehead_lines": 0.3, 
                "eye_lines": 0.2, 
                "nose_lines": 0.1, 
                "mouth_lines": 0.15, 
                "description": "面部纹路较少"
            },
            confidence=0.9
        )
        diagnosis_results.face_diagnosis = face_diagnosis
        print("   ✅ 模拟面诊结果成功")
        
        # 添加诊断结果
        portrait.add_diagnosis_result(diagnosis_results, constitution_result)
        print("   ✅ 添加诊断结果成功")
        
        # 更新亚健康指标
        portrait.update_subhealth_index(SubhealthIndex.FATIGUE, random.uniform(0.3, 0.7))
        portrait.update_subhealth_index(SubhealthIndex.SLEEP_QUALITY, random.uniform(0.4, 0.8))
        portrait.update_subhealth_index(SubhealthIndex.STRESS_LEVEL, random.uniform(0.3, 0.6))
        print("   ✅ 更新亚健康指标成功")
    
    print("\n📊 开始分析体质演变...")
    # 分析体质演变
    constitution_analysis = portrait.analyze_constitution_evolution()
    print("✅ 体质演变分析完成")
    print("\n体质演变分析结果:")
    print(json.dumps(constitution_analysis, ensure_ascii=False, indent=2))
    
    print("\n🔮 开始预测未来体质...")
    # 预测未来体质
    future_prediction = portrait.predict_future_constitution()
    print("✅ 未来体质预测完成")
    print("\n未来体质预测结果:")
    print(json.dumps(future_prediction, ensure_ascii=False, indent=2))
    
    print("\n🎨 开始生成个性化健康画像...")
    # 生成个性化健康画像
    health_portrait = portrait.generate_personalized_portrait()
    print("✅ 个性化健康画像生成完成")
    print("\n个性化健康画像摘要:")
    print(f"   用户ID: {health_portrait['user_id']}")
    print(f"   年龄: {health_portrait['basic_info']['age']}")
    print(f"   性别: {health_portrait['basic_info']['gender']}")
    print(f"   当前体质: {health_portrait['current_constitution']['constitution_type']}")
    print(f"   体质稳定性评分: {health_portrait['constitution_analysis']['stability_score']:.2f}")
    print(f"   亚健康综合评分: {health_portrait['subhealth_status']['overall_score']:.2f}")
    
    print("\n💡 开始生成健康建议...")
    # 生成健康建议
    recommendations = portrait.generate_health_recommendations()
    print("✅ 健康建议生成完成")
    print("\n健康建议摘要:")
    print(f"   季节: {recommendations['season']}")
    print(f"   节气: {recommendations['solar_term']}")
    print(f"   体质: {recommendations['constitution_type']}")
    print(f"   饮食建议数量: {len(recommendations['diet_recommendations'])}")
    print(f"   运动建议数量: {len(recommendations['exercise_recommendations'])}")
    print(f"   生活方式建议数量: {len(recommendations['lifestyle_recommendations'])}")
    print(f"   按摩建议数量: {len(recommendations['massage_recommendations'])}")
    
    print("\n💾 开始保存健康画像...")
    # 保存健康画像
    portrait_manager.save_portrait("test_user_001")
    print("✅ 健康画像保存成功")
    
    print("\n✅ 中医健康画像功能测试完成！")
    print("=" * 50)


if __name__ == "__main__":
    test_health_portrait()