#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医诊断按摩系统 - 第二阶段单元测试
使用 pytest 框架
"""

import pytest
import sys
import os
import json
from datetime import datetime
from unittest.mock import Mock, patch

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestMLConstitutionClassifier:
    """测试机器学习体质分类器"""
    
    def test_initialization(self):
        """测试初始化"""
        try:
            from phase2_ml_visualization import MLConstitutionClassifier
            classifier = MLConstitutionClassifier()
            assert classifier is not None
            assert len(classifier.feature_names) == 18
            assert len(classifier.constitution_types) == 8
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_symptoms_to_features(self):
        """测试症状转换为特征"""
        try:
            from phase2_ml_visualization import MLConstitutionClassifier
            classifier = MLConstitutionClassifier()
            
            # 测试症状转换
            features = classifier._symptoms_to_features(["怕冷", "乏力"])
            assert len(features) == 18
            assert features[0] == 1.0  # 怕冷
            assert features[2] == 1.0  # 乏力
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_predict_constitution(self):
        """测试体质预测"""
        try:
            from phase2_ml_visualization import MLConstitutionClassifier
            classifier = MLConstitutionClassifier()
            
            # 测试阳虚质预测
            symptoms = ["怕冷", "乏力", "手脚冰凉"]
            result = classifier.predict_constitution(symptoms)
            
            assert "primary_constitution" in result
            assert "confidence" in result
            assert "constitution_scores" in result
            assert 0 <= result["confidence"] <= 1
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_rule_based_prediction(self):
        """测试规则预测"""
        try:
            from phase2_ml_visualization import MLConstitutionClassifier
            classifier = MLConstitutionClassifier()
            
            # 测试空症状
            result = classifier._rule_based_prediction([])
            assert result["primary_constitution"] == "平和质"
            
            # 测试单一症状
            result = classifier._rule_based_prediction(["怕冷"])
            assert result["primary_constitution"] == "阳虚质"
            
        except ImportError:
            pytest.skip("模块导入失败")


class TestTCMVisualization:
    """测试数据可视化"""
    
    def test_visualization_initialization(self):
        """测试可视化初始化"""
        try:
            from phase2_ml_visualization import TCMVisualization
            viz = TCMVisualization()
            assert viz is not None
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_generate_radar_chart(self):
        """测试雷达图生成"""
        try:
            from phase2_ml_visualization import TCMVisualization
            viz = TCMVisualization()
            
            scores = {
                "平和质": 0.2,
                "阳虚质": 0.5,
                "阴虚质": 0.1,
                "痰湿质": 0.1,
                "湿热质": 0.05,
                "气虚质": 0.0,
                "血瘀质": 0.0,
                "气郁质": 0.0
            }
            
            result = viz.generate_radar_chart(scores)
            assert result is not None
            assert "base64" in result or "svg" in result
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_placeholder_generation(self):
        """测试占位符生成"""
        try:
            from phase2_ml_visualization import TCMVisualization
            viz = TCMVisualization()
            
            # 测试空数据的占位符
            placeholder = viz._generate_placeholder_radar()
            assert placeholder is not None
            
        except ImportError:
            pytest.skip("模块导入失败")


class TestEnhancedMLDiagnosis:
    """测试增强的诊断系统"""
    
    def test_diagnosis_initialization(self):
        """测试诊断系统初始化"""
        try:
            from phase2_ml_visualization import EnhancedMLDiagnosis
            diagnosis = EnhancedMLDiagnosis()
            assert diagnosis is not None
            assert len(diagnosis.recommendations) == 8
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_diagnose(self):
        """测试诊断功能"""
        try:
            from phase2_ml_visualization import EnhancedMLDiagnosis
            diagnosis = EnhancedMLDiagnosis()
            
            symptoms = ["怕冷", "乏力"]
            result = diagnosis.diagnose(symptoms)
            
            assert "diagnosis" in result
            assert "recommendations" in result
            assert "visualization" in result
            
            diagnosis_result = result["diagnosis"]
            assert "primary_constitution" in diagnosis_result
            assert "confidence" in diagnosis_result
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_recommendations(self):
        """测试建议生成"""
        try:
            from phase2_ml_visualization import EnhancedMLDiagnosis
            diagnosis = EnhancedMLDiagnosis()
            
            symptoms = ["怕冷"]
            result = diagnosis.diagnose(symptoms)
            
            recommendations = result["recommendations"]
            assert "massage_techniques" in recommendations
            assert "dietary" in recommendations
            assert "lifestyle" in recommendations
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_generate_report(self):
        """测试报告生成"""
        try:
            from phase2_ml_visualization import EnhancedMLDiagnosis
            diagnosis = EnhancedMLDiagnosis()
            
            # 空历史数据
            result = diagnosis.generate_report_with_charts("test_user", [])
            assert "error" in result
            
            # 有历史数据
            history = [
                {"constitution_type": "阳虚质", "confidence": 0.85}
            ]
            result = diagnosis.generate_report_with_charts("test_user", history)
            assert "patient_id" in result
            
        except ImportError:
            pytest.skip("模块导入失败")


class TestTCMWebAPI:
    """测试Web API"""
    
    def test_api_initialization(self):
        """测试API初始化"""
        try:
            from phase2_ml_visualization import TCMWebAPI
            api = TCMWebAPI()
            assert api is not None
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_health_check(self):
        """测试健康检查"""
        try:
            from phase2_ml_visualization import TCMWebAPI
            api = TCMWebAPI()
            
            result = api.api_health_check()
            
            assert result["status"] == "healthy"
            assert "version" in result
            assert "features" in result
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_api_diagnose(self):
        """测试诊断API"""
        try:
            from phase2_ml_visualization import TCMWebAPI
            api = TCMWebAPI()
            
            symptoms = ["怕冷", "乏力"]
            result = api.api_diagnose("test_user", symptoms)
            
            assert result["success"] is True
            assert "diagnosis" in result
            assert "recommendations" in result
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_api_predict(self):
        """测试快速预测API"""
        try:
            from phase2_ml_visualization import TCMWebAPI
            api = TCMWebAPI()
            
            symptoms = ["失眠", "烦躁"]
            result = api.api_predict(symptoms)
            
            assert result["success"] is True
            assert "result" in result
            
        except ImportError:
            pytest.skip("模块导入失败")


class TestPhase2IntegratedSystem:
    """测试第二阶段集成系统"""
    
    def test_system_initialization(self):
        """测试系统初始化"""
        try:
            from phase2_ml_visualization import Phase2IntegratedSystem
            system = Phase2IntegratedSystem()
            assert system is not None
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_full_diagnosis_flow(self):
        """测试完整诊断流程"""
        try:
            from phase2_ml_visualization import Phase2IntegratedSystem
            system = Phase2IntegratedSystem()
            
            symptoms = ["怕冷", "乏力", "手脚冰凉"]
            result = system.full_diagnosis_flow("test_user", symptoms)
            
            assert "patient_id" in result
            assert "primary_constitution" in result
            assert "confidence" in result
            assert "method" in result
            assert "recommendations" in result
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_batch_diagnosis(self):
        """测试批量诊断"""
        try:
            from phase2_ml_visualization import Phase2IntegratedSystem
            system = Phase2IntegratedSystem()
            
            diagnoses = [
                {"patient_id": "user1", "symptoms": ["怕冷"]},
                {"patient_id": "user2", "symptoms": ["怕热"]}
            ]
            
            results = system.batch_diagnosis(diagnoses)
            assert len(results) == 2
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_get_capabilities(self):
        """测试获取系统能力"""
        try:
            from phase2_ml_visualization import Phase2IntegratedSystem
            system = Phase2IntegratedSystem()
            
            capabilities = system.get_system_capabilities()
            
            assert "machine_learning" in capabilities
            assert "visualization" in capabilities
            assert "database" in capabilities
            assert "api" in capabilities
            
        except ImportError:
            pytest.skip("模块导入失败")


class TestErrorHandling:
    """测试错误处理"""
    
    def test_invalid_symptoms(self):
        """测试无效症状"""
        try:
            from phase2_ml_visualization import EnhancedMLDiagnosis
            diagnosis = EnhancedMLDiagnosis()
            
            # 测试空症状
            result = diagnosis.diagnose([])
            assert result["diagnosis"]["primary_constitution"] is not None
            
            # 测试无效症状
            result = diagnosis.diagnose(["无效症状"])
            assert result["diagnosis"]["primary_constitution"] is not None
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_api_error_handling(self):
        """测试API错误处理"""
        try:
            from phase2_ml_visualization import TCMWebAPI
            api = TCMWebAPI()
            
            # 测试空症状
            result = api.api_diagnose("test_user", [])
            # 应该能处理，不抛出异常
            assert "success" in result
            
        except ImportError:
            pytest.skip("模块导入失败")


class TestIntegration:
    """集成测试"""
    
    def test_full_workflow(self):
        """测试完整工作流"""
        try:
            from phase2_ml_visualization import Phase2IntegratedSystem
            
            system = Phase2IntegratedSystem()
            
            # 1. 诊断
            symptoms = ["怕冷", "乏力", "手脚冰凉"]
            result = system.full_diagnosis_flow("integration_test", symptoms)
            
            assert result["success"] is not False
            assert result["primary_constitution"] in [
                "阳虚质", "平和质", "气虚质"
            ]
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_multiple_users(self):
        """测试多用户"""
        try:
            from phase2_ml_visualization import Phase2IntegratedSystem
            
            system = Phase2IntegratedSystem()
            
            users = [
                ("user1", ["怕冷", "乏力"]),
                ("user2", ["怕热", "失眠"]),
                ("user3", ["肥胖", "痰多"])
            ]
            
            results = []
            for user_id, symptoms in users:
                result = system.full_diagnosis_flow(user_id, symptoms)
                results.append(result)
            
            assert len(results) == 3
            assert len(set(r["patient_id"] for r in results)) == 3
            
        except ImportError:
            pytest.skip("模块导入失败")


# ============================================================
# 性能测试
# ============================================================

class TestPerformance:
    """性能测试"""
    
    def test_diagnosis_performance(self):
        """测试诊断性能"""
        try:
            from phase2_ml_visualization import Phase2IntegratedSystem
            import time
            
            system = Phase2IntegratedSystem()
            
            start_time = time.time()
            
            # 执行100次诊断
            for i in range(100):
                system.full_diagnosis_flow(
                    f"perf_user_{i}",
                    ["怕冷", "乏力", "失眠"]
                )
            
            end_time = time.time()
            elapsed = end_time - start_time
            
            print(f"\n⏱️ 100次诊断耗时: {elapsed:.3f}秒")
            print(f"   平均每次: {elapsed/100*1000:.2f}毫秒")
            
            # 应该能在10秒内完成100次
            assert elapsed < 10
            
        except ImportError:
            pytest.skip("模块导入失败")
    
    def test_concurrent_access(self):
        """测试并发访问"""
        try:
            from phase2_ml_visualization import Phase2IntegratedSystem
            import threading
            
            system = Phase2IntegratedSystem()
            results = []
            
            def diagnose_task(user_id):
                result = system.full_diagnosis_flow(
                    user_id,
                    ["怕冷", "乏力"]
                )
                results.append(result)
            
            threads = []
            for i in range(10):
                t = threading.Thread(target=diagnose_task, args=(f"thread_user_{i}",))
                threads.append(t)
                t.start()
            
            for t in threads:
                t.join()
            
            assert len(results) == 10
            
        except ImportError:
            pytest.skip("模块导入失败")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
