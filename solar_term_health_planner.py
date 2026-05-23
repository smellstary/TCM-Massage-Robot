#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
节气养生智能规划模块

功能：
1. 构建二十四节气与人体生物节律关联模型
2. 开发季节性健康管理预测系统
3. 智能生成"未病先防"个性化方案
4. 中医治未病预警系统
5. 通过长期健康数据挖掘早期亚健康信号
6. 建立中医证候转化概率模型
7. 提供预防性干预方案，降低疾病发生风险
"""

import json
import os
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple, Optional
from enum import Enum
from collections import defaultdict
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# 节气枚举
class SolarTerm(Enum):
    """二十四节气枚举"""
    # 春季
    LICHUN = "立春"
    YUSHUI = "雨水"
    JINGZHE = "惊蛰"
    CHUNFEN = "春分"
    QINGMING = "清明"
    GUYU = "谷雨"
    
    # 夏季
    LIXIA = "立夏"
    XIAOMAN = "小满"
    MANGZHONG = "芒种"
    XIAZHI = "夏至"
    XIAOSHU = "小暑"
    DASHU = "大暑"
    
    # 秋季
    LIQIU = "立秋"
    CHUSHU = "处暑"
    BAILU = "白露"
    QIUFEN = "秋分"
    HANLU = "寒露"
    SHUANGJIANG = "霜降"
    
    # 冬季
    LIDONG = "立冬"
    XIAOXUE = "小雪"
    DAXUE = "大雪"
    DONGZHI = "冬至"
    XIAOHAN = "小寒"
    DAHAN = "大寒"

# 季节枚举
class Season(Enum):
    """季节枚举"""
    SPRING = "春季"
    SUMMER = "夏季"
    AUTUMN = "秋季"
    WINTER = "冬季"

# 体质类型枚举
from constitution_massage import ConstitutionType

# 中医证候枚举
class SyndromeType(Enum):
    """中医证候枚举"""
    QI_DEFICIENCY = "气虚证"
    YANG_DEFICIENCY = "阳虚证"
    YIN_DEFICIENCY = "阴虚证"
    PHLEGM_DAMP = "痰湿证"
    DAMP_HEAT = "湿热证"
    BLOOD_STASIS = "血瘀证"
    QI_STAGNATION = "气郁证"
    COLD_DAMP = "寒湿证"
    HEAT_TOXIN = "热毒证"
    FOOD_STAGNATION = "食滞证"

# 节气养生规划系统
class SolarTermHealthPlanner:
    """节气养生智能规划系统"""
    
    def __init__(self):
        # 节气与季节映射
        self.solar_term_season = {
            # 春季
            SolarTerm.LICHUN: Season.SPRING,
            SolarTerm.YUSHUI: Season.SPRING,
            SolarTerm.JINGZHE: Season.SPRING,
            SolarTerm.CHUNFEN: Season.SPRING,
            SolarTerm.QINGMING: Season.SPRING,
            SolarTerm.GUYU: Season.SPRING,
            
            # 夏季
            SolarTerm.LIXIA: Season.SUMMER,
            SolarTerm.XIAOMAN: Season.SUMMER,
            SolarTerm.MANGZHONG: Season.SUMMER,
            SolarTerm.XIAZHI: Season.SUMMER,
            SolarTerm.XIAOSHU: Season.SUMMER,
            SolarTerm.DASHU: Season.SUMMER,
            
            # 秋季
            SolarTerm.LIQIU: Season.AUTUMN,
            SolarTerm.CHUSHU: Season.AUTUMN,
            SolarTerm.BAILU: Season.AUTUMN,
            SolarTerm.QIUFEN: Season.AUTUMN,
            SolarTerm.HANLU: Season.AUTUMN,
            SolarTerm.SHUANGJIANG: Season.AUTUMN,
            
            # 冬季
            SolarTerm.LIDONG: Season.WINTER,
            SolarTerm.XIAOXUE: Season.WINTER,
            SolarTerm.DAXUE: Season.WINTER,
            SolarTerm.DONGZHI: Season.WINTER,
            SolarTerm.XIAOHAN: Season.WINTER,
            SolarTerm.DAHAN: Season.WINTER
        }
        
        # 节气养生知识图谱
        self.solar_term_health_knowledge = self._init_solar_term_health_knowledge()
        
        # 证候转化概率模型
        self.syndrome_transition_model = self._init_syndrome_transition_model()
        
        # 未病先防模型
        self.preventive_model = None
        self._init_preventive_model()
        
        # 季节性健康管理预测模型
        self.seasonal_prediction_model = None
        self._init_seasonal_prediction_model()
        
        # 长期健康数据存储
        self.long_term_health_data = defaultdict(list)
    
    def _init_solar_term_health_knowledge(self) -> Dict[SolarTerm, Dict[str, Any]]:
        """初始化节气养生知识图谱"""
        knowledge = {
            SolarTerm.LICHUN: {
                "season": Season.SPRING.value,
                "health_focus": "养肝护肝",
                "diet_principle": "宜吃辛甘发散之品，忌酸收",
                "recommended_food": ["春笋", "韭菜", "菠菜", "红枣", "桂圆"],
                "avoid_food": ["生冷", "黏硬", "辛辣刺激"],
                "lifestyle": ["早起晚睡，多运动", "保持心情舒畅", "注意保暖，春捂秋冻"],
                "massage_points": ["太冲", "肝俞", "胆俞"],
                "constitution_adjustment": {
                    "平和质": "保持平衡，适度养生",
                    "气虚质": "补气健脾，适度运动",
                    "阳虚质": "温补阳气，注意保暖",
                    "阴虚质": "滋阴润燥，避免干燥"
                }
            },
            SolarTerm.XIAZHI: {
                "season": Season.SUMMER.value,
                "health_focus": "养心安神",
                "diet_principle": "宜吃清热利湿之品，忌辛辣温燥",
                "recommended_food": ["绿豆", "西瓜", "黄瓜", "西红柿", "薏米"],
                "avoid_food": ["辛辣", "油腻", "煎炸食品"],
                "lifestyle": ["晚睡早起，适当午休", "避免高温时段外出", "保持心情平静"],
                "massage_points": ["内关", "神门", "心俞"],
                "constitution_adjustment": {
                    "平和质": "清热解暑，保持平衡",
                    "气虚质": "补气养阴，避免劳累",
                    "阳虚质": "温补阳气，避免贪凉",
                    "阴虚质": "滋阴清热，保持充足水分"
                }
            },
            SolarTerm.DONGZHI: {
                "season": Season.WINTER.value,
                "health_focus": "养肾藏精",
                "diet_principle": "宜吃温补之品，忌寒凉",
                "recommended_food": ["羊肉", "牛肉", "核桃", "红枣", "桂圆"],
                "avoid_food": ["生冷", "寒凉", "黏硬食品"],
                "lifestyle": ["早睡晚起，保暖防寒", "适度运动，避免大汗", "保持心情平静"],
                "massage_points": ["肾俞", "命门", "涌泉"],
                "constitution_adjustment": {
                    "平和质": "温补为主，保持平衡",
                    "气虚质": "补气养血，注意保暖",
                    "阳虚质": "大补阳气，避免寒冷",
                    "阴虚质": "滋阴补肾，避免干燥"
                }
            },
            SolarTerm.QIUFEN: {
                "season": Season.AUTUMN.value,
                "health_focus": "养肺润燥",
                "diet_principle": "宜吃滋阴润燥之品，忌辛辣干燥",
                "recommended_food": ["梨", "银耳", "百合", "蜂蜜", "芝麻"],
                "avoid_food": ["辛辣", "干燥", "煎炸食品"],
                "lifestyle": ["早睡早起，适度运动", "保持呼吸道湿润", "避免干燥环境"],
                "massage_points": ["肺俞", "太渊", "合谷"],
                "constitution_adjustment": {
                    "平和质": "滋阴润燥，保持平衡",
                    "气虚质": "补气润肺，避免劳累",
                    "阳虚质": "温补阳气，注意保暖",
                    "阴虚质": "滋阴润燥，避免干燥"
                }
            }
            # 其他节气可以继续添加
        }
        
        # 为未定义的节气添加默认值
        for solar_term in SolarTerm:
            if solar_term not in knowledge:
                season = self.solar_term_season[solar_term]
                knowledge[solar_term] = {
                    "season": season.value,
                    "health_focus": f"{season.value}养生",
                    "diet_principle": f"{season.value}饮食原则",
                    "recommended_food": ["时令蔬菜", "水果"],
                    "avoid_food": ["生冷", "辛辣"],
                    "lifestyle": [f"{season.value}生活方式"],
                    "massage_points": ["足三里", "三阴交"],
                    "constitution_adjustment": {
                        "平和质": f"保持{season.value}平衡",
                        "气虚质": f"{season.value}补气",
                        "阳虚质": f"{season.value}温补",
                        "阴虚质": f"{season.value}滋阴"
                    }
                }
        
        return knowledge
    
    def _init_syndrome_transition_model(self) -> Dict[SyndromeType, Dict[SyndromeType, float]]:
        """初始化证候转化概率模型"""
        # 简化的证候转化概率矩阵
        transition = {
            SyndromeType.QI_DEFICIENCY: {
                SyndromeType.QI_DEFICIENCY: 0.7,
                SyndromeType.YANG_DEFICIENCY: 0.2,
                SyndromeType.PHLEGM_DAMP: 0.1
            },
            SyndromeType.YIN_DEFICIENCY: {
                SyndromeType.YIN_DEFICIENCY: 0.6,
                SyndromeType.DAMP_HEAT: 0.2,
                SyndromeType.QI_DEFICIENCY: 0.2
            },
            SyndromeType.PHLEGM_DAMP: {
                SyndromeType.PHLEGM_DAMP: 0.6,
                SyndromeType.DAMP_HEAT: 0.3,
                SyndromeType.YANG_DEFICIENCY: 0.1
            },
            SyndromeType.DAMP_HEAT: {
                SyndromeType.DAMP_HEAT: 0.5,
                SyndromeType.YIN_DEFICIENCY: 0.3,
                SyndromeType.BLOOD_STASIS: 0.2
            },
            SyndromeType.BLOOD_STASIS: {
                SyndromeType.BLOOD_STASIS: 0.6,
                SyndromeType.QI_STAGNATION: 0.3,
                SyndromeType.YIN_DEFICIENCY: 0.1
            }
        }
        
        # 为所有证候添加默认转化概率
        for syndrome in SyndromeType:
            if syndrome not in transition:
                transition[syndrome] = {
                    s: 0.8 if s == syndrome else 0.2/(len(SyndromeType)-1) for s in SyndromeType
                }
        
        return transition
    
    def _init_preventive_model(self):
        """初始化未病先防模型"""
        # 使用随机森林分类器作为示例
        self.preventive_model = RandomForestClassifier(n_estimators=100, random_state=42)
    
    def _init_seasonal_prediction_model(self):
        """初始化季节性健康管理预测模型"""
        # 使用随机森林回归器作为示例
        self.seasonal_prediction_model = RandomForestRegressor(n_estimators=100, random_state=42)
    
    def get_current_solar_term(self) -> SolarTerm:
        """获取当前节气"""
        # 简化的节气计算，实际应使用更精确的算法
        current_month = datetime.now().month
        current_day = datetime.now().day
        
        # 简化的节气映射（每个月两个节气）
        solar_terms = {
            1: [SolarTerm.XIAOHAN, SolarTerm.DAHAN],
            2: [SolarTerm.LICHUN, SolarTerm.YUSHUI],
            3: [SolarTerm.JINGZHE, SolarTerm.CHUNFEN],
            4: [SolarTerm.QINGMING, SolarTerm.GUYU],
            5: [SolarTerm.LIXIA, SolarTerm.XIAOMAN],
            6: [SolarTerm.MANGZHONG, SolarTerm.XIAZHI],
            7: [SolarTerm.XIAOSHU, SolarTerm.DASHU],
            8: [SolarTerm.LIQIU, SolarTerm.CHUSHU],
            9: [SolarTerm.BAILU, SolarTerm.QIUFEN],
            10: [SolarTerm.HANLU, SolarTerm.SHUANGJIANG],
            11: [SolarTerm.LIDONG, SolarTerm.XIAOXUE],
            12: [SolarTerm.DAXUE, SolarTerm.DONGZHI]
        }
        
        # 简单根据日期选择节气（前半月第一个，后半月第二个）
        return solar_terms[current_month][0] if current_day <= 15 else solar_terms[current_month][1]
    
    def get_solar_term_info(self, solar_term: SolarTerm = None) -> Dict[str, Any]:
        """获取节气养生信息"""
        if solar_term is None:
            solar_term = self.get_current_solar_term()
        
        return self.solar_term_health_knowledge[solar_term]
    
    def generate_personalized_preventive_plan(self, user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """生成个性化未病先防方案"""
        current_solar_term = self.get_current_solar_term()
        solar_term_info = self.get_solar_term_info(current_solar_term)
        constitution_type = user_profile.get("constitution_type", "平和质")
        
        # 生成个性化方案
        plan = {
            "user_id": user_profile.get("user_id", "default_user"),
            "timestamp": datetime.now().isoformat(),
            "current_solar_term": current_solar_term.value,
            "season": solar_term_info["season"],
            "constitution_type": constitution_type,
            "health_focus": solar_term_info["health_focus"],
            "diet_recommendations": {
                "principle": solar_term_info["diet_principle"],
                "recommended_food": solar_term_info["recommended_food"],
                "avoid_food": solar_term_info["avoid_food"],
                "personalized_suggestion": solar_term_info["constitution_adjustment"].get(constitution_type, "根据体质调整饮食")
            },
            "lifestyle_recommendations": {
                "daily_schedule": solar_term_info["lifestyle"],
                "exercise": self._get_exercise_recommendation(constitution_type, solar_term_info["season"]),
                "sleep": self._get_sleep_recommendation(solar_term_info["season"]),
                "emotion_management": self._get_emotion_recommendation(solar_term_info["season"])
            },
            "massage_recommendations": {
                "points": solar_term_info["massage_points"],
                "frequency": "每周2-3次",
                "technique": "轻柔按摩"
            },
            "herbal_tea_recommendation": self._get_herbal_tea_recommendation(constitution_type, solar_term_info["season"]),
            "preventive_measures": self._get_preventive_measures(constitution_type, solar_term_info["season"])
        }
        
        return plan
    
    def _get_exercise_recommendation(self, constitution_type: str, season: str) -> str:
        """获取运动建议"""
        recommendations = {
            "平和质": {
                "春季": "适合户外活动，如踏青、放风筝",
                "夏季": "适合清晨或傍晚运动，如散步、太极拳",
                "秋季": "适合登山、慢跑等有氧运动",
                "冬季": "适合室内运动，如瑜伽、太极拳"
            },
            "气虚质": {
                "春季": "适合轻柔运动，如散步、瑜伽",
                "夏季": "避免高温时段运动，适量运动",
                "秋季": "适合温和运动，如散步、太极拳",
                "冬季": "适合室内温和运动，避免大汗"
            },
            "阳虚质": {
                "春季": "适合户外温和运动，如散步",
                "夏季": "避免高温，适量运动",
                "秋季": "适合温和运动，注意保暖",
                "冬季": "适合室内保暖运动，如瑜伽"
            },
            "阴虚质": {
                "春季": "适合轻柔运动，避免干燥",
                "夏季": "避免高温，适量补水",
                "秋季": "适合温和运动，注意润燥",
                "冬季": "适合室内运动，保持湿润"
            }
        }
        
        return recommendations.get(constitution_type, {}).get(season, "根据体质和季节选择适当运动")
    
    def _get_sleep_recommendation(self, season: str) -> str:
        """获取睡眠建议"""
        recommendations = {
            "春季": "早睡早起，保持7-8小时睡眠",
            "夏季": "晚睡早起，适当午休30分钟",
            "秋季": "早睡早起，保持充足睡眠",
            "冬季": "早睡晚起，保持8-9小时睡眠"
        }
        
        return recommendations.get(season, "保持规律作息，充足睡眠")
    
    def _get_emotion_recommendation(self, season: str) -> str:
        """获取情绪管理建议"""
        recommendations = {
            "春季": "保持心情舒畅，避免肝气郁结",
            "夏季": "保持心情平静，避免急躁",
            "秋季": "保持心情愉悦，避免悲秋",
            "冬季": "保持心情平和，避免抑郁"
        }
        
        return recommendations.get(season, "保持良好情绪，避免过度波动")
    
    def _get_herbal_tea_recommendation(self, constitution_type: str, season: str) -> str:
        """获取 herbal tea 建议"""
        recommendations = {
            "平和质": {
                "春季": "菊花茶、茉莉花茶",
                "夏季": "绿豆汤、金银花茶",
                "秋季": "百合茶、银耳汤",
                "冬季": "红枣茶、桂圆茶"
            },
            "气虚质": {
                "春季": "黄芪茶、党参茶",
                "夏季": "西洋参茶、太子参茶",
                "秋季": "玉竹茶、沙参茶",
                "冬季": "当归茶、枸杞茶"
            },
            "阳虚质": {
                "春季": "生姜茶、肉桂茶",
                "夏季": "生姜茶、桂圆茶",
                "秋季": "枸杞茶、核桃茶",
                "冬季": "鹿茸茶、肉桂茶"
            },
            "阴虚质": {
                "春季": "枸杞茶、麦冬茶",
                "夏季": "百合茶、莲子茶",
                "秋季": "银耳汤、梨茶",
                "冬季": "黑芝麻茶、枸杞茶"
            }
        }
        
        return recommendations.get(constitution_type, {}).get(season, "根据体质选择适当茶饮")
    
    def _get_preventive_measures(self, constitution_type: str, season: str) -> List[str]:
        """获取预防性干预措施"""
        measures = {
            "平和质": {
                "春季": ["保持规律作息", "适度运动", "注意保暖"],
                "夏季": ["避免高温", "适量补水", "注意饮食卫生"],
                "秋季": ["注意润燥", "适量运动", "保持心情舒畅"],
                "冬季": ["注意保暖", "适量运动", "保持充足睡眠"]
            },
            "气虚质": {
                "春季": ["避免劳累", "适量运动", "补气健脾"],
                "夏季": ["避免高温", "补气养阴", "注意休息"],
                "秋季": ["补气润肺", "避免干燥", "适量运动"],
                "冬季": ["温补阳气", "注意保暖", "避免劳累"]
            },
            "阳虚质": {
                "春季": ["温补阳气", "注意保暖", "适量运动"],
                "夏季": ["避免贪凉", "温补阳气", "适量运动"],
                "秋季": ["温补阳气", "注意保暖", "适量运动"],
                "冬季": ["大补阳气", "注意保暖", "避免寒冷"]
            },
            "阴虚质": {
                "春季": ["滋阴润燥", "避免干燥", "适量运动"],
                "夏季": ["滋阴清热", "适量补水", "避免高温"],
                "秋季": ["滋阴润燥", "避免干燥", "适量运动"],
                "冬季": ["滋阴补肾", "保持湿润", "避免干燥"]
            }
        }
        
        return measures.get(constitution_type, {}).get(season, ["根据体质和季节采取预防措施"])
    
    def predict_syndrome_transition(self, current_syndrome: SyndromeType, months: int = 3) -> Dict[SyndromeType, float]:
        """预测中医证候转化"""
        # 简化的预测模型，实际应使用更复杂的马尔可夫模型
        current_prob = {current_syndrome: 1.0}
        
        for _ in range(months):
            next_prob = defaultdict(float)
            for syndrome, prob in current_prob.items():
                transitions = self.syndrome_transition_model[syndrome]
                for next_syndrome, transition_prob in transitions.items():
                    next_prob[next_syndrome] += prob * transition_prob
            current_prob = next_prob
        
        # 转换为枚举类型的字典
        result = {SyndromeType(syndrome): prob for syndrome, prob in current_prob.items()}
        return dict(sorted(result.items(), key=lambda x: x[1], reverse=True))
    
    def analyze_long_term_health_data(self, user_id: str, health_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析长期健康数据，挖掘早期亚健康信号"""
        # 保存健康数据
        self.long_term_health_data[user_id].extend(health_data)
        
        # 分析健康趋势
        if len(self.long_term_health_data[user_id]) < 3:
            return {
                "user_id": user_id,
                "analysis_result": "数据不足，无法分析",
                "warning_level": "低",
                "recommendations": ["继续收集健康数据"]
            }
        
        # 简化的健康趋势分析
        recent_data = self.long_term_health_data[user_id][-3:]
        
        # 计算亚健康指标变化
        subhealth_trend = self._calculate_subhealth_trend(recent_data)
        risk_level = self._assess_health_risk(subhealth_trend)
        
        # 生成预警和建议
        warning_result = {
            "user_id": user_id,
            "analysis_result": "完成健康数据分析",
            "current_health_status": self._get_current_health_status(recent_data),
            "subhealth_trend": subhealth_trend,
            "warning_level": risk_level,
            "potential_issues": self._identify_potential_issues(subhealth_trend),
            "preventive_measures": self._generate_preventive_measures(risk_level, subhealth_trend),
            "follow_up_suggestions": ["定期监测健康数据", "调整生活方式", "必要时就医"]
        }
        
        return warning_result
    
    def _calculate_subhealth_trend(self, health_data: List[Dict[str, Any]]) -> Dict[str, float]:
        """计算亚健康趋势"""
        # 简化的趋势计算，实际应使用更复杂的时序分析
        trend = {
            "fatigue": 0.0,
            "sleep_quality": 0.0,
            "stress_level": 0.0,
            "digestion": 0.0,
            "immune_function": 0.0
        }
        
        for i in range(1, len(health_data)):
            prev = health_data[i-1]
            curr = health_data[i]
            
            # 计算各指标变化率
            for key in trend:
                if key in prev and key in curr:
                    change = curr[key] - prev[key]
                    trend[key] += change
        
        # 标准化趋势值
        for key in trend:
            trend[key] = trend[key] / (len(health_data) - 1)
        
        return trend
    
    def _assess_health_risk(self, subhealth_trend: Dict[str, float]) -> str:
        """评估健康风险"""
        # 简化的风险评估，实际应使用更复杂的模型
        negative_trends = sum(1 for v in subhealth_trend.values() if v < -0.1)
        
        if negative_trends >= 3:
            return "高"
        elif negative_trends >= 1:
            return "中"
        else:
            return "低"
    
    def _identify_potential_issues(self, subhealth_trend: Dict[str, float]) -> List[str]:
        """识别潜在健康问题"""
        issues = []
        
        if subhealth_trend["fatigue"] < -0.1:
            issues.append("疲劳加剧，可能存在气虚或阳虚倾向")
        if subhealth_trend["sleep_quality"] < -0.1:
            issues.append("睡眠质量下降，可能影响身体健康")
        if subhealth_trend["stress_level"] < -0.1:
            issues.append("压力增加，可能导致肝气郁结")
        if subhealth_trend["digestion"] < -0.1:
            issues.append("消化功能下降，可能存在脾胃问题")
        if subhealth_trend["immune_function"] < -0.1:
            issues.append("免疫功能下降，容易感冒生病")
        
        return issues if issues else ["未发现明显潜在问题"]
    
    def _generate_preventive_measures(self, risk_level: str, subhealth_trend: Dict[str, float]) -> List[str]:
        """生成预防性干预措施"""
        measures = []
        
        if risk_level == "高":
            measures.extend([
                "建议立即调整生活方式",
                "增加休息时间，避免劳累",
                "调整饮食结构，均衡营养",
                "增加运动量，适度锻炼",
                "保持心情舒畅，避免压力",
                "建议就医检查"
            ])
        elif risk_level == "中":
            measures.extend([
                "建议调整生活方式",
                "注意休息，避免劳累",
                "调整饮食，均衡营养",
                "增加适度运动",
                "保持心情舒畅"
            ])
        else:
            measures.extend([
                "保持当前健康生活方式",
                "定期监测健康数据",
                "继续保持均衡饮食",
                "保持适度运动"
            ])
        
        # 根据具体趋势添加针对性措施
        if subhealth_trend["fatigue"] < -0.1:
            measures.append("建议食用补气食物，如黄芪、党参、红枣")
        if subhealth_trend["sleep_quality"] < -0.1:
            measures.append("建议睡前泡脚，保持规律作息")
        if subhealth_trend["stress_level"] < -0.1:
            measures.append("建议练习冥想或瑜伽，缓解压力")
        
        return measures
    
    def _get_current_health_status(self, health_data: List[Dict[str, Any]]) -> str:
        """获取当前健康状态"""
        # 简化的健康状态评估
        recent_data = health_data[-1]
        
        # 只考虑数值类型的健康指标
        numeric_values = [value for value in recent_data.values() if isinstance(value, (int, float))]
        if not numeric_values:
            return "健康"
        
        avg_score = sum(numeric_values) / len(numeric_values)
        
        if avg_score > 0.7:
            return "健康"
        elif avg_score > 0.5:
            return "亚健康"
        else:
            return "需要关注"
    
    def generate_seasonal_health_prediction(self, user_profile: Dict[str, Any], season: str = None) -> Dict[str, Any]:
        """生成季节性健康管理预测"""
        if season is None:
            current_solar_term = self.get_current_solar_term()
            season = self.solar_term_season[current_solar_term].value
        
        # 简化的季节性健康预测
        prediction = {
            "user_id": user_profile.get("user_id", "default_user"),
            "timestamp": datetime.now().isoformat(),
            "prediction_season": season,
            "constitution_type": user_profile.get("constitution_type", "平和质"),
            "potential_health_risks": self._get_seasonal_health_risks(user_profile.get("constitution_type", "平和质"), season),
            "preventive_strategies": self._get_preventive_strategies(user_profile.get("constitution_type", "平和质"), season),
            "seasonal_health_tips": self._get_seasonal_health_tips(season),
            "monthly_health_focus": self._get_monthly_health_focus(season)
        }
        
        return prediction
    
    def _get_seasonal_health_risks(self, constitution_type: str, season: str) -> List[str]:
        """获取季节性健康风险"""
        risks = {
            "平和质": {
                "春季": ["感冒", "过敏"],
                "夏季": ["中暑", "胃肠道疾病"],
                "秋季": ["感冒", "呼吸道疾病"],
                "冬季": ["感冒", "心脑血管疾病"]
            },
            "气虚质": {
                "春季": ["感冒", "疲劳"],
                "夏季": ["中暑", "脱水"],
                "秋季": ["感冒", "呼吸道疾病"],
                "冬季": ["感冒", "心脑血管疾病"]
            },
            "阳虚质": {
                "春季": ["感冒", "关节疼痛"],
                "夏季": ["胃肠道疾病", "空调病"],
                "秋季": ["感冒", "呼吸道疾病"],
                "冬季": ["感冒", "心脑血管疾病", "关节疼痛"]
            },
            "阴虚质": {
                "春季": ["过敏", "干燥综合征"],
                "夏季": ["中暑", "脱水"],
                "秋季": ["干燥综合征", "呼吸道疾病"],
                "冬季": ["呼吸道疾病", "干燥综合征"]
            }
        }
        
        return risks.get(constitution_type, {}).get(season, ["根据体质和季节关注健康风险"])
    
    def _get_preventive_strategies(self, constitution_type: str, season: str) -> List[str]:
        """获取预防性策略"""
        strategies = {
            "平和质": {
                "春季": ["保持规律作息", "适量运动", "注意保暖"],
                "夏季": ["避免高温", "适量补水", "注意饮食卫生"],
                "秋季": ["注意润燥", "适量运动", "保持心情舒畅"],
                "冬季": ["注意保暖", "适量运动", "保持充足睡眠"]
            },
            "气虚质": {
                "春季": ["避免劳累", "适量运动", "补气健脾"],
                "夏季": ["避免高温", "补气养阴", "注意休息"],
                "秋季": ["补气润肺", "避免干燥", "适量运动"],
                "冬季": ["温补阳气", "注意保暖", "避免劳累"]
            },
            "阳虚质": {
                "春季": ["温补阳气", "注意保暖", "适量运动"],
                "夏季": ["避免贪凉", "温补阳气", "适量运动"],
                "秋季": ["温补阳气", "注意保暖", "适量运动"],
                "冬季": ["大补阳气", "注意保暖", "避免寒冷"]
            },
            "阴虚质": {
                "春季": ["滋阴润燥", "避免干燥", "适量运动"],
                "夏季": ["滋阴清热", "适量补水", "避免高温"],
                "秋季": ["滋阴润燥", "避免干燥", "适量运动"],
                "冬季": ["滋阴补肾", "保持湿润", "避免干燥"]
            }
        }
        
        return strategies.get(constitution_type, {}).get(season, ["根据体质和季节采取预防策略"])
    
    def _get_seasonal_health_tips(self, season: str) -> List[str]:
        """获取季节性健康小贴士"""
        tips = {
            "春季": ["春捂秋冻，注意保暖", "多吃时令蔬菜", "适量运动，增强体质"],
            "夏季": ["避免高温时段外出", "适量补水", "注意饮食卫生"],
            "秋季": ["注意润燥", "适量运动", "保持心情舒畅"],
            "冬季": ["注意保暖", "适量运动", "保持充足睡眠"]
        }
        
        return tips.get(season, ["根据季节调整生活方式"])
    
    def _get_monthly_health_focus(self, season: str) -> Dict[str, str]:
        """获取月度健康重点"""
        focus = {
            "春季": {
                "3月": "养肝护肝",
                "4月": "增强体质",
                "5月": "预防感冒"
            },
            "夏季": {
                "6月": "养心安神",
                "7月": "防暑降温",
                "8月": "健脾祛湿"
            },
            "秋季": {
                "9月": "养肺润燥",
                "10月": "增强体质",
                "11月": "预防感冒"
            },
            "冬季": {
                "12月": "养肾藏精",
                "1月": "注意保暖",
                "2月": "养肝护肝"
            }
        }
        
        return focus.get(season, {"当前月份": "根据季节调整健康重点"})

