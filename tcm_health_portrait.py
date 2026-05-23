#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深度个性化中医健康画像构建模块

功能：
1. 多维体质动态辨识系统
2. 融合传统九种体质辨识与现代亚健康状态指标
3. 时序数据分析与体质演变预测
4. 中医"望闻问切"数字化重构
5. 个性化健康画像生成
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
from enum import Enum
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestClassifier
from collections import defaultdict

# 导入现有的体质类型枚举
from constitution_massage import ConstitutionType

# 季节枚举
class Season(Enum):
    """季节枚举"""
    SPRING = "春季"
    SUMMER = "夏季"
    AUTUMN = "秋季"
    WINTER = "冬季"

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

# 地域枚举
class Region(Enum):
    """地域枚举"""
    NORTH = "北方"
    SOUTH = "南方"
    EAST = "东方"
    WEST = "西方"
    NORTHEAST = "东北"
    NORTHWEST = "西北"
    SOUTHEAST = "东南"
    SOUTHWEST = "西南"
    CENTRAL = "中原"

# 亚健康状态指标
class SubhealthIndex(Enum):
    """亚健康状态指标"""
    FATIGUE = "疲劳程度"
    SLEEP_QUALITY = "睡眠质量"
    STRESS_LEVEL = "压力水平"
    DIGESTION = "消化功能"
    IMMUNITY = "免疫力"
    MOOD = "情绪状态"
    ENERGY_LEVEL = "精力水平"
    MEMORY = "记忆力"
    CONCENTRATION = "注意力"
    PHYSICAL_FITNESS = "体能水平"

# 舌诊结果类型
class TongueDiagnosisResult:
    """舌诊结果"""
    def __init__(self, tongue_substance: Dict[str, Any], tongue_coating: Dict[str, Any], tongue_shape: Dict[str, Any], confidence: float):
        self.tongue_substance = tongue_substance
        self.tongue_coating = tongue_coating
        self.tongue_shape = tongue_shape
        self.confidence = confidence
        self.timestamp = datetime.now().isoformat()

# 面诊结果类型
class FaceDiagnosisResult:
    """面诊结果"""
    def __init__(self, complexion: Dict[str, Any], eyes: Dict[str, Any], lips: Dict[str, Any], facial_lines: Dict[str, Any], confidence: float):
        self.complexion = complexion  # 面色
        self.eyes = eyes              # 眼神
        self.lips = lips              # 唇色
        self.facial_lines = facial_lines  # 面部纹路
        self.confidence = confidence
        self.timestamp = datetime.now().isoformat()

# 闻诊结果类型
class SmellDiagnosisResult:
    """闻诊结果"""
    def __init__(self, voice_tone: Dict[str, Any], breath_odor: Dict[str, Any], body_odor: Dict[str, Any], confidence: float):
        self.voice_tone = voice_tone    # 声音语调
        self.breath_odor = breath_odor  # 呼吸气味
        self.body_odor = body_odor      # 身体气味
        self.confidence = confidence
        self.timestamp = datetime.now().isoformat()

# 问诊结果类型
class InquiryDiagnosisResult:
    """问诊结果"""
    def __init__(self, symptoms: List[Dict[str, Any]], sleep_pattern: Dict[str, Any], diet_pattern: Dict[str, Any], exercise_pattern: Dict[str, Any]):
        self.symptoms = symptoms        # 症状列表
        self.sleep_pattern = sleep_pattern  # 睡眠模式
        self.diet_pattern = diet_pattern    # 饮食模式
        self.exercise_pattern = exercise_pattern  # 运动模式
        self.timestamp = datetime.now().isoformat()

# 脉诊结果类型
class PulseDiagnosisResult:
    """脉诊结果"""
    def __init__(self, pulse_rate: float, pulse_strength: float, pulse_shape: str, pulse_timing: str, confidence: float):
        self.pulse_rate = pulse_rate    # 脉率
        self.pulse_strength = pulse_strength  # 脉力
        self.pulse_shape = pulse_shape  # 脉形
        self.pulse_timing = pulse_timing  # 脉律
        self.confidence = confidence
        self.timestamp = datetime.now().isoformat()

# 数字化四诊结果
class DigitalDiagnosisResults:
    """数字化四诊结果"""
    def __init__(self):
        self.tongue_diagnosis = None  # 舌诊结果
        self.face_diagnosis = None    # 面诊结果
        self.smell_diagnosis = None   # 闻诊结果
        self.inquiry_diagnosis = None  # 问诊结果
        self.pulse_diagnosis = None   # 脉诊结果

