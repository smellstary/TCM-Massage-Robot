#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
体质评估和按摩方案生成模块
"""

from enum import Enum
from typing import Dict, List, Any

class ConstitutionType(Enum):
    """体质类型"""
    BALANCED = "平和质"
    QI_DEFICIENCY = "气虚质"
    YANG_DEFICIENCY = "阳虚质"
    YIN_DEFICIENCY = "阴虚质"
    PHLEGM_DAMP = "痰湿质"
    DAMP_HEAT = "湿热质"
    BLOOD_STASIS = "血瘀质"
    QI_STAGNATION = "气郁质"
    SPECIAL_CONDITION = "特禀质"

class MassageStrategy:
    """按摩策略"""
    def __init__(self, acupoints: List[str], techniques: List[str], intensity: str, duration_factor: float, focus: str):
        self.acupoints = acupoints  # 推荐穴位
        self.techniques = techniques  # 推荐手法
        self.intensity = intensity  # 力度级别
        self.duration_factor = duration_factor  # 时长调整因子
        self.focus = focus  # 侧重方向

# 体质对应按摩策略配置
CONSTITUTION_STRATEGIES = {
    ConstitutionType.BALANCED: MassageStrategy(
        acupoints=["百会", "风池", "肩井", "足三里", "三阴交"],
        techniques=["按压法", "揉捏法", "推拿法"],
        intensity="中等",
        duration_factor=1.0,
        focus="整体调理"
    ),
    ConstitutionType.QI_DEFICIENCY: MassageStrategy(
        acupoints=["足三里", "气海", "关元", "中脘", "脾俞"],
        techniques=["轻揉法", "按压法", "推拿法"],
        intensity="轻柔",
        duration_factor=1.2,
        focus="舒缓补气"
    ),
    ConstitutionType.YANG_DEFICIENCY: MassageStrategy(
        acupoints=["关元", "命门", "肾俞", "足三里", "神阙"],
        techniques=["按压法", "滚压法", "温揉法"],
        intensity="温和",
        duration_factor=1.1,
        focus="温补阳气"
    ),
    ConstitutionType.YIN_DEFICIENCY: MassageStrategy(
        acupoints=["三阴交", "太溪", "涌泉", "肝俞", "肾俞"],
        techniques=["轻揉法", "点揉法", "按压法"],
        intensity="轻柔",
        duration_factor=1.0,
        focus="滋阴润燥"
    ),
    ConstitutionType.PHLEGM_DAMP: MassageStrategy(
        acupoints=["丰隆", "阴陵泉", "足三里", "中脘", "脾俞"],
        techniques=["揉捏法", "推拿法", "按压法"],
        intensity="中等",
        duration_factor=1.0,
        focus="祛湿化痰"
    ),
    ConstitutionType.DAMP_HEAT: MassageStrategy(
        acupoints=["曲池", "合谷", "阴陵泉", "足三里", "内庭"],
        techniques=["按压法", "推拿法", "点揉法"],
        intensity="中等",
        duration_factor=0.9,
        focus="清热利湿"
    ),
    ConstitutionType.BLOOD_STASIS: MassageStrategy(
        acupoints=["血海", "膈俞", "三阴交", "足三里", "太冲"],
        techniques=["按压法", "点揉法", "推拿法"],
        intensity="适中",
        duration_factor=1.0,
        focus="活血化瘀"
    ),
    ConstitutionType.QI_STAGNATION: MassageStrategy(
        acupoints=["太冲", "膻中", "内关", "肝俞", "足三里"],
        techniques=["揉法", "点揉法", "推拿法"],
        intensity="中等",
        duration_factor=1.0,
        focus="疏肝理气"
    ),
    ConstitutionType.SPECIAL_CONDITION: MassageStrategy(
        acupoints=["足三里", "关元", "中脘", "三阴交", "合谷"],
        techniques=["轻揉法", "按压法", "点揉法"],
        intensity="轻柔",
        duration_factor=0.8,
        focus="温和调理"
    )
}

class AITCMAdvisor:
    """AI中医顾问"""
    
    def __init__(self):
        self.scene_advice = {
            # 按摩前建议
            "before": {
                "头部": [
                    "头部按摩前建议: 请保持放松的坐姿，深呼吸几次",
                    "头部按摩前建议: 避免饭后立即进行头部按摩",
                    "头部按摩前建议: 移除头部的发饰和眼镜"
                ],
                "肩颈": [
                    "肩颈按摩前建议: 调整坐姿，保持背部挺直",
                    "肩颈按摩前建议: 避免穿着过紧的衣物",
                    "肩颈按摩前建议: 可以先进行简单的颈部拉伸"
                ],
                "背部": [
                    "背部按摩前建议: 保持放松的坐姿或俯卧姿势",
                    "背部按摩前建议: 避免空腹或过饱状态",
                    "背部按摩前建议: 穿着宽松舒适的衣物"
                ],
                "腿部": [
                    "腿部按摩前建议: 请将腿部放松，避免紧张",
                    "腿部按摩前建议: 可以先浸泡双脚10分钟",
                    "腿部按摩前建议: 避免腿部有伤口或肿胀时按摩"
                ]
            },
            # 按摩中建议
            "during": {
                "百会": "正在按摩百会穴，该穴位可醒脑开窍、安神定志",
                "风池": "正在按摩风池穴，该穴位可疏风清热、明目开窍",
                "肩井": "正在按摩肩井穴，该穴位可疏经通络、理气止痛",
                "足三里": "正在按摩足三里，该穴位可健脾养胃、补气养血",
                "三阴交": "正在按摩三阴交，该穴位可滋阴润燥、调和气血",
                "关元": "正在按摩关元穴，该穴位可温补阳气、固本培元",
                "命门": "正在按摩命门穴，该穴位可补肾壮阳、强筋健骨",
                "气海": "正在按摩气海穴，该穴位可补气健脾、益肾固精"
            },
            # 按摩后建议
            "after": {
                "头部": [
                    "头部按摩后建议: 按摩后休息5-10分钟再活动",
                    "头部按摩后建议: 避免立即洗头或吹冷风",
                    "头部按摩后建议: 可饮用一杯温水补充水分"
                ],
                "肩颈": [
                    "肩颈按摩后建议: 按摩后避免长时间低头",
                    "肩颈按摩后建议: 注意肩颈部保暖",
                    "肩颈按摩后建议: 可进行简单的颈部活动"
                ],
                "背部": [
                    "背部按摩后建议: 避免立即洗澡或吹冷风",
                    "背部按摩后建议: 可饮用一杯温热水",
                    "背部按摩后建议: 注意背部保暖"
                ],
                "腿部": [
                    "腿部按摩后建议: 避免立即剧烈运动",
                    "腿部按摩后建议: 可抬高腿部休息一会儿",
                    "腿部按摩后建议: 注意腿部保暖"
                ]
            }
        }
    
    def get_before_massage_advice(self, part):
        """获取按摩前建议"""
        return self.scene_advice["before"].get(part, ["请保持放松，准备接受按摩"])
    
    def get_during_massage_advice(self, acupoint):
        """获取按摩中穴位解读"""
        return self.scene_advice["during"].get(acupoint, f"正在按摩{acupoint}穴，该穴位具有调理作用")
    
    def get_after_massage_advice(self, part):
        """获取按摩后建议"""
        return self.scene_advice["after"].get(part, ["按摩完成，请休息片刻"])
    
    def get_health_tea_recommendation(self, constitution_type):
        """根据体质推荐养生茶"""
        tea_recommendations = {
            ConstitutionType.BALANCED: "推荐饮用清淡的绿茶或菊花茶，保持整体平衡",
            ConstitutionType.QI_DEFICIENCY: "推荐饮用黄芪茶或党参茶，补气健脾",
            ConstitutionType.YANG_DEFICIENCY: "推荐饮用肉桂茶或生姜茶，温补阳气",
            ConstitutionType.YIN_DEFICIENCY: "推荐饮用枸杞茶或麦冬茶，滋阴润燥",
            ConstitutionType.PHLEGM_DAMP: "推荐饮用陈皮茶或薏米茶，祛湿化痰",
            ConstitutionType.DAMP_HEAT: "推荐饮用荷叶茶或冬瓜茶，清热利湿",
            ConstitutionType.BLOOD_STASIS: "推荐饮用玫瑰花茶或当归茶，活血化瘀",
            ConstitutionType.QI_STAGNATION: "推荐饮用茉莉花茶或薄荷茶，疏肝理气",
            ConstitutionType.SPECIAL_CONDITION: "推荐饮用温和的花茶，避免刺激性饮品"
        }
        return tea_recommendations.get(constitution_type, "推荐饮用温和的饮品")

class MassagePlanGenerator:
    """按摩方案生成器"""
    
    def __init__(self):
        self.ai_advisor = AITCMAdvisor()
    
    def generate_massage_plan(self, constitution_type: ConstitutionType, duration: int = 10) -> Dict[str, Any]:
        """根据体质生成按摩方案"""
        strategy = CONSTITUTION_STRATEGIES[constitution_type]
        
        # 计算实际按摩时长
        actual_duration = duration * strategy.duration_factor
        
        # 生成按摩动作序列
        actions = []
        for i, acupoint in enumerate(strategy.acupoints):
            action = {
                "acupoint": acupoint,
                "technique": strategy.techniques[i % len(strategy.techniques)],
                "duration": actual_duration / len(strategy.acupoints),
                "intensity": strategy.intensity,
                "focus": strategy.focus
            }
            actions.append(action)
        
        # 生成完整的按摩方案
        plan = {
            "constitution_type": constitution_type.value,
            "intensity": strategy.intensity,
            "total_duration": actual_duration,
            "focus": strategy.focus,
            "recommended_acupoints": strategy.acupoints,
            "recommended_techniques": strategy.techniques,
            "actions": actions,
            "health_advice": {
                "before": self.ai_advisor.get_before_massage_advice("整体"),
                "after": self.ai_advisor.get_after_massage_advice("整体"),
                "tea_recommendation": self.ai_advisor.get_health_tea_recommendation(constitution_type)
            }
        }
        
        return plan
    
    def generate_partial_massage_plan(self, constitution_type: ConstitutionType, part: str, duration: int = 5) -> Dict[str, Any]:
        """根据体质和部位生成局部按摩方案"""
        strategy = CONSTITUTION_STRATEGIES[constitution_type]
        
        # 部位对应的穴位映射
        part_acupoints = {
            "头部": ["百会", "风池", "太阳", "印堂", "天柱"],
            "肩颈": ["肩井", "天宗", "肩髃", "大椎", "曲池"],
            "背部": ["大椎", "肺俞", "心俞", "肝俞", "肾俞"],
            "腿部": ["足三里", "三阴交", "太冲", "涌泉", "血海"]
        }
        
        # 筛选适合该部位的穴位
        available_acupoints = [acupoint for acupoint in part_acupoints[part] if acupoint in strategy.acupoints]
        
        # 如果没有匹配的穴位，使用默认穴位
        if not available_acupoints:
            available_acupoints = part_acupoints[part][:3]
        
        actual_duration = duration * strategy.duration_factor
        
        # 生成按摩动作序列
        actions = []
        for i, acupoint in enumerate(available_acupoints):
            action = {
                "acupoint": acupoint,
                "technique": strategy.techniques[i % len(strategy.techniques)],
                "duration": actual_duration / len(available_acupoints),
                "intensity": strategy.intensity,
                "focus": strategy.focus
            }
            actions.append(action)
        
        # 生成局部按摩方案
        plan = {
            "constitution_type": constitution_type.value,
            "intensity": strategy.intensity,
            "total_duration": actual_duration,
            "focus": strategy.focus,
            "part": part,
            "recommended_acupoints": available_acupoints,
            "recommended_techniques": strategy.techniques,
            "actions": actions,
            "health_advice": {
                "before": self.ai_advisor.get_before_massage_advice(part),
                "during": [self.ai_advisor.get_during_massage_advice(acupoint) for acupoint in available_acupoints],
                "after": self.ai_advisor.get_after_massage_advice(part),
                "tea_recommendation": self.ai_advisor.get_health_tea_recommendation(constitution_type)
            }
        }
        
        return plan

class TongueDiagnosisAI:
    """舌诊AI分析模块"""
    
    def __init__(self):
        self.model_loaded = False
        # 模拟舌诊AI模型加载
        self._load_model()
    
    def _load_model(self):
        """加载舌诊AI模型"""
        # 模拟模型加载过程
        import time
        time.sleep(1)
        self.model_loaded = True
        print("✅ 舌诊AI模型加载完成")
    
    def analyze_tongue_image(self, image_path: str) -> Dict[str, Any]:
        """分析舌诊图像
        
        Args:
            image_path: 舌诊图像路径
            
        Returns:
            舌诊分析结果，包含舌质、舌苔、舌色等信息
        """
        if not self.model_loaded:
            self._load_model()
        
        # 模拟舌诊分析结果
        import random
        
        # 舌质结果
        tongue_substance = random.choice([
            {"type": "淡红舌", "score": random.uniform(0.7, 1.0), "description": "舌质淡红，荣润有神"},
            {"type": "淡白舌", "score": random.uniform(0.7, 1.0), "description": "舌质淡白，气血不足"},
            {"type": "红舌", "score": random.uniform(0.7, 1.0), "description": "舌质偏红，热象明显"},
            {"type": "绛舌", "score": random.uniform(0.7, 1.0), "description": "舌质绛红，热入营血"}
        ])
        
        # 舌苔结果
        tongue_coating = random.choice([
            {"type": "薄白苔", "score": random.uniform(0.7, 1.0), "description": "舌苔薄白，正常表现"},
            {"type": "厚白苔", "score": random.uniform(0.7, 1.0), "description": "舌苔厚白，寒湿内阻"},
            {"type": "黄苔", "score": random.uniform(0.7, 1.0), "description": "舌苔黄腻，湿热内蕴"},
            {"type": "少苔", "score": random.uniform(0.7, 1.0), "description": "舌苔较少，阴虚表现"},
            {"type": "无苔", "score": random.uniform(0.7, 1.0), "description": "舌苔全无，阴虚重症"}
        ])
        
        # 舌形结果
        tongue_shape = random.choice([
            {"type": "正常舌形", "score": random.uniform(0.7, 1.0), "description": "舌形端正，大小适中"},
            {"type": "胖大舌", "score": random.uniform(0.7, 1.0), "description": "舌体胖大，痰湿内阻"},
            {"type": "瘦薄舌", "score": random.uniform(0.7, 1.0), "description": "舌体瘦薄，气血不足"},
            {"type": "齿痕舌", "score": random.uniform(0.7, 1.0), "description": "舌边齿痕，脾虚湿盛"},
            {"type": "裂纹舌", "score": random.uniform(0.7, 1.0), "description": "舌面裂纹，阴虚表现"}
        ])
        
        # 舌诊综合结论
        conclusion = f"舌质：{tongue_substance['type']}，舌苔：{tongue_coating['type']}，舌形：{tongue_shape['type']}"
        
        return {
            "tongue_substance": tongue_substance,
            "tongue_coating": tongue_coating,
            "tongue_shape": tongue_shape,
            "conclusion": conclusion,
            "confidence": random.uniform(0.8, 0.98),
            "timestamp": datetime.now().isoformat()
        }
    
    def get_tongue_constitution_correlation(self, tongue_result: Dict[str, Any]) -> Dict[ConstitutionType, float]:
        """获取舌诊结果与体质类型的相关性
        
        Args:
            tongue_result: 舌诊分析结果
            
        Returns:
            各体质类型的相关得分
        """
        # 基于舌诊结果计算各体质得分
        scores = {}
        base_score = 0.3
        
        tongue_substance_type = tongue_result['tongue_substance']['type']
        tongue_coating_type = tongue_result['tongue_coating']['type']
        tongue_shape_type = tongue_result['tongue_shape']['type']
        
        # 根据舌质调整体质得分
        if tongue_substance_type == "淡白舌":
            scores[ConstitutionType.QI_DEFICIENCY] = base_score + 0.4  # 气虚质加分
            scores[ConstitutionType.YANG_DEFICIENCY] = base_score + 0.3  # 阳虚质加分
        elif tongue_substance_type == "红舌" or tongue_substance_type == "绛舌":
            scores[ConstitutionType.YIN_DEFICIENCY] = base_score + 0.4  # 阴虚质加分
            scores[ConstitutionType.DAMP_HEAT] = base_score + 0.3  # 湿热质加分
        
        # 根据舌苔调整体质得分
        if tongue_coating_type == "厚白苔":
            scores[ConstitutionType.PHLEGM_DAMP] = base_score + 0.4  # 痰湿质加分
            scores[ConstitutionType.YANG_DEFICIENCY] = base_score + 0.2  # 阳虚质加分
        elif tongue_coating_type == "黄苔":
            scores[ConstitutionType.DAMP_HEAT] = base_score + 0.4  # 湿热质加分
        elif tongue_coating_type == "少苔" or tongue_coating_type == "无苔":
            scores[ConstitutionType.YIN_DEFICIENCY] = base_score + 0.4  # 阴虚质加分
        
        # 根据舌形调整体质得分
        if tongue_shape_type == "胖大舌" or tongue_shape_type == "齿痕舌":
            scores[ConstitutionType.PHLEGM_DAMP] = base_score + 0.3  # 痰湿质加分
            scores[ConstitutionType.QI_DEFICIENCY] = base_score + 0.2  # 气虚质加分
        elif tongue_shape_type == "瘦薄舌":
            scores[ConstitutionType.YIN_DEFICIENCY] = base_score + 0.3  # 阴虚质加分
            scores[ConstitutionType.QI_DEFICIENCY] = base_score + 0.2  # 气虚质加分
        elif tongue_shape_type == "裂纹舌":
            scores[ConstitutionType.YIN_DEFICIENCY] = base_score + 0.4  # 阴虚质加分
        
        # 为未设置的体质设置基础分
        for constitution in ConstitutionType:
            if constitution not in scores:
                scores[constitution] = base_score
        
        return scores

# 体质评估模拟函数
def simulate_constitution_assessment(tongue_result: Dict[str, Any] = None) -> Dict[str, Any]:
    """模拟体质评估结果
    
    Args:
        tongue_result: 舌诊分析结果，用于增强体质辨识精度
        
    Returns:
        体质评估结果
    """
    import random
    constitution_types = list(ConstitutionType)
    
    if tongue_result:
        # 使用舌诊结果增强体质辨识
        correlation_scores = TongueDiagnosisAI().get_tongue_constitution_correlation(tongue_result)
        
        # 根据相关性得分选择体质类型
        constitution_type = max(correlation_scores, key=correlation_scores.get)
        score = random.uniform(75, 95)  # 舌诊辅助下得分更高
    else:
        # 随机选择一种体质（传统方式）
        constitution_type = random.choice(constitution_types)
        score = random.uniform(60, 100)
    
    # 生成体质建议
    recommendations = [
        f"您的体质为{constitution_type.value}，建议保持良好的生活习惯",
        f"根据您的体质，建议{CONSTITUTION_STRATEGIES[constitution_type].focus}",
        "建议适量运动，保持充足的睡眠"
    ]
    
    return {
        "constitution_type": constitution_type,
        "score": score,
        "recommendations": recommendations,
        "tongue_result": tongue_result
    }

# 测试代码
if __name__ == "__main__":
    generator = MassagePlanGenerator()
    
    # 测试体质按摩方案生成
    for constitution_type in ConstitutionType:
        plan = generator.generate_massage_plan(constitution_type)
        print(f"\n{constitution_type.value}按摩方案:")
        print(f"  力度: {plan['intensity']}")
        print(f"  时长: {plan['total_duration']:.1f}分钟")
        print(f"  重点: {plan['focus']}")
        print(f"  推荐穴位: {plan['recommended_acupoints']}")
        print(f"  推荐手法: {plan['recommended_techniques']}")
        print(f"  养生茶推荐: {plan['health_advice']['tea_recommendation']}")
