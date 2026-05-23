#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
节气养生智能规划系统测试脚本

测试内容：
1. 测试所有节气的信息获取
2. 测试不同体质类型的个性化方案生成
3. 测试不同时长的证候转化预测
4. 测试季节性健康管理预测
5. 测试长期健康数据分析
6. 测试中医治未病预警系统
"""

import unittest
from typing import Dict, List, Any
from solar_term_health_planner import SolarTermHealthPlanner, SolarTerm, SyndromeType
from constitution_massage import ConstitutionType

class TestSolarTermHealthPlanner(unittest.TestCase):
    """测试节气养生智能规划系统"""
    
    def setUp(self):
        """初始化测试环境"""
        self.planner = SolarTermHealthPlanner()
    
    def test_get_all_solar_terms(self):
        """测试获取所有节气信息"""
        print("\n=== 测试获取所有节气信息 ===")
        for solar_term in SolarTerm:
            info = self.planner.get_solar_term_info(solar_term)
            self.assertIsInstance(info, dict)
            self.assertIn("season", info)
            self.assertIn("health_focus", info)
            self.assertIn("diet_principle", info)
            self.assertIn("recommended_food", info)
            self.assertIn("avoid_food", info)
            self.assertIn("lifestyle", info)
            self.assertIn("massage_points", info)
            self.assertIn("constitution_adjustment", info)
        print(f"✅ 成功测试了{len(SolarTerm)}个节气的信息获取")
    
    def test_generate_personalized_preventive_plan(self):
        """测试生成个性化未病先防方案"""
        print("\n=== 测试生成个性化未病先防方案 ===")
        # 测试不同体质类型
        test_constitutions = ["平和质", "气虚质", "阳虚质", "阴虚质", "痰湿质", "湿热质", "血瘀质", "气郁质"]
        
        for constitution in test_constitutions:
            user_profile = {
                "user_id": f"test_user_{constitution}",
                "constitution_type": constitution,
                "age": 30,
                "gender": "男",
                "symptoms": ["疲劳", "失眠"]
            }
            
            plan = self.planner.generate_personalized_preventive_plan(user_profile)
            self.assertIsInstance(plan, dict)
            self.assertEqual(plan["constitution_type"], constitution)
            self.assertIn("current_solar_term", plan)
            self.assertIn("season", plan)
            self.assertIn("diet_recommendations", plan)
            self.assertIn("lifestyle_recommendations", plan)
            self.assertIn("massage_recommendations", plan)
        
        print(f"✅ 成功测试了{len(test_constitutions)}种体质类型的个性化方案生成")
    
    def test_predict_syndrome_transition(self):
        """测试中医证候转化概率预测"""
        print("\n=== 测试中医证候转化概率预测 ===")
        # 测试不同证候和不同时长
        test_cases = [
            (SyndromeType.QI_DEFICIENCY, 1),
            (SyndromeType.YIN_DEFICIENCY, 3),
            (SyndromeType.PHLEGM_DAMP, 6),
            (SyndromeType.DAMP_HEAT, 12)
        ]
        
        for syndrome, months in test_cases:
            result = self.planner.predict_syndrome_transition(syndrome, months)
            self.assertIsInstance(result, dict)
            self.assertGreater(len(result), 0)
            # 检查概率总和是否接近1
            total_prob = sum(result.values())
            self.assertAlmostEqual(total_prob, 1.0, delta=0.1)
        
        print(f"✅ 成功测试了{len(test_cases)}种证候转化预测")
    
    def test_generate_seasonal_health_prediction(self):
        """测试季节性健康管理预测"""
        print("\n=== 测试季节性健康管理预测 ===")
        # 测试不同季节
        seasons = ["春季", "夏季", "秋季", "冬季"]
        
        for season in seasons:
            user_profile = {
                "user_id": f"test_user_{season}",
                "constitution_type": "平和质",
                "age": 30,
                "gender": "男"
            }
            
            prediction = self.planner.generate_seasonal_health_prediction(user_profile, season)
            self.assertIsInstance(prediction, dict)
            self.assertEqual(prediction["prediction_season"], season)
            self.assertIn("potential_health_risks", prediction)
            self.assertIn("preventive_strategies", prediction)
            self.assertIn("seasonal_health_tips", prediction)
            self.assertIn("monthly_health_focus", prediction)
        
        print(f"✅ 成功测试了{len(seasons)}个季节的健康管理预测")
    
    def test_analyze_long_term_health_data(self):
        """测试长期健康数据分析"""
        print("\n=== 测试长期健康数据分析 ===")
        # 测试不同健康状态的数据
        test_cases = [
            {
                "user_id": "healthy_user",
                "data": [
                    {"fatigue": 0.8, "sleep_quality": 0.9, "stress_level": 0.3, "digestion": 0.8, "immune_function": 0.9},
                    {"fatigue": 0.7, "sleep_quality": 0.8, "stress_level": 0.4, "digestion": 0.9, "immune_function": 0.8},
                    {"fatigue": 0.6, "sleep_quality": 0.9, "stress_level": 0.3, "digestion": 0.8, "immune_function": 0.9}
                ]
            },
            {
                "user_id": "subhealthy_user",
                "data": [
                    {"fatigue": 0.6, "sleep_quality": 0.6, "stress_level": 0.5, "digestion": 0.6, "immune_function": 0.6},
                    {"fatigue": 0.5, "sleep_quality": 0.5, "stress_level": 0.6, "digestion": 0.5, "immune_function": 0.5},
                    {"fatigue": 0.6, "sleep_quality": 0.6, "stress_level": 0.5, "digestion": 0.6, "immune_function": 0.6}
                ]
            },
            {
                "user_id": "high_risk_user",
                "data": [
                    {"fatigue": 0.3, "sleep_quality": 0.2, "stress_level": 0.9, "digestion": 0.3, "immune_function": 0.2},
                    {"fatigue": 0.2, "sleep_quality": 0.1, "stress_level": 0.95, "digestion": 0.2, "immune_function": 0.1},
                    {"fatigue": 0.1, "sleep_quality": 0.0, "stress_level": 0.98, "digestion": 0.1, "immune_function": 0.0}
                ]
            }
        ]
        
        for test_case in test_cases:
            result = self.planner.analyze_long_term_health_data(test_case["user_id"], test_case["data"])
            self.assertIsInstance(result, dict)
            self.assertEqual(result["user_id"], test_case["user_id"])
            self.assertIn("analysis_result", result)
            self.assertIn("current_health_status", result)
            self.assertIn("warning_level", result)
            self.assertIn("potential_issues", result)
            self.assertIn("preventive_measures", result)
        
        print(f"✅ 成功测试了{len(test_cases)}种健康状态的数据分析")
    
    def test_health_risk_assessment(self):
        """测试健康风险评估"""
        print("\n=== 测试健康风险评估 ===")
        # 测试不同风险级别的数据
        test_cases = [
            {
                "name": "低风险数据",
                "data": [
                    {"fatigue": 0.7, "sleep_quality": 0.8, "stress_level": 0.4, "digestion": 0.7, "immune_function": 0.8},
                    {"fatigue": 0.8, "sleep_quality": 0.9, "stress_level": 0.3, "digestion": 0.8, "immune_function": 0.9},
                    {"fatigue": 0.7, "sleep_quality": 0.8, "stress_level": 0.4, "digestion": 0.7, "immune_function": 0.8}
                ]
            },
            {
                "name": "中风险数据",
                "data": [
                    {"fatigue": 0.5, "sleep_quality": 0.6, "stress_level": 0.6, "digestion": 0.5, "immune_function": 0.6},
                    {"fatigue": 0.4, "sleep_quality": 0.5, "stress_level": 0.7, "digestion": 0.4, "immune_function": 0.5},
                    {"fatigue": 0.3, "sleep_quality": 0.4, "stress_level": 0.8, "digestion": 0.3, "immune_function": 0.4}
                ]
            },
            {
                "name": "高风险数据",
                "data": [
                    {"fatigue": 0.3, "sleep_quality": 0.2, "stress_level": 0.9, "digestion": 0.3, "immune_function": 0.2},
                    {"fatigue": 0.2, "sleep_quality": 0.1, "stress_level": 0.95, "digestion": 0.2, "immune_function": 0.1},
                    {"fatigue": 0.1, "sleep_quality": 0.0, "stress_level": 0.98, "digestion": 0.1, "immune_function": 0.0}
                ]
            }
        ]
        
        for test_case in test_cases:
            result = self.planner.analyze_long_term_health_data(test_case["name"], test_case["data"])
            print(f"  {test_case['name']}：预警级别 - {result['warning_level']}, 健康状态 - {result['current_health_status']}")
        
        print("✅ 成功测试了健康风险评估功能")
    
    def test_empty_health_data(self):
        """测试空健康数据的处理"""
        print("\n=== 测试空健康数据的处理 ===")
        result = self.planner.analyze_long_term_health_data("test_user", [])
        self.assertEqual(result["analysis_result"], "数据不足，无法分析")
        self.assertEqual(result["warning_level"], "低")
        print("✅ 成功测试了空健康数据的处理")
    
    def test_insufficient_health_data(self):
        """测试数据不足的处理"""
        print("\n=== 测试数据不足的处理 ===")
        insufficient_data = [
            {"fatigue": 0.7, "sleep_quality": 0.8, "stress_level": 0.4, "digestion": 0.7, "immune_function": 0.8}
        ]
        result = self.planner.analyze_long_term_health_data("test_user", insufficient_data)
        self.assertEqual(result["analysis_result"], "数据不足，无法分析")
        self.assertEqual(result["warning_level"], "低")
        print("✅ 成功测试了数据不足的处理")
    
    def test_current_solar_term(self):
        """测试获取当前节气"""
        print("\n=== 测试获取当前节气 ===")
        current_solar_term = self.planner.get_current_solar_term()
        self.assertIsInstance(current_solar_term, SolarTerm)
        print(f"  当前节气：{current_solar_term.value}")
        print("✅ 成功测试了获取当前节气功能")

def run_tests():
    """运行所有测试"""
    print("🎋 节气养生智能规划系统测试")
    print("=" * 60)
    
    # 创建测试套件
    suite = unittest.TestLoader().loadTestsFromTestCase(TestSolarTermHealthPlanner)
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n=" * 60)
    print(f"测试结果：共{result.testsRun}个测试，失败{len(result.failures)}个，错误{len(result.errors)}个")
    
    if result.wasSuccessful():
        print("✅ 所有测试通过！")
    else:
        print("❌ 测试失败！")
    
    return result.wasSuccessful()

if __name__ == "__main__":
    run_tests()