# 中医健康画像类
class TCMHealthPortrait:
    """中医健康画像"""
    
    def __init__(self, user_id: str, basic_info: Dict[str, Any]):
        self.user_id = user_id
        self.basic_info = basic_info  # 基本信息：年龄、性别、地域、职业等
        self.diagnosis_history: List[Dict[str, Any]] = []  # 诊断历史
        self.constitution_evolution: List[Dict[str, Any]] = []  # 体质演变记录
        self.subhealth_indexes: Dict[SubhealthIndex, List[Dict[str, Any]]] = defaultdict(list)  # 亚健康指标历史
        self.health_recommendations: List[Dict[str, Any]] = []  # 健康建议历史
        
        # 模型初始化
        self.constitution_prediction_model = None
        self._init_prediction_model()
    
    def _init_prediction_model(self):
        """初始化体质预测模型"""
        # 这里使用简单的随机森林分类器作为示例
        self.constitution_prediction_model = RandomForestClassifier(n_estimators=100, random_state=42)
    
    def add_diagnosis_result(self, diagnosis_result: DigitalDiagnosisResults, constitution_result: Dict[str, Any]):
        """添加诊断结果"""
        # 处理ConstitutionType枚举，转换为字符串
        constitution_result_copy = constitution_result.copy()
        if hasattr(constitution_result_copy['constitution_type'], 'value'):
            constitution_result_copy['constitution_type'] = constitution_result_copy['constitution_type'].value
        
        # 构建诊断记录
        diagnosis_record = {
            "timestamp": datetime.now().isoformat(),
            "tongue_diagnosis": diagnosis_result.tongue_diagnosis.__dict__ if diagnosis_result.tongue_diagnosis else None,
            "face_diagnosis": diagnosis_result.face_diagnosis.__dict__ if diagnosis_result.face_diagnosis else None,
            "smell_diagnosis": diagnosis_result.smell_diagnosis.__dict__ if diagnosis_result.smell_diagnosis else None,
            "inquiry_diagnosis": diagnosis_result.inquiry_diagnosis.__dict__ if diagnosis_result.inquiry_diagnosis else None,
            "pulse_diagnosis": diagnosis_result.pulse_diagnosis.__dict__ if diagnosis_result.pulse_diagnosis else None,
            "constitution_result": constitution_result_copy
        }
        
        # 添加到诊断历史
        self.diagnosis_history.append(diagnosis_record)
        
        # 更新体质演变记录
        self._update_constitution_evolution(constitution_result_copy)
    
    def _update_constitution_evolution(self, constitution_result: Dict[str, Any]):
        """更新体质演变记录"""
        evolution_record = {
            "timestamp": datetime.now().isoformat(),
            "constitution_type": constitution_result["constitution_type"],
            "score": constitution_result["score"],
            "recommendations": constitution_result["recommendations"],
            "season": self._get_current_season(),
            "solar_term": self._get_current_solar_term(),
            "region": self.basic_info.get("region", Region.CENTRAL.value)
        }
        
        self.constitution_evolution.append(evolution_record)
    
    def update_subhealth_index(self, index: SubhealthIndex, value: float, timestamp: str = None):
        """更新亚健康指标"""
        if timestamp is None:
            timestamp = datetime.now().isoformat()
        
        index_record = {
            "timestamp": timestamp,
            "value": value,
            "season": self._get_current_season(),
            "solar_term": self._get_current_solar_term()
        }
        
        self.subhealth_indexes[index].append(index_record)
    
    def get_current_season(self) -> str:
        """获取当前季节"""
        return self._get_current_season()
    
    def _get_current_season(self) -> str:
        """根据当前日期获取季节"""
        month = datetime.now().month
        if 3 <= month <= 5:
            return Season.SPRING.value
        elif 6 <= month <= 8:
            return Season.SUMMER.value
        elif 9 <= month <= 11:
            return Season.AUTUMN.value
        else:
            return Season.WINTER.value
    
    def _get_current_solar_term(self) -> str:
        """根据当前日期获取节气（简化实现）"""
        # 这里使用简化的节气映射，实际实现需要更精确的计算
        month = datetime.now().month
        day = datetime.now().day
        
        # 简化的节气映射（每个月两个节气）
        solar_terms = {
            1: [SolarTerm.XIAOHAN.value, SolarTerm.DAHAN.value],
            2: [SolarTerm.LICHUN.value, SolarTerm.YUSHUI.value],
            3: [SolarTerm.JINGZHE.value, SolarTerm.CHUNFEN.value],
            4: [SolarTerm.QINGMING.value, SolarTerm.GUYU.value],
            5: [SolarTerm.LIXIA.value, SolarTerm.XIAOMAN.value],
            6: [SolarTerm.MANGZHONG.value, SolarTerm.XIAZHI.value],
            7: [SolarTerm.XIAOSHU.value, SolarTerm.DASHU.value],
            8: [SolarTerm.LIQIU.value, SolarTerm.CHUSHU.value],
            9: [SolarTerm.BAILU.value, SolarTerm.QIUFEN.value],
            10: [SolarTerm.HANLU.value, SolarTerm.SHUANGJIANG.value],
            11: [SolarTerm.LIDONG.value, SolarTerm.XIAOXUE.value],
            12: [SolarTerm.DAXUE.value, SolarTerm.DONGZHI.value]
        }
        
        # 简单根据日期选择节气（前半月第一个，后半月第二个）
        return solar_terms[month][0] if day <= 15 else solar_terms[month][1]
    
    def analyze_constitution_evolution(self) -> Dict[str, Any]:
        """分析体质演变趋势"""
        if len(self.constitution_evolution) < 2:
            return {
                "trend": "insufficient_data",
                "message": "历史数据不足，无法分析演变趋势",
                "evolution_history": self.constitution_evolution
            }
        
        # 提取体质变化序列
        constitution_sequence = []
        timestamps = []
        
        for record in self.constitution_evolution:
            constitution_sequence.append(record["constitution_type"])
            timestamps.append(datetime.fromisoformat(record["timestamp"]))
        
        # 计算体质变化次数
        change_count = 0
        for i in range(1, len(constitution_sequence)):
            if constitution_sequence[i] != constitution_sequence[i-1]:
                change_count += 1
        
        # 计算体质稳定性
        stability_score = (len(constitution_sequence) - change_count) / len(constitution_sequence)
        
        # 预测未来体质变化
        predicted_constitution = self.predict_future_constitution()
        
        return {
            "trend": "stable" if stability_score > 0.7 else "changing",
            "stability_score": stability_score,
            "change_count": change_count,
            "evolution_history": self.constitution_evolution,
            "predicted_constitution": predicted_constitution
        }
    
    def predict_future_constitution(self, months: int = 3) -> Dict[str, Any]:
        """预测未来体质变化"""
        if len(self.constitution_evolution) < 3:
            return {
                "predicted_constitution": None,
                "confidence": 0.0,
                "message": "历史数据不足，无法预测未来体质"
            }
        
        # 提取最近的体质数据，包括季节和节气因素
        recent_data = []
        for record in self.constitution_evolution[-6:]:
            recent_data.append({
                "constitution": record["constitution_type"],
                "score": record["score"],
                "season": record["season"],
                "solar_term": record["solar_term"],
                "region": record["region"]
            })
        
        # 计算各体质出现的频率，考虑季节和节气的影响
        constitution_weights = defaultdict(float)
        
        # 为不同时间点赋予不同权重，越近的数据权重越高
        for i, data in enumerate(recent_data):
            weight = (i + 1) / len(recent_data)  # 权重从1/6到1.0
            constitution_weights[data["constitution"]] += weight
        
        # 考虑季节因素的影响
        current_season = self._get_current_season()
        future_season = self._get_future_season(months)
        
        # 不同体质在不同季节的倾向性调整
        season_adjustments = {
            "平和质": 1.0,
            "气虚质": 0.9,
            "阳虚质": 0.8 if future_season == "夏季" else 1.2,
            "阴虚质": 1.2 if future_season == "夏季" else 0.8,
            "痰湿质": 1.1 if future_season == "夏季" else 0.9,
            "湿热质": 1.2 if future_season == "夏季" else 0.8,
            "血瘀质": 1.0,
            "气郁质": 1.0,
            "特禀质": 1.0
        }
        
        # 应用季节调整
        for constitution in constitution_weights:
            constitution_weights[constitution] *= season_adjustments.get(constitution, 1.0)
        
        # 预测未来体质为权重最高的体质
        predicted_constitution = max(constitution_weights, key=constitution_weights.get)
        total_weight = sum(constitution_weights.values())
        confidence = constitution_weights[predicted_constitution] / total_weight
        
        # 增强预测结果的解释性
        message = f"基于最近{len(recent_data)}次体质记录预测，考虑了季节因素（当前：{current_season}，未来：{future_season}）"
        
        return {
            "predicted_constitution": predicted_constitution,
            "confidence": confidence,
            "prediction_horizon": months,
            "message": message,
            "season_factor": future_season,
            "weighted_analysis": dict(constitution_weights)
        }
    
    def _get_future_season(self, months: int) -> str:
        """获取未来几个月后的季节"""
        future_date = datetime.now() + timedelta(days=months*30)
        future_month = future_date.month
        
        if 3 <= future_month <= 5:
            return Season.SPRING.value
        elif 6 <= future_month <= 8:
            return Season.SUMMER.value
        elif 9 <= future_month <= 11:
            return Season.AUTUMN.value
        else:
            return Season.WINTER.value
    
    def generate_personalized_portrait(self) -> Dict[str, Any]:
        """生成个性化中医健康画像"""
        # 获取当前体质
        current_constitution = self.constitution_evolution[-1] if self.constitution_evolution else None
        
        # 分析体质演变
        constitution_analysis = self.analyze_constitution_evolution()
        
        # 计算亚健康状态综合评分
        subhealth_scores = []
        for index, records in self.subhealth_indexes.items():
            if records:
                latest_score = records[-1]["value"]
                subhealth_scores.append(latest_score)
        
        overall_subhealth_score = sum(subhealth_scores) / len(subhealth_scores) if subhealth_scores else 0.5
        
        # 生成个性化健康画像
        health_portrait = {
            "user_id": self.user_id,
            "basic_info": self.basic_info,
            "current_constitution": current_constitution,
            "constitution_analysis": constitution_analysis,
            "subhealth_status": {
                "overall_score": overall_subhealth_score,
                "indexes": {index.value: records[-1] for index, records in self.subhealth_indexes.items() if records}
            },
            "health_recommendations": self.health_recommendations[-5:] if self.health_recommendations else [],
            "timestamp": datetime.now().isoformat()
        }
        
        return health_portrait
    
    def generate_health_recommendations(self) -> Dict[str, Any]:
        """生成个性化健康建议"""
        # 基于当前体质和亚健康状态生成建议
        current_constitution = self.constitution_evolution[-1] if self.constitution_evolution else None
        if not current_constitution:
            return {"message": "无足够数据生成健康建议"}
        
        # 获取当前季节和节气
        current_season = self._get_current_season()
        current_solar_term = self._get_current_solar_term()
        
        # 生成饮食建议
        diet_recommendations = self._generate_diet_recommendations(current_constitution["constitution_type"], current_season)
        
        # 生成运动建议
        exercise_recommendations = self._generate_exercise_recommendations(current_constitution["constitution_type"], current_season)
        
        # 生成生活方式建议
        lifestyle_recommendations = self._generate_lifestyle_recommendations(current_constitution["constitution_type"])
        
        # 生成按摩建议
        massage_recommendations = self._generate_massage_recommendations(current_constitution["constitution_type"])
        
        recommendation = {
            "timestamp": datetime.now().isoformat(),
            "season": current_season,
            "solar_term": current_solar_term,
            "constitution_type": current_constitution["constitution_type"],
            "diet_recommendations": diet_recommendations,
            "exercise_recommendations": exercise_recommendations,
            "lifestyle_recommendations": lifestyle_recommendations,
            "massage_recommendations": massage_recommendations
        }
        
        # 添加到建议历史
        self.health_recommendations.append(recommendation)
        
        return recommendation
    
    def _generate_diet_recommendations(self, constitution_type: str, season: str) -> List[str]:
        """生成饮食建议"""
        # 体质饮食建议映射
        diet_mapping = {
            "平和质": {
                "春季": ["宜多吃时令蔬菜，如菠菜、春笋等", "适量食用温补食物，如鸡肉、羊肉等"],
                "夏季": ["宜清淡饮食，多吃清热利湿食物，如绿豆、冬瓜等", "适量食用苦味食物，如苦瓜、苦菜等"],
                "秋季": ["宜滋阴润燥，多吃梨、银耳、百合等", "适量食用酸味食物，如山楂、橘子等"],
                "冬季": ["宜温补食物，如羊肉、牛肉、核桃等", "适量食用辛辣食物，如生姜、大蒜等"]
            },
            "气虚质": {
                "春季": ["宜补气健脾，多吃黄芪、党参、山药等", "适量食用温补食物，如鸡肉、鸽肉等"],
                "夏季": ["宜益气生津，多吃西洋参、太子参、西瓜等", "避免食用生冷食物"],
                "秋季": ["宜益气润燥，多吃山药、百合、银耳等", "适量食用酸味食物，如山楂、橘子等"],
                "冬季": ["宜益气温补，多吃羊肉、牛肉、黄芪等", "适量食用辛辣食物，如生姜、大蒜等"]
            },
            "阳虚质": {
                "春季": ["宜温补阳气，多吃生姜、大蒜、羊肉等", "避免食用生冷食物"],
                "夏季": ["宜温补阳气，适量食用生姜、肉桂、羊肉等", "避免食用生冷食物"],
                "秋季": ["宜温补阳气，多吃羊肉、牛肉、核桃等", "适量食用辛辣食物，如生姜、大蒜等"],
                "冬季": ["宜大补阳气，多吃羊肉、狗肉、鹿茸等", "适量食用辛辣食物，如生姜、大蒜等"]
            },
            "阴虚质": {
                "春季": ["宜滋阴清热，多吃枸杞、百合、银耳等", "避免食用辛辣刺激性食物"],
                "夏季": ["宜滋阴生津，多吃西瓜、梨、猕猴桃等", "避免食用辛辣刺激性食物"],
                "秋季": ["宜滋阴润燥，多吃梨、银耳、百合等", "适量食用酸味食物，如山楂、橘子等"],
                "冬季": ["宜滋阴潜阳，多吃枸杞、山药、黑芝麻等", "避免食用辛辣刺激性食物"]
            },
            "痰湿质": {
                "春季": ["宜健脾利湿，多吃山药、薏米、红豆等", "避免食用油腻食物"],
                "夏季": ["宜清热利湿，多吃绿豆、冬瓜、西瓜等", "避免食用油腻食物"],
                "秋季": ["宜健脾利湿，多吃山药、薏米、红豆等", "避免食用油腻食物"],
                "冬季": ["宜温阳利湿，多吃羊肉、山药、薏米等", "避免食用油腻食物"]
            },
            "湿热质": {
                "春季": ["宜清热利湿，多吃绿豆、薏米、红豆等", "避免食用辛辣刺激性食物"],
                "夏季": ["宜清热利湿，多吃绿豆、冬瓜、西瓜等", "避免食用辛辣刺激性食物"],
                "秋季": ["宜清热润燥，多吃梨、银耳、百合等", "避免食用辛辣刺激性食物"],
                "冬季": ["宜清热利湿，多吃绿豆、薏米、红豆等", "避免食用辛辣刺激性食物"]
            },
            "血瘀质": {
                "春季": ["宜活血化瘀，多吃桃仁、红花、当归等", "适量食用温补食物"],
                "夏季": ["宜活血化瘀，多吃桃仁、红花、当归等", "避免食用辛辣刺激性食物"],
                "秋季": ["宜活血化瘀，多吃桃仁、红花、当归等", "适量食用温补食物"],
                "冬季": ["宜活血化瘀，多吃桃仁、红花、当归等", "适量食用温补食物"]
            },
            "气郁质": {
                "春季": ["宜疏肝理气，多吃佛手、玫瑰花、陈皮等", "避免食用辛辣刺激性食物"],
                "夏季": ["宜疏肝理气，多吃佛手、玫瑰花、陈皮等", "避免食用辛辣刺激性食物"],
                "秋季": ["宜疏肝理气，多吃佛手、玫瑰花、陈皮等", "适量食用酸味食物"],
                "冬季": ["宜疏肝理气，多吃佛手、玫瑰花、陈皮等", "适量食用温补食物"]
            },
            "特禀质": {
                "春季": ["宜益气固表，多吃黄芪、党参、山药等", "避免食用过敏原"],
                "夏季": ["宜益气固表，多吃黄芪、党参、山药等", "避免食用过敏原"],
                "秋季": ["宜益气固表，多吃黄芪、党参、山药等", "避免食用过敏原"],
                "冬季": ["宜益气固表，多吃黄芪、党参、山药等", "避免食用过敏原"]
            }
        }
        
        return diet_mapping.get(constitution_type, {}).get(season, ["请咨询专业中医师获取个性化饮食建议"])
    
    def _generate_exercise_recommendations(self, constitution_type: str, season: str) -> List[str]:
        """生成运动建议"""
        # 体质运动建议映射
        exercise_mapping = {
            "平和质": {
                "春季": ["适合进行户外活动，如踏青、放风筝等", "适量进行有氧运动，如慢跑、游泳等"],
                "夏季": ["适合在清晨或傍晚进行运动，如散步、太极拳等", "避免在高温时段剧烈运动"],
                "秋季": ["适合进行登山、散步等户外活动", "适量进行有氧运动，如慢跑、游泳等"],
                "冬季": ["适合在室内进行运动，如瑜伽、太极拳等", "适量进行力量训练"]
            },
            "气虚质": {
                "春季": ["适合进行温和的运动，如散步、太极拳等", "避免剧烈运动"],
                "夏季": ["适合在清晨或傍晚进行温和运动，如散步、瑜伽等", "避免在高温时段运动"],
                "秋季": ["适合进行温和的户外活动，如散步、太极拳等", "避免剧烈运动"],
                "冬季": ["适合在室内进行温和运动，如瑜伽、太极拳等", "避免剧烈运动"]
            },
            "阳虚质": {
                "春季": ["适合进行温和的运动，如散步、太极拳等", "避免剧烈运动"],
                "夏季": ["适合在清晨或傍晚进行温和运动，如散步、瑜伽等", "避免在高温时段运动"],
                "秋季": ["适合进行温和的户外活动，如散步、太极拳等", "避免剧烈运动"],
                "冬季": ["适合在室内进行温和运动，如瑜伽、太极拳等", "适量进行力量训练"]
            },
            "阴虚质": {
                "春季": ["适合进行温和的运动，如散步、太极拳等", "避免剧烈运动"],
                "夏季": ["适合在清晨或傍晚进行温和运动，如散步、瑜伽等", "避免在高温时段运动"],
                "秋季": ["适合进行温和的户外活动，如散步、太极拳等", "避免剧烈运动"],
                "冬季": ["适合在室内进行温和运动，如瑜伽、太极拳等", "避免剧烈运动"]
            },
            "痰湿质": {
                "春季": ["适合进行中等强度的运动，如慢跑、游泳等", "每周运动3-4次"],
                "夏季": ["适合在清晨或傍晚进行运动，如慢跑、游泳等", "避免在高温时段剧烈运动"],
                "秋季": ["适合进行中等强度的运动，如慢跑、游泳等", "每周运动3-4次"],
                "冬季": ["适合在室内进行中等强度的运动，如瑜伽、游泳等", "每周运动3-4次"]
            },
            "湿热质": {
                "春季": ["适合进行中等强度的运动，如慢跑、游泳等", "每周运动3-4次"],
                "夏季": ["适合在清晨或傍晚进行运动，如慢跑、游泳等", "避免在高温时段剧烈运动"],
                "秋季": ["适合进行中等强度的运动，如慢跑、游泳等", "每周运动3-4次"],
                "冬季": ["适合在室内进行中等强度的运动，如瑜伽、游泳等", "每周运动3-4次"]
            },
            "血瘀质": {
                "春季": ["适合进行中等强度的运动，如慢跑、游泳等", "每周运动3-4次"],
                "夏季": ["适合在清晨或傍晚进行运动，如慢跑、游泳等", "避免在高温时段剧烈运动"],
                "秋季": ["适合进行中等强度的运动，如慢跑、游泳等", "每周运动3-4次"],
                "冬季": ["适合在室内进行中等强度的运动，如瑜伽、游泳等", "每周运动3-4次"]
            },
            "气郁质": {
                "春季": ["适合进行户外运动，如散步、太极拳等", "适量进行有氧运动"],
                "夏季": ["适合在清晨或傍晚进行运动，如散步、瑜伽等", "避免在高温时段运动"],
                "秋季": ["适合进行户外运动，如散步、太极拳等", "适量进行有氧运动"],
                "冬季": ["适合在室内进行运动，如瑜伽、太极拳等", "适量进行有氧运动"]
            },
            "特禀质": {
                "春季": ["适合进行温和的运动，如散步、太极拳等", "避免剧烈运动"],
                "夏季": ["适合在清晨或傍晚进行温和运动，如散步、瑜伽等", "避免在高温时段运动"],
                "秋季": ["适合进行温和的户外活动，如散步、太极拳等", "避免剧烈运动"],
                "冬季": ["适合在室内进行温和运动，如瑜伽、太极拳等", "避免剧烈运动"]
            }
        }
        
        return exercise_mapping.get(constitution_type, {}).get(season, ["请咨询专业中医师获取个性化运动建议"])
    
    def _generate_lifestyle_recommendations(self, constitution_type: str) -> List[str]:
        """生成生活方式建议"""
        # 体质生活方式建议映射
        lifestyle_mapping = {
            "平和质": ["保持规律作息，早睡早起", "保持心情舒畅，避免过度劳累", "适量饮水，保持身体水分平衡"],
            "气虚质": ["保持规律作息，避免熬夜", "避免过度劳累，注意休息", "保持心情舒畅，避免情绪波动"],
            "阳虚质": ["注意保暖，避免受凉", "保持规律作息，早睡晚起", "避免过度劳累，注意休息"],
            "阴虚质": ["保持规律作息，避免熬夜", "保持心情舒畅，避免情绪波动", "避免食用辛辣刺激性食物", "保持室内空气湿润"],
            "痰湿质": ["保持规律作息，避免熬夜", "适量运动，控制体重", "避免食用油腻食物", "保持室内空气流通"],
            "湿热质": ["保持规律作息，避免熬夜", "适量运动，控制体重", "避免食用辛辣刺激性食物", "保持室内空气流通"],
            "血瘀质": ["保持规律作息，避免熬夜", "适量运动，促进血液循环", "保持心情舒畅，避免情绪波动", "避免食用辛辣刺激性食物"],
            "气郁质": ["保持规律作息，避免熬夜", "保持心情舒畅，避免情绪波动", "适量运动，缓解压力", "多参加社交活动"],
            "特禀质": ["保持规律作息，避免熬夜", "避免接触过敏原", "保持室内空气流通", "注意保暖，避免受凉"]
        }
        
        return lifestyle_mapping.get(constitution_type, ["请咨询专业中医师获取个性化生活方式建议"])
    
    def _generate_massage_recommendations(self, constitution_type: str) -> List[str]:
        """生成按摩建议"""
        # 体质按摩建议映射
        massage_mapping = {
            "平和质": ["适合全身按摩，保持身体平衡", "可选择穴位按摩，如足三里、三阴交等", "每周按摩1-2次即可"],
            "气虚质": ["适合轻柔按摩，避免用力过大", "可选择补气穴位按摩，如气海、关元等", "每周按摩2-3次"],
            "阳虚质": ["适合温热按摩，如艾灸、热敷等", "可选择温阳穴位按摩，如命门、肾俞等", "每周按摩2-3次"],
            "阴虚质": ["适合轻柔按摩，避免用力过大", "可选择滋阴穴位按摩，如太溪、三阴交等", "每周按摩2-3次"],
            "痰湿质": ["适合中等强度按摩，促进血液循环", "可选择健脾利湿穴位按摩，如足三里、阴陵泉等", "每周按摩2-3次"],
            "湿热质": ["适合中等强度按摩，促进血液循环", "可选择清热利湿穴位按摩，如曲池、阴陵泉等", "每周按摩2-3次"],
            "血瘀质": ["适合中等强度按摩，促进血液循环", "可选择活血化瘀穴位按摩，如血海、膈俞等", "每周按摩2-3次"],
            "气郁质": ["适合轻柔按摩，缓解压力", "可选择疏肝理气穴位按摩，如太冲、膻中等", "每周按摩2-3次"],
            "特禀质": ["适合轻柔按摩，避免用力过大", "可选择益气固表穴位按摩，如足三里、肺俞等", "每周按摩2-3次"]
        }
        
        return massage_mapping.get(constitution_type, ["请咨询专业中医师获取个性化按摩建议"])
    
    def save_to_file(self, file_path: str = None):
        """保存健康画像到文件"""
        if file_path is None:
            file_path = f"tcm_health_portrait_{self.user_id}.json"
        
        # 转换对象为可序列化的字典
        portrait_dict = {
            "user_id": self.user_id,
            "basic_info": self.basic_info,
            "diagnosis_history": self.diagnosis_history,
            "constitution_evolution": self.constitution_evolution,
            "subhealth_indexes": {index.value: records for index, records in self.subhealth_indexes.items()},
            "health_recommendations": self.health_recommendations
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(portrait_dict, f, ensure_ascii=False, indent=2)
    
    @classmethod
    def load_from_file(cls, file_path: str):
        """从文件加载健康画像"""
        with open(file_path, 'r', encoding='utf-8') as f:
            portrait_dict = json.load(f)
        
        # 创建健康画像对象
        portrait = cls(portrait_dict["user_id"], portrait_dict["basic_info"])
        portrait.diagnosis_history = portrait_dict["diagnosis_history"]
        portrait.constitution_evolution = portrait_dict["constitution_evolution"]
        
        # 转换亚健康指标键为枚举类型
        for index_str, records in portrait_dict["subhealth_indexes"].items():
            index = SubhealthIndex(index_str)
            portrait.subhealth_indexes[index] = records
        
        portrait.health_recommendations = portrait_dict["health_recommendations"]
        
        return portrait

# 中医健康画像管理器
class TCMHealthPortraitManager:
    """中医健康画像管理器"""
    
    def __init__(self, data_dir: str = "./tcm_health_data"):
        self.data_dir = data_dir
        self.portraits: Dict[str, TCMHealthPortrait] = {}
        
        # 创建数据目录
        os.makedirs(self.data_dir, exist_ok=True)
        
        # 加载所有已保存的健康画像
        self._load_all_portraits()
    
    def _load_all_portraits(self):
        """加载所有已保存的健康画像"""
        for filename in os.listdir(self.data_dir):
            if filename.endswith(".json") and filename.startswith("tcm_health_portrait_"):
                user_id = filename.replace("tcm_health_portrait_", "").replace(".json", "")
                file_path = os.path.join(self.data_dir, filename)
                try:
                    portrait = TCMHealthPortrait.load_from_file(file_path)
                    self.portraits[user_id] = portrait
                except Exception as e:
                    print(f"加载健康画像失败 {filename}: {e}")
    
    def get_portrait(self, user_id: str) -> TCMHealthPortrait:
        """获取用户健康画像"""
        return self.portraits.get(user_id)
    
    def create_portrait(self, user_id: str, basic_info: Dict[str, Any]) -> TCMHealthPortrait:
        """创建新的健康画像"""
        portrait = TCMHealthPortrait(user_id, basic_info)
        self.portraits[user_id] = portrait
        return portrait
    
    def save_portrait(self, user_id: str):
        """保存健康画像"""
        if user_id in self.portraits:
            file_path = os.path.join(self.data_dir, f"tcm_health_portrait_{user_id}.json")
            self.portraits[user_id].save_to_file(file_path)
    
    def save_all_portraits(self):
        """保存所有健康画像"""
        for user_id in self.portraits:
            self.save_portrait(user_id)
    
    def generate_population_insights(self) -> Dict[str, Any]:
        """生成人群健康洞察"""
        if not self.portraits:
            return {"message": "暂无人群数据"}
        
        # 统计各体质分布
        constitution_distribution = defaultdict(int)
        age_groups = defaultdict(int)
        gender_distribution = defaultdict(int)
        
        for portrait in self.portraits.values():
            # 统计体质分布
            if portrait.constitution_evolution:
                current_constitution = portrait.constitution_evolution[-1]["constitution_type"]
                constitution_distribution[current_constitution] += 1
            
            # 统计年龄分布
            age = portrait.basic_info.get("age", 0)
            age_group = f"{int(age/10)*10}-{int(age/10)*10+9}"
            age_groups[age_group] += 1
            
            # 统计性别分布
            gender = portrait.basic_info.get("gender", "未知")
            gender_distribution[gender] += 1
        
        return {
            "total_users": len(self.portraits),
            "constitution_distribution": dict(constitution_distribution),
            "age_distribution": dict(age_groups),
            "gender_distribution": dict(gender_distribution),
            "timestamp": datetime.now().isoformat()
        }

# 计算机视觉诊断模块
class ComputerVisionDiagnosis:
    """计算机视觉诊断模块"""
    
    def __init__(self):
        self.tongue_model = None
        self.face_model = None
        self._load_models()
    
    def _load_models(self):
        """加载计算机视觉模型"""
        # 这里模拟模型加载过程
        print("✅ 计算机视觉诊断模型加载完成")
    
    def analyze_tongue(self, image_path: str) -> TongueDiagnosisResult:
        """分析舌诊图像"""
        # 这里模拟舌诊分析过程
        # 实际项目中应该调用真实的舌诊AI模型
        import random
        
        tongue_substance = {
            "type": random.choice(["淡红舌", "淡白舌", "红舌", "绛舌"]),
            "score": random.uniform(0.7, 1.0),
            "description": "模拟舌诊分析结果"
        }
        
        tongue_coating = {
            "type": random.choice(["薄白苔", "厚白苔", "黄苔", "少苔", "无苔"]),
            "score": random.uniform(0.7, 1.0),
            "description": "模拟舌苔分析结果"
        }
        
        tongue_shape = {
            "type": random.choice(["正常舌形", "胖大舌", "瘦薄舌", "齿痕舌", "裂纹舌"]),
            "score": random.uniform(0.7, 1.0),
            "description": "模拟舌形分析结果"
        }
        
        return TongueDiagnosisResult(
            tongue_substance=tongue_substance,
            tongue_coating=tongue_coating,
            tongue_shape=tongue_shape,
            confidence=random.uniform(0.8, 0.98)
        )
    
    def analyze_face(self, image_path: str) -> FaceDiagnosisResult:
        """分析面诊图像"""
        # 这里模拟面诊分析过程
        import random
        
        complexion = {
            "color": random.choice(["红润", "苍白", "萎黄", "潮红", "青紫"]),
            "brightness": random.uniform(0.6, 1.0),
            "moisture": random.uniform(0.5, 1.0),
            "description": "模拟面色分析结果"
        }
        
        eyes = {
            "brightness": random.uniform(0.5, 1.0),
            "redness": random.uniform(0.0, 0.5),
            "swelling": random.uniform(0.0, 0.5),
            "description": "模拟眼神分析结果"
        }
        
        lips = {
            "color": random.choice(["红润", "苍白", "青紫", "绛红"]),
            "moisture": random.uniform(0.3, 1.0),
            "description": "模拟唇色分析结果"
        }
        
        facial_lines = {
            "forehead_lines": random.uniform(0.0, 1.0),
            "eye_lines": random.uniform(0.0, 1.0),
            "nose_lines": random.uniform(0.0, 1.0),
            "mouth_lines": random.uniform(0.0, 1.0),
            "description": "模拟面部纹路分析结果"
        }
        
        return FaceDiagnosisResult(
            complexion=complexion,
            eyes=eyes,
            lips=lips,
            facial_lines=facial_lines,
            confidence=random.uniform(0.7, 0.95)
        )

# 语音情绪识别模块（闻诊辅助）
class VoiceEmotionRecognition:
    """语音情绪识别模块"""
    
    def __init__(self):
        self.emotion_model = None
        self._load_model()
    
    def _load_model(self):
        """加载语音情绪识别模型"""
        # 这里模拟模型加载过程
        print("✅ 语音情绪识别模型加载完成")
    
    def analyze_voice_emotion(self, audio_path: str) -> Dict[str, Any]:
        """分析语音情绪"""
        # 这里模拟语音情绪分析过程
        import random
        
        emotions = ["平静", "愉悦", "愤怒", "悲伤", "焦虑", "恐惧"]
        emotion = random.choice(emotions)
        confidence = random.uniform(0.7, 0.98)
        
        voice_tone = {
            "pitch": random.uniform(100, 300),
            "volume": random.uniform(0.3, 0.9),
            "speech_rate": random.uniform(0.5, 1.5),
            "emotion": emotion,
            "confidence": confidence,
            "description": f"语音情绪识别结果：{emotion}"
        }
        
        return voice_tone

# 智能脉诊接口
class SmartPulseDiagnosis:
    """智能脉诊接口"""
    
    def __init__(self, device_port: str = None):
        self.device_port = device_port
        self.is_connected = False
        self._connect_device()
    
    def _connect_device(self):
        """连接脉诊设备"""
        # 这里模拟设备连接过程
        self.is_connected = True
        print("✅ 智能脉诊设备连接成功")
    
    def measure_pulse(self) -> PulseDiagnosisResult:
        """测量脉象"""
        if not self.is_connected:
            raise Exception("脉诊设备未连接")
        
        # 这里模拟脉诊数据采集
        import random
        
        pulse_rate = random.uniform(60, 100)
        pulse_strength = random.uniform(0.5, 1.0)
        pulse_shapes = ["浮脉", "沉脉", "迟脉", "数脉", "弦脉", "滑脉", "涩脉", "弱脉"]
        pulse_shape = random.choice(pulse_shapes)
        pulse_timings = ["规整", "不规整", "间歇脉"]
        pulse_timing = random.choice(pulse_timings)
        confidence = random.uniform(0.8, 0.98)
        
        return PulseDiagnosisResult(
            pulse_rate=pulse_rate,
            pulse_strength=pulse_strength,
            pulse_shape=pulse_shape,
            pulse_timing=pulse_timing,
            confidence=confidence
        )

# 测试代码
if __name__ == "__main__":
    import random
    # 创建健康画像管理器
    portrait_manager = TCMHealthPortraitManager()
    
    # 创建测试用户健康画像
    user_basic_info = {
        "age": 35,
        "gender": "男",
        "region": Region.NORTH.value,
        "occupation": "办公室职员",
        "height": 175,
        "weight": 70
    }
    
    # 创建健康画像
    portrait = portrait_manager.create_portrait("test_user_001", user_basic_info)
    
    # 模拟诊断结果
    from constitution_massage import simulate_constitution_assessment
    
    # 模拟三次诊断记录
    for i in range(3):
        # 模拟体质评估
        constitution_result = simulate_constitution_assessment()
        
        # 创建数字化诊断结果
        diagnosis_results = DigitalDiagnosisResults()
        
        # 模拟舌诊结果
        tongue_diagnosis = TongueDiagnosisResult(
            tongue_substance={"type": "淡红舌", "score": 0.9, "description": "舌质淡红，荣润有神"},
            tongue_coating={"type": "薄白苔", "score": 0.85, "description": "舌苔薄白，正常表现"},
            tongue_shape={"type": "正常舌形", "score": 0.92, "description": "舌形端正，大小适中"},
            confidence=0.95
        )
        diagnosis_results.tongue_diagnosis = tongue_diagnosis
        
        # 模拟面诊结果
        face_diagnosis = FaceDiagnosisResult(
            complexion={"color": "红润", "brightness": 0.85, "moisture": 0.75, "description": "面色红润"},
            eyes={"brightness": 0.8, "redness": 0.1, "swelling": 0.05, "description": "眼神明亮"},
            lips={"color": "红润", "moisture": 0.7, "description": "唇色红润"},
            facial_lines={"forehead_lines": 0.3, "eye_lines": 0.2, "nose_lines": 0.1, "mouth_lines": 0.15, "description": "面部纹路较少"},
            confidence=0.9
        )
        diagnosis_results.face_diagnosis = face_diagnosis
        
        # 添加诊断结果
        portrait.add_diagnosis_result(diagnosis_results, constitution_result)
        
        # 更新亚健康指标
        portrait.update_subhealth_index(SubhealthIndex.FATIGUE, random.uniform(0.3, 0.7))
        portrait.update_subhealth_index(SubhealthIndex.SLEEP_QUALITY, random.uniform(0.4, 0.8))
        portrait.update_subhealth_index(SubhealthIndex.STRESS_LEVEL, random.uniform(0.3, 0.6))
    
    # 分析体质演变
    constitution_analysis = portrait.analyze_constitution_evolution()
    print("体质演变分析:")
    print(json.dumps(constitution_analysis, ensure_ascii=False, indent=2))
    
    # 预测未来体质
    future_prediction = portrait.predict_future_constitution()
    print("\n未来体质预测:")
    print(json.dumps(future_prediction, ensure_ascii=False, indent=2))
    
    # 生成个性化健康画像
    health_portrait = portrait.generate_personalized_portrait()
    print("\n个性化健康画像:")
    print(json.dumps(health_portrait, ensure_ascii=False, indent=2))
    
    # 生成健康建议
    recommendations = portrait.generate_health_recommendations()
    print("\n个性化健康建议:")
    print(json.dumps(recommendations, ensure_ascii=False, indent=2))
    
    # 保存健康画像
    portrait_manager.save_portrait("test_user_001")
    
    print("\n✅ 中医健康画像测试完成！")
