#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
节气养生智能规划系统演示脚本

功能演示：
1. 构建二十四节气与人体生物节律关联模型
2. 开发季节性健康管理预测系统
3. 智能生成"未病先防"个性化方案
4. 中医治未病预警系统
5. 通过长期健康数据挖掘早期亚健康信号
6. 建立中医证候转化概率模型
7. 提供预防性干预方案，降低疾病发生风险
"""

import json
from datetime import datetime
from solar_term_health_planner import SolarTermHealthPlanner, SolarTerm, SyndromeType
from constitution_massage import ConstitutionType

def format_json(data):
    """格式化JSON输出"""
    return json.dumps(data, ensure_ascii=False, indent=2)

def demo_solar_term_health_planner():
    """演示节气养生智能规划系统"""
    print("=" * 80)
    print("🎋 节气养生智能规划系统演示")
    print("=" * 80)
    
    # 创建节气养生智能规划系统实例
    planner = SolarTermHealthPlanner()
    
    # 1. 获取当前节气信息
    print("\n🔍 1. 获取当前节气与人体生物节律关联信息")
    print("-" * 50)
    current_solar_term = planner.get_current_solar_term()
    solar_term_info = planner.get_solar_term_info(current_solar_term)
    print(f"当前节气: {current_solar_term.value}")
    print(f"对应季节: {solar_term_info['season']}")
    print(f"养生重点: {solar_term_info['health_focus']}")
    print(f"饮食原则: {solar_term_info['diet_principle']}")
    print(f"推荐食物: {solar_term_info['recommended_food']}")
    print(f"生活方式: {solar_term_info['lifestyle']}")
    print(f"推荐穴位: {solar_term_info['massage_points']}")
    
    # 2. 生成个性化未病先防方案
    print("\n📋 2. 智能生成'未病先防'个性化方案")
    print("-" * 50)
    # 创建测试用户资料
    test_users = [
        {
            "user_id": "user001",
            "constitution_type": "气虚质",
            "age": 35,
            "gender": "男",
            "symptoms": ["疲劳", "气短", "自汗"]
        },
        {
            "user_id": "user002",
            "constitution_type": "阴虚质",
            "age": 45,
            "gender": "女",
            "symptoms": ["口干", "失眠", "五心烦热"]
        },
        {
            "user_id": "user003",
            "constitution_type": "阳虚质",
            "age": 55,
            "gender": "男",
            "symptoms": ["怕冷", "手脚冰凉", "大便稀溏"]
        }
    ]
    
    for user in test_users:
        plan = planner.generate_personalized_preventive_plan(user)
        print(f"\n用户: {user['user_id']} ({user['constitution_type']})")
        print(f"  节气: {plan['current_solar_term']}")
        print(f"  养生重点: {plan['health_focus']}")
        print(f"  饮食建议: {plan['diet_recommendations']['principle']}")
        print(f"  推荐食物: {plan['diet_recommendations']['recommended_food']}")
        print(f"  个性化饮食建议: {plan['diet_recommendations']['personalized_suggestion']}")
        print(f"  运动建议: {plan['lifestyle_recommendations']['exercise']}")
        print(f"  睡眠建议: {plan['lifestyle_recommendations']['sleep']}")
        print(f"  情绪管理: {plan['lifestyle_recommendations']['emotion_management']}")
        print(f"  按摩穴位: {plan['massage_recommendations']['points']}")
        print(f"  养生茶推荐: {plan['herbal_tea_recommendation']}")
        print(f"  预防性干预措施: {plan['preventive_measures']}")
    
    # 3. 中医证候转化概率模型
    print("\n🔮 3. 中医证候转化概率预测")
    print("-" * 50)
    # 测试不同证候的转化预测
    test_syndromes = [
        SyndromeType.QI_DEFICIENCY,
        SyndromeType.YIN_DEFICIENCY,
        SyndromeType.PHLEGM_DAMP
    ]
    
    for syndrome in test_syndromes:
        print(f"\n当前证候: {syndrome.value}")
        print("  3个月后证候转化预测:")
        transition = planner.predict_syndrome_transition(syndrome, months=3)
        for next_syndrome, probability in transition.items():
            print(f"    {next_syndrome.value}: {probability:.2f}")
    
    # 4. 季节性健康管理预测系统
    print("\n🌤️  4. 季节性健康管理预测")
    print("-" * 50)
    seasons = ["春季", "夏季", "秋季", "冬季"]
    user_profile = {
        "user_id": "user001",
        "constitution_type": "气虚质",
        "age": 35,
        "gender": "男"
    }
    
    for season in seasons:
        prediction = planner.generate_seasonal_health_prediction(user_profile, season)
        print(f"\n季节: {season}")
        print(f"  潜在健康风险: {prediction['potential_health_risks']}")
        print(f"  预防策略: {prediction['preventive_strategies']}")
        print(f"  季节性健康小贴士: {prediction['seasonal_health_tips']}")
        print(f"  月度健康重点: {prediction['monthly_health_focus']}")
    
    # 5. 长期健康数据挖掘与亚健康预警
    print("\n📊 5. 长期健康数据挖掘与亚健康预警")
    print("-" * 50)
    
    # 模拟长期健康数据
    long_term_health_data = {
        "user001": [
            {
                "timestamp": "2024-01-01T08:00:00",
                "fatigue": 0.6,
                "sleep_quality": 0.7,
                "stress_level": 0.5,
                "digestion": 0.6,
                "immune_function": 0.7
            },
            {
                "timestamp": "2024-02-01T08:00:00",
                "fatigue": 0.5,
                "sleep_quality": 0.6,
                "stress_level": 0.6,
                "digestion": 0.5,
                "immune_function": 0.6
            },
            {
                "timestamp": "2024-03-01T08:00:00",
                "fatigue": 0.4,
                "sleep_quality": 0.5,
                "stress_level": 0.7,
                "digestion": 0.4,
                "immune_function": 0.5
            }
        ],
        "user002": [
            {
                "timestamp": "2024-01-01T08:00:00",
                "fatigue": 0.7,
                "sleep_quality": 0.5,
                "stress_level": 0.6,
                "digestion": 0.7,
                "immune_function": 0.6
            },
            {
                "timestamp": "2024-02-01T08:00:00",
                "fatigue": 0.8,
                "sleep_quality": 0.4,
                "stress_level": 0.7,
                "digestion": 0.6,
                "immune_function": 0.5
            },
            {
                "timestamp": "2024-03-01T08:00:00",
                "fatigue": 0.9,
                "sleep_quality": 0.3,
                "stress_level": 0.8,
                "digestion": 0.5,
                "immune_function": 0.4
            }
        ]
    }
    
    for user_id, health_data in long_term_health_data.items():
        analysis = planner.analyze_long_term_health_data(user_id, health_data)
        print(f"\n用户: {user_id}")
        print(f"  分析结果: {analysis['analysis_result']}")
        print(f"  当前健康状态: {analysis['current_health_status']}")
        print(f"  预警级别: {analysis['warning_level']}")
        print(f"  潜在问题: {analysis['potential_issues']}")
        print(f"  预防性干预方案: {analysis['preventive_measures']}")
        print(f"  随访建议: {analysis['follow_up_suggestions']}")
    
    # 6. 中医治未病预警系统
    print("\n⚠️  6. 中医治未病预警系统")
    print("-" * 50)
    # 模拟高风险用户数据
    high_risk_user_data = [
        {
            "timestamp": "2024-01-01T08:00:00",
            "fatigue": 0.8,
            "sleep_quality": 0.3,
            "stress_level": 0.9,
            "digestion": 0.3,
            "immune_function": 0.3
        },
        {
            "timestamp": "2024-02-01T08:00:00",
            "fatigue": 0.9,
            "sleep_quality": 0.2,
            "stress_level": 0.95,
            "digestion": 0.2,
            "immune_function": 0.2
        },
        {
            "timestamp": "2024-03-01T08:00:00",
            "fatigue": 0.95,
            "sleep_quality": 0.1,
            "stress_level": 0.98,
            "digestion": 0.1,
            "immune_function": 0.1
        }
    ]
    
    high_risk_analysis = planner.analyze_long_term_health_data("high_risk_user", high_risk_user_data)
    print(f"高风险用户分析:")
    print(f"  健康状态: {high_risk_analysis['current_health_status']}")
    print(f"  预警级别: {high_risk_analysis['warning_level']}")
    print(f"  潜在问题: {high_risk_analysis['potential_issues']}")
    print(f"  紧急干预方案: {high_risk_analysis['preventive_measures']}")
    
    print("\n" + "=" * 80)
    print("🎉 节气养生智能规划系统演示完成")
    print("=" * 80)
    print("💡 系统功能总结:")
    print("1. ✅ 构建二十四节气与人体生物节律关联模型")
    print("2. ✅ 开发季节性健康管理预测系统")
    print("3. ✅ 智能生成'未病先防'个性化方案")
    print("4. ✅ 中医治未病预警系统")
    print("5. ✅ 通过长期健康数据挖掘早期亚健康信号")
    print("6. ✅ 建立中医证候转化概率模型")
    print("7. ✅ 提供预防性干预方案，降低疾病发生风险")
    print("=" * 80)

if __name__ == "__main__":
    demo_solar_term_health_planner()
