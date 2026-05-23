#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医诊断按摩系统 - 使用示例
"""

from tcm_massage_system import TCMMassageIntegratedSystem, ConstitutionType


def example_1_basic_usage():
    """示例1: 基本使用流程"""
    print("=" * 70)
    print("示例1: 基本使用流程")
    print("=" * 70)
    
    # 创建系统实例
    system = TCMMassageIntegratedSystem()
    
    # 模拟患者数据
    patient_id = "patient_001"
    symptoms = ["怕冷", "乏力", "食欲不振", "手脚冰凉"]
    
    print(f"\n患者ID: {patient_id}")
    print(f"症状: {', '.join(symptoms)}")
    
    # 执行健康评估
    print("\n正在进行健康评估...")
    result = system.perform_complete_health_assessment(patient_id, symptoms)
    
    # 显示诊断结果
    diagnosis = result['diagnosis']
    print(f"\n🔍 诊断结果:")
    print(f"   • 体质类型: {diagnosis['primary_constitution']}")
    print(f"   • 体质描述: {diagnosis['constitution_details'].get('description', '')}")
    
    # 显示按摩方案
    program = result['massage_program']
    print(f"\n💆 按摩方案: {program['program_name']}")
    print(f"   • 总时长: {program['total_duration']}")
    print(f"   • 难度: {program['difficulty']}")
    print(f"   • 步骤数: {program['steps_count']}")
    
    # 显示建议
    recommendations = diagnosis['recommendations']
    print(f"\n📋 建议:")
    print(f"   • 按摩手法: {', '.join(recommendations['massage'].get('techniques', []))}")
    print(f"   • 按摩频率: {recommendations['massage'].get('frequency', '')}")
    print(f"   • 推荐食物: {', '.join(recommendations['dietary'].get('recommended_foods', []))}")
    
    return result


def example_2_multiple_patients():
    """示例2: 处理多个患者"""
    print("\n" + "=" * 70)
    print("示例2: 处理多个患者")
    print("=" * 70)
    
    system = TCMMassageIntegratedSystem()
    
    # 多个患者案例
    patients = [
        {
            "id": "patient_yang",
            "name": "张三",
            "symptoms": ["怕冷", "手脚冰凉", "腹泻", "精神不振"],
            "description": "阳虚体质典型案例"
        },
        {
            "id": "patient_yin",
            "name": "李四",
            "symptoms": ["怕热", "失眠", "口干", "便秘", "皮肤干燥"],
            "description": "阴虚体质典型案例"
        },
        {
            "id": "patient_phlegm",
            "name": "王五",
            "symptoms": ["肥胖", "痰多", "口苦", "身体沉重"],
            "description": "痰湿体质典型案例"
        }
    ]
    
    for patient in patients:
        print(f"\n{'─' * 70}")
        print(f"👤 患者: {patient['name']} ({patient['description']})")
        
        # 执行评估
        result = system.perform_complete_health_assessment(
            patient['id'],
            patient['symptoms']
        )
        
        # 简要结果
        print(f"   体质: {result['diagnosis']['primary_constitution']}")
        print(f"   方案: {result['massage_program']['program_name']}")


def example_3_massage_execution():
    """示例3: 执行按摩流程"""
    print("\n" + "=" * 70)
    print("示例3: 执行按摩流程")
    print("=" * 70)
    
    system = TCMMassageIntegratedSystem()
    
    # 先创建评估
    patient_id = "test_patient"
    system.perform_complete_health_assessment(patient_id, ["疲劳", "肩颈酸痛"])
    
    # 执行按摩
    print(f"\n🤖 开始为患者 {patient_id} 执行按摩...")
    
    # 进度回调函数
    def massage_progress(info):
        print(f"   进度: [{info['step']}/{info['total_steps']}] "
              f"{info['progress']:3.0f}% - {info['current_step'].description}")
    
    # 执行按摩
    result = system.execute_massage_for_patient(patient_id, massage_progress)
    
    if result.get('success'):
        print(f"\n✅ 按摩完成!")
        print(f"   完成步骤: {result['steps_completed']}/{result['total_steps']}")
        print(f"   状态: {result['status']}")


def example_4_report_generation():
    """示例4: 生成健康报告"""
    print("\n" + "=" * 70)
    print("示例4: 生成健康报告")
    print("=" * 70)
    
    system = TCMMassageIntegratedSystem()
    
    patient_id = "report_patient"
    symptoms = ["失眠", "烦躁", "口干", "便秘"]
    
    # 执行评估
    system.perform_complete_health_assessment(patient_id, symptoms)
    
    # 生成报告
    print(f"\n📄 正在生成患者 {patient_id} 的健康报告...")
    report = system.generate_report(patient_id)
    
    # 显示报告
    print(report)
    
    # 也可以保存到文件
    with open(f"health_report_{patient_id}.txt", 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"\n报告已保存到: health_report_{patient_id}.txt")


def example_5_custom_program():
    """示例5: 查看和定制按摩程序"""
    print("\n" + "=" * 70)
    print("示例5: 查看和定制按摩程序")
    print("=" * 70)
    
    from tcm_massage_system import MechanicalMassageSystem, ConstitutionType
    
    massage_system = MechanicalMassageSystem()
    
    # 查看所有体质的按摩程序
    print("\n📋 各体质按摩程序概览:")
    for const_type in ConstitutionType:
        if const_type in massage_system.program_library:
            programs = massage_system.program_library[const_type]
            if programs:
                program = programs[0]
                print(f"   • {const_type.value}: {program.name} ({program.total_duration//60}分钟)")
    
    # 查看阳虚质的详细程序
    print(f"\n🔍 阳虚质按摩程序详情:")
    yang_program = massage_system.get_program_for_constitution(ConstitutionType.YANG_DEFICIENCY)
    preview = massage_system.get_program_preview(yang_program)
    
    print(f"   名称: {preview['program_name']}")
    print(f"   描述: {preview['description']}")
    print(f"   总时长: {preview['total_duration']}")
    print(f"   难度: {preview['difficulty']}")
    
    print(f"\n📝 详细步骤:")
    for step in preview['steps']:
        print(f"   {step['step']}. {step['technique']} - {step['body_part']} ({step['duration']}秒)")


def main():
    """主函数 - 运行所有示例"""
    print("\n" + "=" * 70)
    print("    中医诊断按摩系统 - 使用示例集合")
    print("=" * 70)
    
    try:
        # 运行所有示例
        example_1_basic_usage()
        example_2_multiple_patients()
        example_3_massage_execution()
        example_4_report_generation()
        example_5_custom_program()
        
        print("\n" + "=" * 70)
        print("✅ 所有示例运行完成!")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ 运行时出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
