#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医诊断按摩系统集成模块
Integrated TCM Diagnosis and Massage System
结合中医四诊合参与机械按摩技术的智能健康管理系统
"""

import json
import time
import random
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

# 从现有系统导入必要的类型
try:
    from massage_learner import (
        MassageTechnique, BodyPart, ConstitutionType,
        FourDiagnosisData, ConstitutionAssessmentResult,
        TraditionalChineseMedicineDiagnosisSystem,
        Acupoint
    )
except ImportError:
    # 定义备份类型
    class MassageTechnique(Enum):
        PRESSING = "按压"
        KNEADING = "揉捏"
        STROKING = "抚摸"
        TAPPING = "叩击"
        VIBRATING = "振动"
        RUBBING = "摩擦"
        ROLLING = "滚法"
        SUPPLEMENTING = "补法"
        PURGING = "泄法"
        BALANCED = "平补平泄"

    class BodyPart(Enum):
        HEAD = "头部"
        NECK = "颈部"
        SHOULDERS = "肩膀"
        ARMS = "手臂"
        BACK = "背部"
        WAIST = "腰部"
        LEGS = "腿部"
        FEET = "足部"

    class ConstitutionType(Enum):
        BALANCED = "平和质"
        YANG_DEFICIENCY = "阳虚质"
        YIN_DEFICIENCY = "阴虚质"
        PHLEGM_DAMP = "痰湿质"
        DAMP_HEAT = "湿热质"
        QI_DEFICIENCY = "气虚质"
        BLOOD_STASIS = "血瘀质"
        QI_STAGNATION = "气郁质"
        SPECIAL_CONDITION = "特禀质"

    @dataclass
    class FourDiagnosisData:
        complexion: str = ""
        tongue_color: str = ""
        tongue_coating: str = ""
        pulse_condition: str = ""
        body_shape: str = ""
        voice: str = ""
        breath: str = ""
        body_odor: str = ""
        chills_heat: str = ""
        sweating: str = ""
        appetite: str = ""
        sleep: str = ""
        urination: str = ""
        pain: str = ""
        mental_state: str = ""
        pulse_rate: int = 72
        pulse_strength: str = "中等"
        pulse_width: str = "适中"
        pulse_tension: str = "适中"

# === 中医诊断增强模块 ===

class TCMDiagnosisEnhanced:
    """增强的中医诊断系统"""

    def __init__(self):
        self.constitution_knowledge = self._load_constitution_knowledge()
        self.symptom_mapping = self._load_symptom_mapping()

    def _load_constitution_knowledge(self) -> Dict[ConstitutionType, Dict[str, Any]]:
        """加载详细的体质知识"""
        return {
            ConstitutionType.BALANCED: {
                "name": "平和质",
                "description": "阴阳气血调和，体态适中，面色红润，精力充沛",
                "key_features": ["面色红润", "精神饱满", "睡眠良好", "食欲佳", "二便调"],
                "health_risk": "低",
                "lifestyle_advice": ["保持规律作息", "均衡饮食", "适度运动", "调畅情志"],
                "dietary_recommendations": ["五谷杂粮", "新鲜蔬果", "饮食有节"]
            },
            ConstitutionType.YANG_DEFICIENCY: {
                "name": "阳虚质",
                "description": "阳气不足，畏寒怕冷，手足不温，喜热饮食",
                "key_features": ["畏寒肢冷", "面色苍白", "大便溏薄", "小便清长", "舌淡胖"],
                "health_risk": "中等",
                "lifestyle_advice": ["注意保暖", "避免生冷", "多晒太阳", "适量运动"],
                "dietary_recommendations": ["羊肉", "牛肉", "韭菜", "生姜", "桂圆", "红枣"]
            },
            ConstitutionType.YIN_DEFICIENCY: {
                "name": "阴虚质",
                "description": "阴液不足，口燥咽干，手足心热，舌红少苔",
                "key_features": ["口干咽燥", "手足心热", "盗汗", "舌红少苔", "脉细数"],
                "health_risk": "中等",
                "lifestyle_advice": ["保证睡眠", "避免熬夜", "少食辛辣", "保持心情平静"],
                "dietary_recommendations": ["银耳", "百合", "莲子", "梨", "鸭肉", "甲鱼"]
            },
            ConstitutionType.PHLEGM_DAMP: {
                "name": "痰湿质",
                "description": "痰湿内蕴，体型肥胖，面部油腻，胸闷腹胀",
                "key_features": ["体型肥胖", "面部油腻", "痰多", "胸闷", "舌苔厚腻"],
                "health_risk": "较高",
                "lifestyle_advice": ["饮食清淡", "加强运动", "避免潮湿环境", "少饮酒"],
                "dietary_recommendations": ["冬瓜", "薏米", "红豆", "荷叶", "白萝卜", "陈皮"]
            },
            ConstitutionType.DAMP_HEAT: {
                "name": "湿热质",
                "description": "湿热内蕴，面部油腻，口苦口臭，大便黏滞",
                "key_features": ["面部油光", "口苦口臭", "大便黏滞", "小便短黄", "舌红苔黄腻"],
                "health_risk": "较高",
                "lifestyle_advice": ["保持清洁", "避免湿热环境", "清淡饮食", "戒烟酒"],
                "dietary_recommendations": ["苦瓜", "苦菊", "绿豆", "薏米", "莲子", "荷叶"]
            },
            ConstitutionType.QI_DEFICIENCY: {
                "name": "气虚质",
                "description": "元气不足，气短懒言，神疲乏力，自汗易感",
                "key_features": ["气短懒言", "疲乏无力", "自汗", "舌淡", "脉弱"],
                "health_risk": "中等",
                "lifestyle_advice": ["避免过度劳累", "保证休息", "适量运动", "注意保暖"],
                "dietary_recommendations": ["黄芪", "党参", "山药", "大枣", "鸡肉", "牛肉"]
            },
            ConstitutionType.BLOOD_STASIS: {
                "name": "血瘀质",
                "description": "血液瘀滞，面色晦暗，肌肤甲错，舌质紫暗",
                "key_features": ["面色晦暗", "肌肤甲错", "痛经", "舌质紫暗", "脉涩"],
                "health_risk": "较高",
                "lifestyle_advice": ["保持心情舒畅", "适量运动", "避免久坐", "注意保暖"],
                "dietary_recommendations": ["山楂", "黑木耳", "洋葱", "红酒", "玫瑰花茶", "桃仁"]
            },
            ConstitutionType.QI_STAGNATION: {
                "name": "气郁质",
                "description": "气机郁滞，情志抑郁，胸胁胀痛，善太息",
                "key_features": ["情志抑郁", "胸胁胀痛", "善太息", "乳房胀痛", "脉弦"],
                "health_risk": "中等",
                "lifestyle_advice": ["调畅情志", "多社交", "听音乐", "适量运动"],
                "dietary_recommendations": ["玫瑰花", "茉莉花", "橘皮", "香橼", "佛手", "韭菜"]
            }
        }

    def _load_symptom_mapping(self) -> Dict[str, List[ConstitutionType]]:
        """加载症状与体质映射关系"""
        return {
            "怕冷": [ConstitutionType.YANG_DEFICIENCY],
            "怕热": [ConstitutionType.YIN_DEFICIENCY, ConstitutionType.DAMP_HEAT],
            "乏力": [ConstitutionType.QI_DEFICIENCY],
            "肥胖": [ConstitutionType.PHLEGM_DAMP],
            "便秘": [ConstitutionType.YIN_DEFICIENCY, ConstitutionType.DAMP_HEAT],
            "腹泻": [ConstitutionType.YANG_DEFICIENCY, ConstitutionType.QI_DEFICIENCY],
            "痛经": [ConstitutionType.BLOOD_STASIS, ConstitutionType.QI_STAGNATION],
            "失眠": [ConstitutionType.YIN_DEFICIENCY, ConstitutionType.QI_STAGNATION],
            "食欲不振": [ConstitutionType.QI_DEFICIENCY, ConstitutionType.YANG_DEFICIENCY],
            "情绪低落": [ConstitutionType.QI_STAGNATION],
            "皮肤干燥": [ConstitutionType.YIN_DEFICIENCY, ConstitutionType.BLOOD_STASIS],
            "痰多": [ConstitutionType.PHLEGM_DAMP],
            "口苦": [ConstitutionType.DAMP_HEAT],
            "容易感冒": [ConstitutionType.QI_DEFICIENCY]
        }

    def perform_comprehensive_diagnosis(self, patient_id: str, symptoms: List[str],
                                       lifestyle_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """进行综合诊断"""
        # 构建四诊数据
        diagnosis_data = self._symptoms_to_diagnosis_data(symptoms)

        # 使用基础诊断系统
        try:
            from massage_learner import TraditionalChineseMedicineDiagnosisSystem
            base_system = TraditionalChineseMedicineDiagnosisSystem()
            assessment = base_system.assess_constitution(patient_id, diagnosis_data)
        except ImportError:
            assessment = self._simple_assessment(patient_id, symptoms)

        # 生成增强诊断结果
        enhanced_result = {
            "patient_id": patient_id,
            "diagnosis_time": datetime.now().isoformat(),
            "primary_constitution": assessment.primary_constitution.value if hasattr(assessment, 'primary_constitution') else ConstitutionType.BALANCED.value,
            "constitution_details": self._get_constitution_details(
                assessment.primary_constitution if hasattr(assessment, 'primary_constitution') else ConstitutionType.BALANCED
            ),
            "symptoms_analysis": self._analyze_symptoms(symptoms),
            "health_risks": self._identify_health_risks(symptoms),
            "recommendations": {
                "massage": self._get_massage_recommendations(
                    assessment.primary_constitution if hasattr(assessment, 'primary_constitution') else ConstitutionType.BALANCED
                ),
                "dietary": self._get_dietary_recommendations(
                    assessment.primary_constitution if hasattr(assessment, 'primary_constitution') else ConstitutionType.BALANCED
                ),
                "lifestyle": self._get_lifestyle_recommendations(
                    assessment.primary_constitution if hasattr(assessment, 'primary_constitution') else ConstitutionType.BALANCED
                ),
                "acupoints": assessment.acupoint_recommendations if hasattr(assessment, 'acupoint_recommendations') else []
            }
        }

        return enhanced_result

    def _symptoms_to_diagnosis_data(self, symptoms: List[str]) -> FourDiagnosisData:
        """将症状转换为四诊数据"""
        data = FourDiagnosisData()

        symptom_map = {
            "怕冷": ("chills_heat", "畏寒"),
            "怕热": ("chills_heat", "怕热"),
            "乏力": ("mental_state", "疲劳"),
            "失眠": ("sleep", "失眠"),
            "便秘": ("urination", "便秘"),
            "腹泻": ("urination", "溏薄"),
            "口苦": ("body_odor", "口苦"),
            "痰多": ("voice", "痰多"),
            "情绪低落": ("mental_state", "抑郁")
        }

        for symptom in symptoms:
            if symptom in symptom_map:
                key, value = symptom_map[symptom]
                if hasattr(data, key):
                    setattr(data, key, value)

        return data

    def _simple_assessment(self, patient_id: str, symptoms: List[str]) -> Any:
        """简单的体质评估（备用方法）"""
        class SimpleAssessment:
            def __init__(self):
                self.primary_constitution = ConstitutionType.BALANCED
                self.acupoint_recommendations = ["足三里", "关元", "气海"]

        return SimpleAssessment()

    def _get_constitution_details(self, constitution_type: ConstitutionType) -> Dict[str, Any]:
        """获取体质详细信息"""
        return self.constitution_knowledge.get(constitution_type, {})

    def _analyze_symptoms(self, symptoms: List[str]) -> Dict[str, Any]:
        """分析症状"""
        analysis = {
            "total_symptoms": len(symptoms),
            "symptom_categories": {},
            "severity": "轻微" if len(symptoms) < 3 else "中等" if len(symptoms) < 6 else "较重"
        }

        # 简单分类
        for symptom in symptoms:
            if symptom in ["怕冷", "怕热"]:
                cat = "寒热"
            elif symptom in ["便秘", "腹泻", "食欲不振"]:
                cat = "消化系统"
            elif symptom in ["失眠", "情绪低落"]:
                cat = "精神情志"
            else:
                cat = "其他"

            analysis["symptom_categories"][cat] = analysis["symptom_categories"].get(cat, []) + [symptom]

        return analysis

    def _identify_health_risks(self, symptoms: List[str]) -> List[str]:
        """识别健康风险"""
        risks = []
        if len(symptoms) > 5:
            risks.append("需要关注整体健康状况")
        if "失眠" in symptoms and "情绪低落" in symptoms:
            risks.append("注意心理健康")
        if "便秘" in symptoms or "腹泻" in symptoms:
            risks.append("关注消化系统健康")
        if "怕冷" in symptoms and "乏力" in symptoms:
            risks.append("可能存在体质虚弱")
        return risks

    def _get_massage_recommendations(self, constitution_type: ConstitutionType) -> Dict[str, Any]:
        """获取按摩建议"""
        recommendations = {
            ConstitutionType.BALANCED: {
                "techniques": ["平补平泄", "揉按", "推拿"],
                "frequency": "每周1-2次",
                "duration": "30-45分钟",
                "focus_areas": ["全身放松", "经络疏通"]
            },
            ConstitutionType.YANG_DEFICIENCY: {
                "techniques": ["补法", "揉按", "温灸"],
                "frequency": "每周2-3次",
                "duration": "40-60分钟",
                "focus_areas": ["背部", "腰部", "腹部"]
            },
            ConstitutionType.YIN_DEFICIENCY: {
                "techniques": ["轻摩", "揉按", "平补平泄"],
                "frequency": "每周1-2次",
                "duration": "30-45分钟",
                "focus_areas": ["头部", "足部", "肾经"]
            },
            ConstitutionType.PHLEGM_DAMP: {
                "techniques": ["泄法", "揉按", "推拿"],
                "frequency": "每周2-3次",
                "duration": "45-60分钟",
                "focus_areas": ["脾胃区", "腹部", "四肢"]
            },
            ConstitutionType.DAMP_HEAT: {
                "techniques": ["泄法", "轻揉", "叩击"],
                "frequency": "每周2次",
                "duration": "30-45分钟",
                "focus_areas": ["肝胆区", "背部", "下肢"]
            },
            ConstitutionType.QI_DEFICIENCY: {
                "techniques": ["补法", "轻揉", "点按"],
                "frequency": "每周2-3次",
                "duration": "40-50分钟",
                "focus_areas": ["脾胃区", "气海关元", "背部"]
            },
            ConstitutionType.BLOOD_STASIS: {
                "techniques": ["泄法", "推拿", "揉按"],
                "frequency": "每周2-3次",
                "duration": "45-60分钟",
                "focus_areas": ["肝经", "血海", "膈俞"]
            },
            ConstitutionType.QI_STAGNATION: {
                "techniques": ["揉按", "推拿", "平补平泄"],
                "frequency": "每周2次",
                "duration": "40-50分钟",
                "focus_areas": ["肝经", "太冲", "膻中", "胁肋部"]
            }
        }
        return recommendations.get(constitution_type, recommendations[ConstitutionType.BALANCED])

    def _get_dietary_recommendations(self, constitution_type: ConstitutionType) -> Dict[str, Any]:
        """获取饮食建议"""
        knowledge = self.constitution_knowledge.get(constitution_type, {})
        return {
            "recommended_foods": knowledge.get("dietary_recommendations", []),
            "advice": knowledge.get("lifestyle_advice", [])[:2]
        }

    def _get_lifestyle_recommendations(self, constitution_type: ConstitutionType) -> List[str]:
        """获取生活方式建议"""
        knowledge = self.constitution_knowledge.get(constitution_type, {})
        return knowledge.get("lifestyle_advice", [])


# === 机械按摩增强模块 ===

@dataclass
class MassageProgramStep:
    """按摩程序步骤"""
    step_number: int
    technique: str
    body_part: str
    acupoints: List[str]
    duration: int  # 秒
    pressure_level: float  # 0.0-1.0
    speed: float  # 0.0-1.0
    description: str


@dataclass
class MassageProgram:
    """完整的按摩程序"""
    program_id: str
    name: str
    description: str
    constitution_type: ConstitutionType
    steps: List[MassageProgramStep]
    total_duration: int
    estimated_calories: float
    difficulty_level: int  # 1-5


class MechanicalMassageSystem:
    """机械按摩系统 - 支持多种按摩机器人"""

    def __init__(self):
        self.program_library = self._initialize_program_library()
        self.current_program = None
        self.is_running = False
        self.robot_status = {
            "connected": False,
            "pressure": 0.0,
            "position": "home",
            "battery": 100.0
        }

    def _initialize_program_library(self) -> Dict[ConstitutionType, List[MassageProgram]]:
        """初始化按摩程序库"""
        library = {}

        # 平和质按摩程序
        library[ConstitutionType.BALANCED] = [
            MassageProgram(
                program_id="BALANCED_01",
                name="全身放松按摩",
                description="适合平和体质的全身放松按摩，促进气血循环",
                constitution_type=ConstitutionType.BALANCED,
                steps=[
                    MassageProgramStep(1, "抚摸", "头部", ["百会", "太阳"], 180, 0.3, 0.5, "轻柔放松头部"),
                    MassageProgramStep(2, "揉按", "颈部", ["风池"], 180, 0.5, 0.4, "缓解颈部紧张"),
                    MassageProgramStep(3, "揉捏", "肩部", ["肩井"], 240, 0.6, 0.5, "放松肩颈肌肉"),
                    MassageProgramStep(4, "滚法", "背部", ["肺俞", "心俞"], 300, 0.6, 0.4, "疏通背部经络"),
                    MassageProgramStep(5, "揉按", "腹部", ["关元", "气海"], 240, 0.5, 0.4, "调理腹部气血"),
                    MassageProgramStep(6, "点按", "腿部", ["足三里", "三阴交"], 180, 0.5, 0.6, "保健强壮身体"),
                    MassageProgramStep(7, "抚摸", "足部", ["涌泉"], 120, 0.4, 0.5, "结束放松")
                ],
                total_duration=1440,
                estimated_calories=150,
                difficulty_level=2
            )
        ]

        # 阳虚质按摩程序
        library[ConstitutionType.YANG_DEFICIENCY] = [
            MassageProgram(
                program_id="YANG_DEF_01",
                name="温阳补气按摩",
                description="针对阳虚体质的温补按摩，提升阳气",
                constitution_type=ConstitutionType.YANG_DEFICIENCY,
                steps=[
                    MassageProgramStep(1, "补法", "背部", ["肾俞", "命门"], 300, 0.7, 0.3, "温补肾阳"),
                    MassageProgramStep(2, "揉按", "腰部", ["腰阳关"], 240, 0.6, 0.4, "温暖腰府"),
                    MassageProgramStep(3, "补法", "腹部", ["关元", "气海"], 300, 0.5, 0.4, "温补元气"),
                    MassageProgramStep(4, "揉按", "腿部", ["足三里", "阳陵泉"], 240, 0.6, 0.5, "强壮下肢"),
                    MassageProgramStep(5, "点按", "足部", ["涌泉", "太溪"], 180, 0.5, 0.6, "引火归元")
                ],
                total_duration=1260,
                estimated_calories=180,
                difficulty_level=3
            )
        ]

        # 阴虚质按摩程序
        library[ConstitutionType.YIN_DEFICIENCY] = [
            MassageProgram(
                program_id="YIN_DEF_01",
                name="滋阴润燥按摩",
                description="针对阴虚体质的滋阴按摩，濡养身体",
                constitution_type=ConstitutionType.YIN_DEFICIENCY,
                steps=[
                    MassageProgramStep(1, "轻摩", "头部", ["百会", "印堂"], 180, 0.2, 0.5, "安神定志"),
                    MassageProgramStep(2, "揉按", "面部", ["太阳", "四白"], 180, 0.3, 0.4, "养颜护肤"),
                    MassageProgramStep(3, "平补平泄", "胸部", ["膻中"], 180, 0.4, 0.4, "宽胸理气"),
                    MassageProgramStep(4, "揉按", "腹部", ["中脘", "天枢"], 240, 0.4, 0.4, "调理脾胃"),
                    MassageProgramStep(5, "点按", "腿部", ["三阴交", "太溪"], 240, 0.5, 0.5, "滋补肝肾"),
                    MassageProgramStep(6, "揉按", "足部", ["涌泉"], 180, 0.4, 0.5, "滋阴降火")
                ],
                total_duration=1200,
                estimated_calories=120,
                difficulty_level=2
            )
        ]

        # 痰湿质按摩程序
        library[ConstitutionType.PHLEGM_DAMP] = [
            MassageProgram(
                program_id="PHLEGM_DAMP_01",
                name="化痰利湿按摩",
                description="针对痰湿体质的排浊按摩，健脾利湿",
                constitution_type=ConstitutionType.PHLEGM_DAMP,
                steps=[
                    MassageProgramStep(1, "泄法", "背部", ["脾俞", "胃俞"], 300, 0.7, 0.4, "健脾化湿"),
                    MassageProgramStep(2, "推拿", "腹部", ["中脘", "天枢", "大横"], 360, 0.6, 0.5, "消脂减腹"),
                    MassageProgramStep(3, "揉捏", "四肢", ["曲池", "丰隆"], 300, 0.6, 0.5, "化痰通络"),
                    MassageProgramStep(4, "叩击", "背部", ["肺俞", "膏肓"], 180, 0.5, 0.6, "宣肺化痰"),
                    MassageProgramStep(5, "点按", "腿部", ["足三里", "阴陵泉"], 240, 0.6, 0.5, "利湿消肿")
                ],
                total_duration=1380,
                estimated_calories=200,
                difficulty_level=3
            )
        ]

        # 气虚质按摩程序
        library[ConstitutionType.QI_DEFICIENCY] = [
            MassageProgram(
                program_id="QI_DEF_01",
                name="益气健脾按摩",
                description="针对气虚体质的补气按摩，增强体质",
                constitution_type=ConstitutionType.QI_DEFICIENCY,
                steps=[
                    MassageProgramStep(1, "补法", "背部", ["脾俞", "胃俞", "气海俞"], 300, 0.6, 0.3, "益气健脾"),
                    MassageProgramStep(2, "揉按", "腹部", ["中脘", "气海", "关元"], 360, 0.5, 0.4, "补益元气"),
                    MassageProgramStep(3, "点按", "上肢", ["合谷", "内关"], 180, 0.5, 0.5, "调理气血"),
                    MassageProgramStep(4, "揉按", "腿部", ["足三里", "三阴交"], 240, 0.5, 0.5, "强壮身体"),
                    MassageProgramStep(5, "轻摩", "全身", [], 180, 0.3, 0.4, "放松结束")
                ],
                total_duration=1260,
                estimated_calories=160,
                difficulty_level=2
            )
        ]

        # 血瘀质按摩程序
        library[ConstitutionType.BLOOD_STASIS] = [
            MassageProgram(
                program_id="BLOOD_STASIS_01",
                name="活血化瘀按摩",
                description="针对血瘀体质的通络按摩，促进血液循环",
                constitution_type=ConstitutionType.BLOOD_STASIS,
                steps=[
                    MassageProgramStep(1, "泄法", "背部", ["膈俞", "肝俞"], 300, 0.7, 0.4, "活血化瘀"),
                    MassageProgramStep(2, "推拿", "胁肋部", ["期门", "章门"], 240, 0.6, 0.5, "疏肝理气"),
                    MassageProgramStep(3, "揉按", "腹部", ["关元", "气海"], 240, 0.5, 0.4, "调理气机"),
                    MassageProgramStep(4, "点按", "腿部", ["血海", "三阴交"], 240, 0.6, 0.5, "活血通络"),
                    MassageProgramStep(5, "揉按", "足部", ["太冲", "行间"], 180, 0.5, 0.6, "理气活血")
                ],
                total_duration=1200,
                estimated_calories=180,
                difficulty_level=3
            )
        ]

        # 气郁质按摩程序
        library[ConstitutionType.QI_STAGNATION] = [
            MassageProgram(
                program_id="QI_STAGNATION_01",
                name="疏肝理气按摩",
                description="针对气郁体质的解郁按摩，调畅情志",
                constitution_type=ConstitutionType.QI_STAGNATION,
                steps=[
                    MassageProgramStep(1, "轻摩", "头部", ["百会", "印堂", "太阳"], 240, 0.3, 0.5, "安神醒脑"),
                    MassageProgramStep(2, "揉按", "胸部", ["膻中", "乳根"], 240, 0.4, 0.4, "宽胸理气"),
                    MassageProgramStep(3, "推拿", "胁肋部", ["期门", "章门"], 240, 0.5, 0.5, "疏肝解郁"),
                    MassageProgramStep(4, "点按", "四肢", ["内关", "太冲", "阳陵泉"], 300, 0.5, 0.5, "理气通络"),
                    MassageProgramStep(5, "轻揉", "背部", ["肝俞", "胆俞"], 180, 0.5, 0.4, "调理肝胆")
                ],
                total_duration=1200,
                estimated_calories=140,
                difficulty_level=2
            )
        ]

        # 为其他体质添加默认程序
        for const_type in ConstitutionType:
            if const_type not in library:
                library[const_type] = library[ConstitutionType.BALANCED]

        return library

    def get_program_for_constitution(self, constitution_type: ConstitutionType) -> MassageProgram:
        """获取适合体质的按摩程序"""
        programs = self.program_library.get(constitution_type, [])
        return programs[0] if programs else self.program_library[ConstitutionType.BALANCED][0]

    def create_custom_program(self, diagnosis_result: Dict[str, Any]) -> MassageProgram:
        """根据诊断结果创建自定义按摩程序"""
        const_type_str = diagnosis_result.get("primary_constitution", "平和质")
        try:
            const_type = ConstitutionType(const_type_str)
        except ValueError:
            const_type = ConstitutionType.BALANCED

        base_program = self.get_program_for_constitution(const_type)

        # 根据症状调整程序
        symptoms = diagnosis_result.get("symptoms_analysis", {}).get("symptom_categories", {})
        adjusted_steps = []

        for step in base_program.steps:
            adjusted_step = MassageProgramStep(
                step_number=step.step_number,
                technique=step.technique,
                body_part=step.body_part,
                acupoints=step.acupoints.copy(),
                duration=step.duration,
                pressure_level=step.pressure_level,
                speed=step.speed,
                description=step.description
            )
            adjusted_steps.append(adjusted_step)

        # 生成自定义程序
        custom_program = MassageProgram(
            program_id=f"CUSTOM_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            name=f"个性化按摩方案 - {const_type_str}",
            description=f"根据个人体质定制的按摩方案",
            constitution_type=const_type,
            steps=adjusted_steps,
            total_duration=sum(step.duration for step in adjusted_steps),
            estimated_calories=base_program.estimated_calories,
            difficulty_level=base_program.difficulty_level
        )

        return custom_program

    def execute_program(self, program: MassageProgram, callback: Optional[callable] = None) -> Dict[str, Any]:
        """执行按摩程序"""
        self.current_program = program
        self.is_running = True

        result = {
            "program_id": program.program_id,
            "start_time": datetime.now().isoformat(),
            "steps_completed": 0,
            "total_steps": len(program.steps),
            "status": "in_progress",
            "log": []
        }

        try:
            for i, step in enumerate(program.steps):
                step_log = f"执行步骤 {step.step_number}: {step.description}"
                result["log"].append(step_log)

                if callback:
                    callback({
                        "step": i + 1,
                        "total_steps": len(program.steps),
                        "current_step": step,
                        "progress": (i + 1) / len(program.steps) * 100
                    })

                # 模拟执行时间
                time.sleep(min(step.duration / 60, 2))  # 加速演示

                result["steps_completed"] = i + 1
                self.robot_status["pressure"] = step.pressure_level

            result["status"] = "completed"
            result["end_time"] = datetime.now().isoformat()
            result["success"] = True

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)
            result["success"] = False

        finally:
            self.is_running = False
            self.robot_status["pressure"] = 0.0

        return result

    def get_program_preview(self, program: MassageProgram) -> Dict[str, Any]:
        """获取程序预览"""
        return {
            "program_name": program.name,
            "description": program.description,
            "total_duration": f"{program.total_duration // 60}分钟",
            "steps_count": len(program.steps),
            "difficulty": "★" * program.difficulty_level,
            "estimated_calories": program.estimated_calories,
            "steps": [
                {
                    "step": s.step_number,
                    "technique": s.technique,
                    "body_part": s.body_part,
                    "duration": f"{s.duration}秒"
                }
                for s in program.steps
            ]
        }


# === 诊断按摩集成系统 ===

class TCMMassageIntegratedSystem:
    """中医诊断按摩集成系统"""

    def __init__(self):
        self.diagnosis_system = TCMDiagnosisEnhanced()
        self.massage_system = MechanicalMassageSystem()
        self.patient_history = {}

    def perform_complete_health_assessment(self, patient_id: str, symptoms: List[str],
                                          additional_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """执行完整的健康评估"""
        print(f"🔍 开始为患者 {patient_id} 进行健康评估...")

        # 1. 中医诊断
        diagnosis_result = self.diagnosis_system.perform_comprehensive_diagnosis(
            patient_id, symptoms, additional_data
        )

        print(f"✅ 诊断完成 - 体质类型: {diagnosis_result['primary_constitution']}")

        # 2. 生成按摩程序
        massage_program = self.massage_system.create_custom_program(diagnosis_result)
        program_preview = self.massage_system.get_program_preview(massage_program)

        print(f"✅ 生成个性化按摩方案: {massage_program.name}")

        # 3. 整合结果
        complete_result = {
            "patient_id": patient_id,
            "assessment_time": datetime.now().isoformat(),
            "diagnosis": diagnosis_result,
            "massage_program": program_preview,
            "program_object": massage_program,
            "recommendations": {
                "immediate": "建议立即进行一次按摩疗程",
                "follow_up": "建议每周按此方案进行1-2次按摩",
                "duration": "建议连续进行4-6周，然后重新评估体质"
            }
        }

        # 保存历史
        self.patient_history[patient_id] = self.patient_history.get(patient_id, []) + [complete_result]

        return complete_result

    def execute_massage_for_patient(self, patient_id: str, callback: Optional[callable] = None) -> Dict[str, Any]:
        """为患者执行按摩"""
        if patient_id not in self.patient_history or not self.patient_history[patient_id]:
            return {"error": "没有找到该患者的评估记录，请先进行健康评估"}

        latest_assessment = self.patient_history[patient_id][-1]
        program = latest_assessment.get("program_object")

        if not program:
            return {"error": "没有找到按摩程序"}

        print(f"🤖 开始为患者 {patient_id} 执行按摩: {program.name}")

        result = self.massage_system.execute_program(program, callback)

        print(f"✅ 按摩完成!")
        return result

    def get_patient_history(self, patient_id: str) -> List[Dict[str, Any]]:
        """获取患者历史记录"""
        return self.patient_history.get(patient_id, [])

    def generate_report(self, patient_id: str) -> str:
        """生成健康报告"""
        history = self.get_patient_history(patient_id)
        if not history:
            return "没有历史记录"

        latest = history[-1]
        diagnosis = latest["diagnosis"]

        report = f"""