# 测试代码
if __name__ == "__main__":
    # 创建节气养生智能规划系统
    planner = SolarTermHealthPlanner()
    
    # 测试获取当前节气信息
    print("🔍 测试获取当前节气信息...")
    current_solar_term = planner.get_current_solar_term()
    solar_term_info = planner.get_solar_term_info()
    print(f"当前节气: {current_solar_term.value}")
    print(f"养生重点: {solar_term_info['health_focus']}")
    print(f"饮食原则: {solar_term_info['diet_principle']}")
    print(f"推荐食物: {solar_term_info['recommended_food']}")
    print(f"生活方式: {solar_term_info['lifestyle']}")
    
    # 测试生成个性化未病先防方案
    print("\n📋 测试生成个性化未病先防方案...")
    user_profile = {
        "user_id": "test_user",
        "constitution_type": "气虚质",
        "age": 35,
        "gender": "男",
        "symptoms": ["疲劳", "失眠", "头痛"]
    }
    preventive_plan = planner.generate_personalized_preventive_plan(user_profile)
    print(f"个性化方案生成成功，重点: {preventive_plan['health_focus']}")
    print(f"饮食建议: {preventive_plan['diet_recommendations']['principle']}")
    print(f"推荐食物: {preventive_plan['diet_recommendations']['recommended_food']}")
    print(f"生活方式建议: {preventive_plan['lifestyle_recommendations']['daily_schedule']}")
    print(f"按摩穴位: {preventive_plan['massage_recommendations']['points']}")
    
    # 测试证候转化预测
    print("\n🔮 测试证候转化预测...")
    transition_prediction = planner.predict_syndrome_transition(SyndromeType.QI_DEFICIENCY, months=3)
    print("3个月后证候转化预测:")
    for syndrome, prob in transition_prediction.items():
        print(f"   {syndrome.value}: {prob:.2f}")
    
    # 测试长期健康数据分析
    print("\n📊 测试长期健康数据分析...")
    health_data = [
        {"fatigue": 0.6, "sleep_quality": 0.7, "stress_level": 0.5, "digestion": 0.6, "immune_function": 0.7},
        {"fatigue": 0.5, "sleep_quality": 0.6, "stress_level": 0.6, "digestion": 0.5, "immune_function": 0.6},
        {"fatigue": 0.4, "sleep_quality": 0.5, "stress_level": 0.7, "digestion": 0.4, "immune_function": 0.5}
    ]
    analysis_result = planner.analyze_long_term_health_data("test_user", health_data)
    print(f"健康数据分析结果: {analysis_result['analysis_result']}")
    print(f"当前健康状态: {analysis_result['current_health_status']}")
    print(f"警告级别: {analysis_result['warning_level']}")
    print(f"潜在问题: {analysis_result['potential_issues']}")
    print(f"预防措施: {analysis_result['preventive_measures']}")
    
    # 测试季节性健康管理预测
    print("\n🌤️  测试季节性健康管理预测...")
    seasonal_prediction = planner.generate_seasonal_health_prediction(user_profile, season="春季")
    print(f"季节性健康预测: {seasonal_prediction['prediction_season']}")
    print(f"潜在健康风险: {seasonal_prediction['potential_health_risks']}")
    print(f"预防策略: {seasonal_prediction['preventive_strategies']}")
    print(f"季节性健康小贴士: {seasonal_prediction['seasonal_health_tips']}")
    
    print("\n✅ 节气养生智能规划系统测试完成！")
