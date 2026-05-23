# 中医诊断按摩集成系统

## 概述

这是一个将中医诊断（望闻问切四诊）与机械按摩技术相结合的智能健康管理系统。系统通过中医体质辨识为用户提供个性化的按摩方案。

## 主要功能

### 1. 中医诊断系统
- **体质辨识**：支持9种中医体质类型的识别
  - 平和质
  - 阳虚质
  - 阴虚质
  - 痰湿质
  - 湿热质
  - 气虚质
  - 血瘀质
  - 气郁质
  - 特禀质

- **四诊数据处理**：整合望诊、闻诊、问诊、切诊信息
- **健康风险评估**：基于症状和体质分析健康风险

### 2. 机械按摩系统
- **个性化按摩程序**：根据体质生成定制化按摩方案
- **多种按摩手法**：
  - 补法、泄法、平补平泄
  - 揉按、推拿、点按、叩击
  - 滚法、揉捏、摩擦等
- **穴位精准定位**：支持百会、风池、肩井、足三里等常用穴位
- **压力和速度控制**：可调节的按摩参数

### 3. 集成系统
- **诊断-按摩一体化**：一键完成从诊断到按摩方案生成
- **患者历史管理**：记录和跟踪用户健康变化
- **健康报告生成**：自动生成完整的健康建议报告

## 文件结构

```
.
├── tcm_massage_system.py    # 集成系统主文件
├── massage_learner.py       # 原有按摩学习系统
├── massage_interface.py     # GUI界面
└── README_TCM_INTEGRATION.md # 本文档
```

## 快速开始

### 基本使用示例

```python
from tcm_massage_system import TCMMassageIntegratedSystem

# 创建系统实例
system = TCMMassageIntegratedSystem()

# 执行健康评估（提供症状列表）
patient_id = "patient_001"
symptoms = ["怕冷", "乏力", "食欲不振"]
result = system.perform_complete_health_assessment(patient_id, symptoms)

# 查看诊断结果
print(f"体质类型: {result['diagnosis']['primary_constitution']}")
print(f"按摩方案: {result['massage_program']['program_name']}")

# 执行按摩（模拟）
def progress_callback(info):
    print(f"进度: {info['progress']:.1f}% - {info['current_step'].description}")

massage_result = system.execute_massage_for_patient(patient_id, progress_callback)

# 生成报告
report = system.generate_report(patient_id)
print(report)
```

### 更多示例

#### 示例1：为不同体质的用户生成方案

```python
from tcm_massage_system import TCMMassageIntegratedSystem

system = TCMMassageIntegratedSystem()

# 阳虚质用户
result1 = system.perform_complete_health_assessment(
    "patient_yang", ["怕冷", "手脚冰凉", "腹泻"]
)

# 阴虚质用户
result2 = system.perform_complete_health_assessment(
    "patient_yin", ["怕热", "失眠", "口干", "便秘"]
)
```

#### 示例2：查看按摩程序详情

```python
from tcm_massage_system import MechanicalMassageSystem, ConstitutionType

massage_system = MechanicalMassageSystem()

# 获取阳虚质的按摩程序
program = massage_system.get_program_for_constitution(ConstitutionType.YANG_DEFICIENCY)

# 查看程序预览
preview = massage_system.get_program_preview(program)
print(f"程序名称: {preview['program_name']}")
print(f"总时长: {preview['total_duration']}")
print(f"步骤: {len(preview['steps'])}")
for step in preview['steps']:
    print(f"  {step['step']}. {step['technique']} - {step['body_part']}")
```

## 体质与对应的按摩方案

