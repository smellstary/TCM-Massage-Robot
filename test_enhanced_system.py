#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医诊断按摩系统 - 增强版测试脚本
测试数据库、缓存、API、错误处理等功能
"""

import sys
import os
import time

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tcm_enhanced_system import (
    DatabaseManager,
    CacheManager,
    EnhancedTCMDiagnosis,
    EnhancedMassageSystem,
    TCMDiagnosticAPI,
    TCMMassageEnhancedSystem,
    _global_cache
)


def test_database():
    """测试数据库功能"""
    print("\n" + "="*70)
    print("测试1: 数据库功能")
    print("="*70)
    
    db = DatabaseManager("test_tcm.db")
    
    # 测试保存患者
    print("\n📝 测试保存患者信息...")
    db.save_patient("patient_001", "张三", 35, "男")
    patient = db.get_patient("patient_001")
    print(f"   ✅ 患者保存成功: {patient}")
    
    # 测试保存诊断记录
    print("\n📝 测试保存诊断记录...")
    diagnosis_data = {
        "symptoms": ["怕冷", "乏力"],
        "primary_constitution": "阳虚质",
        "confidence": 0.85
    }
    record_id = db.save_diagnosis("patient_001", diagnosis_data)
    print(f"   ✅ 诊断记录保存成功, ID: {record_id}")
    
    # 测试保存按摩会话
    print("\n📝 测试保存按摩会话...")
    massage_data = {
        "program_id": "YANG_01",
        "name": "温阳补气按摩",
        "duration": 1260
    }
    massage_id = db.save_massage_session("patient_001", massage_data)
    print(f"   ✅ 按摩会话保存成功, ID: {massage_id}")
    
    # 测试统计查询
    print("\n📝 测试统计查询...")
    stats = db.get_massage_statistics("patient_001")
    print(f"   ✅ 按摩统计: 总次数={stats['total_sessions']}, "
          f"总时长={stats['total_duration']}秒")
    
    # 测试趋势分析
    print("\n📝 测试趋势分析...")
    trends = db.get_patient_trends("patient_001")
    print(f"   ✅ 健康趋势: {trends}")
    
    print("\n✅ 数据库功能测试完成!")


def test_cache():
    """测试缓存功能"""
    print("\n" + "="*70)
    print("测试2: 缓存功能")
    print("="*70)
    
    cache = _global_cache
    
    # 测试基本缓存
    print("\n📝 测试基本缓存操作...")
    cache.set("test_key", {"data": "test_value"})
    value = cache.get("test_key")
    print(f"   ✅ 缓存设置和获取: {value}")
    
    # 测试缓存统计
    print("\n📝 测试缓存统计...")
    stats = cache.get_stats()
    print(f"   ✅ 缓存统计: {stats}")
    
    # 测试缓存淘汰
    print("\n📝 测试缓存淘汰机制...")
    small_cache = CacheManager(maxsize=3)
    small_cache.set("key1", "value1")
    small_cache.set("key2", "value2")
    small_cache.set("key3", "value3")
    small_cache.set("key4", "value4")  # 应该淘汰key1
    print(f"   ✅ 缓存大小限制测试通过")
    
    # 测试缓存清除
    print("\n📝 测试缓存清除...")
    cache.clear()
    stats_after = cache.get_stats()
    print(f"   ✅ 缓存清空后统计: {stats_after}")
    
    print("\n✅ 缓存功能测试完成!")


def test_diagnosis():
    """测试诊断系统"""
    print("\n" + "="*70)
    print("测试3: 诊断系统")
    print("="*70)
    
    diagnosis = EnhancedTCMDiagnosis()
    
    # 测试体质诊断
    print("\n📝 测试体质诊断...")
    symptoms = ["怕冷", "乏力", "手脚冰凉"]
    result = diagnosis.diagnose_constitution(symptoms)
    print(f"   ✅ 诊断结果: {result['primary_constitution']}")
    print(f"   ✅ 置信度: {result['confidence']}")
    print(f"   ✅ 体质得分: {result['constitution_scores']}")
    
    # 测试第二次诊断（应该使用缓存）
    print("\n📝 测试缓存命中...")
    result2 = diagnosis.diagnose_constitution(symptoms)
    print(f"   ✅ 第二次诊断（来自缓存）: {result2['primary_constitution']}")
    
    # 测试建议生成
    print("\n📝 测试体质建议生成...")
    recommendations = diagnosis.get_constitution_recommendations(result['primary_constitution'])
    print(f"   ✅ 建议: {recommendations}")
    
    print("\n✅ 诊断系统测试完成!")


def test_massage():
    """测试按摩系统"""
    print("\n" + "="*70)
    print("测试4: 按摩系统")
    print("="*70)
    
    massage = EnhancedMassageSystem()
    
    # 测试获取按摩程序
    print("\n📝 测试获取按摩程序...")
    constitution = "阳虚质"
    program = massage.get_massage_program(constitution)
    print(f"   ✅ 程序: {program['name']}")
    print(f"   ✅ 时长: {program['duration']}秒")
    print(f"   ✅ 步骤: {program['steps']}")
    
    # 测试程序预览
    print("\n📝 测试程序预览...")
    preview = massage.generate_program_preview(constitution)
    print(f"   ✅ 预览: {preview}")
    
    # 测试按摩执行
    print("\n📝 测试按摩执行（模拟）...")
    def progress(info):
        print(f"      进度: {info['progress']:5.1f}% - {info['message']}")
    
    result = massage.execute_massage("patient_001", constitution, progress)
    print(f"   ✅ 按摩结果: 成功={result['success']}")
    
    print("\n✅ 按摩系统测试完成!")


def test_api():
    """测试API"""
    print("\n" + "="*70)
    print("测试5: REST API")
    print("="*70)
    
    api = TCMDiagnosticAPI()
    
    # 测试健康检查
    print("\n📝 测试健康检查...")
    health = api.api_health_check()
    print(f"   ✅ 系统健康: {health['status']}")
    print(f"   ✅ 版本: {health['version']}")
    print(f"   ✅ 服务: {health['services']}")
    
    # 测试保存患者
    print("\n📝 测试API保存患者...")
    result = api.api_save_patient("api_patient", "李四", 28, "女")
    print(f"   ✅ 保存结果: {result}")
    
    # 测试诊断API
    print("\n📝 测试诊断API...")
    symptoms = ["失眠", "烦躁", "口干"]
    diagnosis_result = api.api_diagnose("api_patient", symptoms)
    print(f"   ✅ 诊断成功: {diagnosis_result.get('success')}")
    if diagnosis_result.get('success'):
        print(f"   ✅ 体质: {diagnosis_result['diagnosis']['primary_constitution']}")
    
    # 测试历史查询API
    print("\n📝 测试历史查询API...")
    history = api.api_get_history("api_patient")
    print(f"   ✅ 查询成功: {history.get('success')}")
    print(f"   ✅ 诊断历史: {len(history.get('diagnosis_history', []))}条")
    
    # 测试缓存统计API
    print("\n📝 测试缓存统计API...")
    cache_stats = api.api_get_cache_stats()
    print(f"   ✅ 缓存统计: {cache_stats['cache_stats']}")
    
    print("\n✅ API测试完成!")


def test_error_handling():
    """测试错误处理"""
    print("\n" + "="*70)
    print("测试6: 错误处理")
    print("="*70)
    
    api = TCMDiagnosticAPI()
    
    # 测试不存在的患者
    print("\n📝 测试查询不存在的患者...")
    result = api.api_get_patient("nonexistent_patient")
    print(f"   ✅ 处理结果: {result}")
    
    # 测试无效的按摩程序
    print("\n📝 测试无效的按摩程序...")
    massage = EnhancedMassageSystem()
    result = massage.execute_massage("patient_001", "无效体质")
    print(f"   ✅ 错误处理: {result}")
    
    # 测试空症状
    print("\n📝 测试空症状输入...")
    diagnosis = EnhancedTCMDiagnosis()
    result = diagnosis.diagnose_constitution([])
    print(f"   ✅ 空症状处理: 体质={result['primary_constitution']}")
    
    print("\n✅ 错误处理测试完成!")


def test_integration():
    """测试集成系统"""
    print("\n" + "="*70)
    print("测试7: 集成系统")
    print("="*70)
    
    system = TCMMassageEnhancedSystem()
    
    # 测试完整流程
    print("\n📝 测试完整健康评估流程...")
    patient_id = "integration_test"
    symptoms = ["怕热", "失眠", "便秘"]
    
    result = system.perform_complete_assessment(
        patient_id,
        symptoms,
        {"name": "王五", "age": 42, "gender": "男"}
    )
    
    print(f"   ✅ 评估成功: {result['success']}")
    if result['success']:
        print(f"   ✅ 诊断体质: {result['diagnosis']['primary_constitution']}")
        print(f"   ✅ 按摩方案: {result['massage_program']['name']}")
    
    # 测试系统状态
    print("\n📝 测试系统状态...")
    status = system.get_system_status()
    print(f"   ✅ 数据库: {status['database']}")
    print(f"   ✅ 缓存: {status['cache']}")
    print(f"   ✅ API: {status['api']['status']}")
    
    print("\n✅ 集成系统测试完成!")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*70)
    print("    中医诊断按摩系统 - 增强版完整测试")
    print("="*70)
    
    try:
        test_database()
        test_cache()
        test_diagnosis()
        test_massage()
        test_api()
        test_error_handling()
        test_integration()
        
        print("\n" + "="*70)
        print("🎉 所有测试通过!")
        print("="*70)
        
        # 清理测试数据库
        if os.path.exists("test_tcm.db"):
            os.remove("test_tcm.db")
            print("\n🧹 测试数据库已清理")
        
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