════════════════════════════════════════════════════════════════
                      中医诊断按摩系统报告
════════════════════════════════════════════════════════════════

患者ID: {patient_id}
评估时间: {latest['assessment_time']}

【诊断结果】
体质类型: {diagnosis['primary_constitution']}
体质描述: {diagnosis['constitution_details'].get('description', '')}

【症状分析】
- 主要症状: {', '.join(history[0].get('symptoms', [])) if history else '无'}
- 健康风险: {', '.join(diagnosis.get('health_risks', []))}

【按摩方案】
- 方案名称: {latest['massage_program']['program_name']}
- 总时长: {latest['massage_program']['total_duration']}
- 难度: {latest['massage_program']['difficulty']}

【详细建议】
按摩建议:
- 手法: {', '.join(diagnosis['recommendations']['massage'].get('techniques', []))}
- 频率: {diagnosis['recommendations']['massage'].get('frequency', '')}
- 重点部位: {', '.join(diagnosis['recommendations']['massage'].get('focus_areas', []))}

饮食建议:
- 推荐食物: {', '.join(diagnosis['recommendations']['dietary'].get('recommended_foods', []))}

生活方式:
- {chr(10)}- '.join(diagnosis['recommendations']['lifestyle'])}

推荐穴位: {', '.join(diagnosis['recommendations'].get('acupoints', []))}