| 体质类型 | 按摩方案名称 | 主要手法 | 重点部位 |
|---------|------------|---------|---------|
| 平和质 | 全身放松按摩 | 平补平泄、揉按、推拿 | 全身 |
| 阳虚质 | 温阳补气按摩 | 补法、揉按、温灸 | 背部、腰部、腹部 |
| 阴虚质 | 滋阴润燥按摩 | 轻摩、揉按、平补平泄 | 头部、足部、肾经 |
| 痰湿质 | 化痰利湿按摩 | 泄法、揉按、推拿 | 脾胃区、腹部、四肢 |
| 湿热质 | 清热利湿按摩 | 泄法、轻揉、叩击 | 肝胆区、背部、下肢 |
| 气虚质 | 益气健脾按摩 | 补法、轻揉、点按 | 脾胃区、气海关元、背部 |
| 血瘀质 | 活血化瘀按摩 | 泄法、推拿、揉按 | 肝经、血海、膈俞 |
| 气郁质 | 疏肝理气按摩 | 揉按、推拿、平补平泄 | 肝经、太冲、膻中、胁肋部 |

## 核心API说明

### TCMDiagnosisEnhanced

增强的中医诊断系统

```python
from tcm_massage_system import TCMDiagnosisEnhanced

diagnosis_system = TCMDiagnosisEnhanced()

# 综合诊断
result = diagnosis_system.perform_comprehensive_diagnosis(
    patient_id="user001",
    symptoms=["怕冷", "乏力"],
    lifestyle_data={"sleep": "poor", "diet": "irregular"}
)
```

### MechanicalMassageSystem

机械按摩系统

```python
from tcm_massage_system import MechanicalMassageSystem, ConstitutionType

massage_system = MechanicalMassageSystem()

# 获取适合体质的按摩程序
program = massage_system.get_program_for_constitution(ConstitutionType.BALANCED)

# 执行按摩程序
result = massage_system.execute_program(
    program,
    callback=lambda info: print(f"进度: {info['progress']}%")
)
```

### TCMMassageIntegratedSystem

完整的集成系统

```python
from tcm_massage_system import TCMMassageIntegratedSystem

system = TCMMassageIntegratedSystem()

# 完整流程：诊断 -> 生成方案 -> 执行按摩
assessment = system.perform_complete_health_assessment("patient001", ["失眠", "疲劳"])
massage_result = system.execute_massage_for_patient("patient001")
report = system.generate_report("patient001")
```

## 扩展开发

### 添加新的按摩程序

```python
from tcm_massage_system import MassageProgram, MassageProgramStep, ConstitutionType

# 创建自定义按摩程序
custom_program = MassageProgram(
    program_id="CUSTOM_001",
    name="我的定制按摩",
    description="针对特定需求的按摩方案",
    constitution_type=ConstitutionType.BALANCED,
    steps=[
        MassageProgramStep(
            step_number=1,
            technique="揉按",
            body_part="头部",
            acupoints=["百会", "太阳"],
            duration=180,
            pressure_level=0.4,
            speed=0.5,
            description="放松头部"
        ),
        # 添加更多步骤...
    ],
    total_duration=1800,
    estimated_calories=150,
    difficulty_level=2
)

# 添加到程序库
massage_system = MechanicalMassageSystem()
massage_system.program_library[ConstitutionType.BALANCED].append(custom_program)
```

### 添加新的体质知识

```python
from tcm_massage_system import TCMDiagnosisEnhanced

diagnosis_system = TCMDiagnosisEnhanced()

# 扩展症状映射
diagnosis_system.symptom_mapping["新症状"] = [ConstitutionType.YANG_DEFICIENCY]
```

## 注意事项

1. **仅供参考**：本系统提供的建议仅供健康管理参考，不能替代专业医疗诊断
2. **按摩安全**：按摩时请注意力度和时间，如有不适应立即停止
3. **数据隐私**：系统本地存储患者数据，请注意数据安全

## 未来规划

- [ ] 集成更多中医诊断方法（如舌诊、脉诊的图像分析）
- [ ] 添加更多按摩手法和穴位
- [ ] 支持与实际按摩机器人硬件的连接
- [ ] 添加用户健康数据趋势分析
- [ ] 开发移动端应用

## 参考文献

- 中医体质分类与判定标准
- 按摩学基础理论
- 经络穴位图谱

## 联系方式

如有问题或建议，欢迎反馈。