════════════════════════════════════════════════════════════════
        """
        return report


# === 演示模块 ===

def run_integrated_demo():
    """运行集成系统演示"""
    print("=" * 70)
    print("           中医诊断按摩集成系统 - 演示程序")
    print("=" * 70)
    print()

    # 创建集成系统
    system = TCMMassageIntegratedSystem()

    # 模拟患者数据
    patients = [
        {
            "id": "patient_001",
            "name": "张三",
            "symptoms": ["怕冷", "乏力", "食欲不振"],
            "description": "常年怕冷，手脚冰凉，容易疲劳"
        },
        {
            "id": "patient_002",
            "name": "李四",
            "symptoms": ["怕热", "失眠", "便秘", "皮肤干燥"],
            "description": "经常感觉燥热，睡眠不好"
        },
        {
            "id": "patient_003",
            "name": "王五",
            "symptoms": ["肥胖", "痰多", "口苦"],
            "description": "体型偏胖，经常感觉身体沉重"
        }
    ]

    # 为每个患者进行评估
    for patient in patients:
        print(f"\n{'─' * 70}")
        print(f"👤 患者: {patient['name']} (ID: {patient['id']})")
        print(f"📝 描述: {patient['description']}")
        print(f"🏥 症状: {', '.join(patient['symptoms'])}")
        print(f"{'─' * 70}")

        # 执行评估
        result = system.perform_complete_health_assessment(
            patient["id"],
            patient["symptoms"]
        )

        # 显示诊断结果
        diagnosis = result["diagnosis"]
        print(f"\n🔬 诊断结果:")
        print(f"   • 体质类型: {diagnosis['primary_constitution']}")
        print(f"   • 体质描述: {diagnosis['constitution_details'].get('description', '')}")

        # 显示按摩方案
        program = result["massage_program"]
        print(f"\n💆 按摩方案: {program['program_name']}")
        print(f"   • 时长: {program['total_duration']}")
        print(f"   • 步骤: {program['steps_count']}步")
        print(f"   • 难度: {program['difficulty']}")

        # 显示推荐
        recs = diagnosis["recommendations"]
        print(f"\n📋 推荐按摩手法: {', '.join(recs['massage'].get('techniques', []))}")
        print(f"🥗 推荐食物: {', '.join(recs['dietary'].get('recommended_food', []))}")

    # 为第一个患者执行按摩演示
    print(f"\n{'=' * 70}")
    print("🤖 按摩执行演示 - 为患者 patient_001 执行按摩")
    print(f"{'=' * 70}")

    def progress_callback(info):
        print(f"   进度: [{info['step']}/{info['total_steps']}] {info['progress']:.1f}% - {info['current_step'].description}")

    massage_result = system.execute_massage_for_patient("patient_001", progress_callback)

    if massage_result.get("success"):
        print(f"\n✅ 按摩执行成功!")
        print(f"   完成步骤: {massage_result['steps_completed']}/{massage_result['total_steps']}")

    # 生成报告
    print(f"\n{'=' * 70}")
    print("📄 生成健康报告 - patient_001")
    print(f"{'=' * 70}")
    report = system.generate_report("patient_001")
    print(report)

    print(f"\n{'=' * 70}")
    print("           演示完成!")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    run_integrated_demo()
