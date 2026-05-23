#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版力度控制与舒适度个性化系统
Enhanced Force Control and Comfort Personalization System

实现实时反馈闭环、用户舒适度档案、被动舒适度识别
"""

import time
import json
import numpy as np
from typing import Dict, List, Tuple, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from collections import deque
from datetime import datetime


class ComfortLevel(Enum):
    """舒适度等级"""
    VERY_UNCOMFORTABLE = -2
    UNCOMFORTABLE = -1
    NEUTRAL = 0
    COMFORTABLE = 1
    VERY_COMFORTABLE = 2


class FeedbackType(Enum):
    """反馈类型"""
    EXPLICIT = "explicit"  # 显式反馈（用户直接表达）
    IMPLICIT = "implicit"  # 隐式反馈（通过生理信号推断）
    VOICE = "voice"  # 语音反馈
    GESTURE = "gesture"  # 手势反馈
    BIOMETRIC = "biometric"  # 生物特征反馈


@dataclass
class PressureReading:
    """压力传感器读数"""
    timestamp: float
    pressure: float  # 压力值（单位：牛顿或自定义单位）
    position: Tuple[float, float, float]  # 位置坐标
    sensor_id: str
    temperature: Optional[float] = None


@dataclass
class BiometricData:
    """生物特征数据"""
    heart_rate: Optional[float] = None  # 心率
    heart_rate_variability: Optional[float] = None  # 心率变异性
    skin_conductance: Optional[float] = None  # 皮肤电导率
    muscle_tension: Optional[float] = None  # 肌肉张力
    respiratory_rate: Optional[float] = None  # 呼吸频率
    facial_expression: Optional[str] = None  # 面部表情分析结果
    timestamp: float = field(default_factory=time.time)


@dataclass
class UserFeedback:
    """用户反馈"""
    feedback_type: FeedbackType
    comfort_level: ComfortLevel
    pressure_adjustment: float  # 建议的压力调整（-1.0 到 1.0）
    comments: str = ""
    timestamp: float = field(default_factory=time.time)
    acupoint: Optional[str] = None
    technique: Optional[str] = None


@dataclass
class ComfortThreshold:
    """舒适度阈值"""
    min_pressure: float  # 最小可接受压力
    optimal_pressure: float  # 最佳压力
    max_pressure: float  # 最大可接受压力
    body_part: str  # 身体部位
    technique: Optional[str] = None  # 特定按摩手法（可选）


@dataclass
class UserComfortProfile:
    """用户舒适度档案"""
    user_id: str
    created_at: float
    updated_at: float
    
    # 整体舒适度偏好
    overall_pressure_preference: float = 0.5  # 0.0-1.0，整体压力偏好
    speed_preference: float = 0.5  # 0.0-1.0，速度偏好
    sensitivity_level: float = 0.5  # 0.0-1.0，敏感程度
    
    # 身体部位特定阈值
    body_part_thresholds: Dict[str, ComfortThreshold] = field(default_factory=dict)
    
    # 穴位特定偏好
    acupoint_preferences: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    # 历史反馈记录
    feedback_history: List[UserFeedback] = field(default_factory=list)
    
    # 学习到的按摩参数
    learned_parameters: Dict[str, Any] = field(default_factory=dict)
    
    # 特殊需求标记
    special_needs: List[str] = field(default_factory=list)
    has_disability: bool = False


@dataclass
class ForceControlState:
    """力度控制状态"""
    current_pressure: float
    target_pressure: float
    adjustment_in_progress: bool
    last_feedback_time: float
    stability_score: float  # 压力稳定性评分
    feedback_window: deque  # 最近的反馈窗口


class EnhancedForceControlSystem:
    """增强版力度控制系统"""
    
    def __init__(self, sample_rate: int = 10):
        self.sample_rate = sample_rate
        self.pressure_history: deque = deque(maxlen=100)
        self.biometric_history: deque = deque(maxlen=50)
        self.feedback_history: deque = deque(maxlen=100)
        self.control_state = ForceControlState(
            current_pressure=0.0,
            target_pressure=0.5,
            adjustment_in_progress=False,
            last_feedback_time=0.0,
            stability_score=1.0,
            feedback_window=deque(maxlen=20)
        )
        self.comfort_profiles: Dict[str, UserComfortProfile] = {}
        self.current_profile: Optional[UserComfortProfile] = None
        self.current_acupoint: Optional[str] = None
        self.current_technique: Optional[str] = None
        self.current_body_part: Optional[str] = None
        
        # 自适应参数
        self.learning_rate = 0.1
        self.adaptation_enabled = True
        
        # 安全限制
        self.min_safe_pressure = 0.1
        self.max_safe_pressure = 1.0
        self.max_adjustment_step = 0.15
        
        # 回调函数
        self.pressure_callback: Optional[Callable[[float], None]] = None
        self.comfort_alert_callback: Optional[Callable[[ComfortLevel, str], None]] = None
    
    def load_or_create_profile(self, user_id: str) -> UserComfortProfile:
        """加载或创建用户舒适度档案"""
        if user_id in self.comfort_profiles:
            return self.comfort_profiles[user_id]
        
        # 创建新档案
        profile = UserComfortProfile(
            user_id=user_id,
            created_at=time.time(),
            updated_at=time.time()
        )
        
        # 初始化默认阈值
        default_body_parts = ["头部", "颈部", "肩部", "背部", "腰部", "腹部", "手臂", "腿部", "足部"]
        for part in default_body_parts:
            profile.body_part_thresholds[part] = ComfortThreshold(
                min_pressure=0.1,
                optimal_pressure=0.5,
                max_pressure=0.8,
                body_part=part
            )
        
        self.comfort_profiles[user_id] = profile
        self.current_profile = profile
        return profile
    
    def set_current_context(self, acupoint: Optional[str] = None, 
                           technique: Optional[str] = None, 
                           body_part: Optional[str] = None):
        """设置当前按摩上下文"""
        self.current_acupoint = acupoint
        self.current_technique = technique
        self.current_body_part = body_part
        
        # 根据上下文调整目标压力
        if self.current_profile:
            self._adjust_target_pressure_for_context()
    
    def _adjust_target_pressure_for_context(self):
        """根据当前上下文调整目标压力"""
        if not self.current_profile:
            return
        
        base_pressure = self.current_profile.overall_pressure_preference
        
        # 考虑身体部位阈值
        if self.current_body_part and self.current_body_part in self.current_profile.body_part_thresholds:
            threshold = self.current_profile.body_part_thresholds[self.current_body_part]
            base_pressure = threshold.optimal_pressure
        
        # 考虑穴位偏好
        if self.current_acupoint and self.current_acupoint in self.current_profile.acupoint_preferences:
            acupoint_pref = self.current_profile.acupoint_preferences[self.current_acupoint]
            base_pressure = acupoint_pref.get('optimal_pressure', base_pressure)
        
        self.control_state.target_pressure = np.clip(
            base_pressure,
            self.min_safe_pressure,
            self.max_safe_pressure
        )
    
    def register_pressure_sensor(self, callback: Callable[[float], None]):
        """注册压力传感器回调"""
        self.pressure_callback = callback
    
    def register_comfort_alert(self, callback: Callable[[ComfortLevel, str], None]):
        """注册舒适度警报回调"""
        self.comfort_alert_callback = callback
    
    def update_pressure_reading(self, reading: PressureReading):
        """更新压力传感器读数"""
        self.pressure_history.append(reading)
        self.control_state.current_pressure = reading.pressure
        
        # 计算压力稳定性
        if len(self.pressure_history) >= 10:
            recent_pressures = [r.pressure for r in list(self.pressure_history)[-10:]]
            self.control_state.stability_score = 1.0 - min(1.0, np.std(recent_pressures) * 2)
        
        if self.pressure_callback:
            self.pressure_callback(reading.pressure)
    
    def update_biometric_data(self, data: BiometricData):
        """更新生物特征数据并进行隐式舒适度推断"""
        self.biometric_history.append(data)
        
        # 被动舒适度识别
        inferred_comfort = self._infer_comfort_from_biometrics(data)
        
        if inferred_comfort != ComfortLevel.NEUTRAL:
            feedback = UserFeedback(
                feedback_type=FeedbackType.BIOMETRIC,
                comfort_level=inferred_comfort,
                pressure_adjustment=self._comfort_to_adjustment(inferred_comfort),
                comments="自动从生物特征推断",
                acupoint=self.current_acupoint,
                technique=self.current_technique
            )
            self.process_feedback(feedback)
    
    def _infer_comfort_from_biometrics(self, data: BiometricData) -> ComfortLevel:
        """从生物特征数据推断舒适度"""
        score = 0.0
        
        # 心率分析
        if data.heart_rate is not None:
            if 60 <= data.heart_rate <= 80:
                score += 0.5
            elif data.heart_rate > 100 or data.heart_rate < 50:
                score -= 0.5
        
        # 心率变异性分析
        if data.heart_rate_variability is not None:
            if data.heart_rate_variability > 50:
                score += 0.3
        
        # 皮肤电导率分析（压力指标）
        if data.skin_conductance is not None:
            if data.skin_conductance < 5:
                score += 0.3
            elif data.skin_conductance > 15:
                score -= 0.3
        
        # 肌肉张力分析
        if data.muscle_tension is not None:
            if data.muscle_tension < 3:
                score += 0.2
            elif data.muscle_tension > 7:
                score -= 0.4
        
        # 面部表情分析
        if data.facial_expression:
            if data.facial_expression in ["relaxed", "happy", "neutral"]:
                score += 0.4
            elif data.facial_expression in ["tense", "painful", "frowning"]:
                score -= 0.6
        
        if score >= 0.5:
            return ComfortLevel.VERY_COMFORTABLE
        elif score >= 0.1:
            return ComfortLevel.COMFORTABLE
        elif score <= -0.5:
            return ComfortLevel.VERY_UNCOMFORTABLE
        elif score <= -0.1:
            return ComfortLevel.UNCOMFORTABLE
        else:
            return ComfortLevel.NEUTRAL
    
    def _comfort_to_adjustment(self, comfort: ComfortLevel) -> float:
        """将舒适度等级转换为压力调整值"""
        adjustments = {
            ComfortLevel.VERY_UNCOMFORTABLE: -0.3,
            ComfortLevel.UNCOMFORTABLE: -0.15,
            ComfortLevel.NEUTRAL: 0.0,
            ComfortLevel.COMFORTABLE: 0.05,
            ComfortLevel.VERY_COMFORTABLE: 0.1
        }
        return adjustments.get(comfort, 0.0)
    
    def process_feedback(self, feedback: UserFeedback):
        """处理用户反馈并调整压力"""
        self.feedback_history.append(feedback)
        self.control_state.feedback_window.append(feedback)
        
        if self.current_profile:
            self.current_profile.feedback_history.append(feedback)
            self.current_profile.updated_at = time.time()
            
            # 学习并更新用户偏好
            if self.adaptation_enabled:
                self._learn_from_feedback(feedback)
        
        # 检查是否需要触发警报
        if feedback.comfort_level in [ComfortLevel.UNCOMFORTABLE, ComfortLevel.VERY_UNCOMFORTABLE]:
            if self.comfort_alert_callback:
                alert_msg = f"检测到不适反馈: {feedback.comments or '无详细说明'}"
                self.comfort_alert_callback(feedback.comfort_level, alert_msg)
        
        # 调整目标压力
        self._adjust_target_pressure(feedback)
    
    def _learn_from_feedback(self, feedback: UserFeedback):
        """从反馈中学习用户偏好"""
        if not self.current_profile:
            return
        
        # 更新整体压力偏好
        adjustment = feedback.pressure_adjustment * self.learning_rate
        self.current_profile.overall_pressure_preference = np.clip(
            self.current_profile.overall_pressure_preference + adjustment,
            0.0,
            1.0
        )
        
        # 更新身体部位特定阈值
        if self.current_body_part and self.current_body_part in self.current_profile.body_part_thresholds:
            threshold = self.current_profile.body_part_thresholds[self.current_body_part]
            threshold.optimal_pressure = np.clip(
                threshold.optimal_pressure + adjustment,
                threshold.min_pressure,
                threshold.max_pressure
            )
        
        # 更新穴位特定偏好
        if feedback.acupoint:
            if feedback.acupoint not in self.current_profile.acupoint_preferences:
                self.current_profile.acupoint_preferences[feedback.acupoint] = {
                    'optimal_pressure': 0.5,
                    'feedback_count': 0
                }
            
            acupoint_pref = self.current_profile.acupoint_preferences[feedback.acupoint]
            acupoint_pref['optimal_pressure'] = np.clip(
                acupoint_pref['optimal_pressure'] + adjustment,
                0.1,
                0.9
            )
            acupoint_pref['feedback_count'] = acupoint_pref.get('feedback_count', 0) + 1
    
    def _adjust_target_pressure(self, feedback: UserFeedback):
        """根据反馈调整目标压力"""
        self.control_state.adjustment_in_progress = True
        
        # 计算调整量
        adjustment = feedback.pressure_adjustment
        adjustment = np.clip(adjustment, -self.max_adjustment_step, self.max_adjustment_step)
        
        # 应用调整
        new_target = self.control_state.target_pressure + adjustment
        new_target = np.clip(new_target, self.min_safe_pressure, self.max_safe_pressure)
        
        self.control_state.target_pressure = new_target
        self.control_state.last_feedback_time = feedback.timestamp
        
        print(f"🎛️  调整目标压力: {self.control_state.target_pressure:.2f} (调整量: {adjustment:.2f})")
        
        # 延迟重置调整状态
        time.sleep(0.1)
        self.control_state.adjustment_in_progress = False
    
    def get_recommended_pressure(self) -> float:
        """获取推荐的压力值"""
        return self.control_state.target_pressure
    
    def get_force_adjustment(self) -> float:
        """计算需要的压力调整量"""
        current = self.control_state.current_pressure
        target = self.control_state.target_pressure
        error = target - current
        
        # 简单的比例控制
        kp = 0.3
        adjustment = error * kp
        
        return adjustment
    
    def save_profile(self, user_id: str, filepath: Optional[str] = None) -> bool:
        """保存用户舒适度档案"""
        if user_id not in self.comfort_profiles:
            return False
        
        profile = self.comfort_profiles[user_id]
        
        if not filepath:
            filepath = f"comfort_profile_{user_id}.json"
        
        try:
            # 转换为可序列化的格式
            data = {
                'user_id': profile.user_id,
                'created_at': profile.created_at,
                'updated_at': profile.updated_at,
                'overall_pressure_preference': profile.overall_pressure_preference,
                'speed_preference': profile.speed_preference,
                'sensitivity_level': profile.sensitivity_level,
                'body_part_thresholds': {
                    k: {
                        'min_pressure': v.min_pressure,
                        'optimal_pressure': v.optimal_pressure,
                        'max_pressure': v.max_pressure,
                        'body_part': v.body_part,
                        'technique': v.technique
                    }
                    for k, v in profile.body_part_thresholds.items()
                },
                'acupoint_preferences': profile.acupoint_preferences,
                'feedback_history': [
                    {
                        'feedback_type': f.feedback_type.value,
                        'comfort_level': f.comfort_level.value,
                        'pressure_adjustment': f.pressure_adjustment,
                        'comments': f.comments,
                        'timestamp': f.timestamp,
                        'acupoint': f.acupoint,
                        'technique': f.technique
                    }
                    for f in profile.feedback_history[-50:]  # 只保存最近50条
                ],
                'learned_parameters': profile.learned_parameters,
                'special_needs': profile.special_needs,
                'has_disability': profile.has_disability
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            print(f"💾 舒适度档案已保存: {filepath}")
            return True
        except Exception as e:
            print(f"❌ 保存档案失败: {e}")
            return False
    
    def load_profile(self, user_id: str, filepath: Optional[str] = None) -> Optional[UserComfortProfile]:
        """加载用户舒适度档案"""
        if not filepath:
            filepath = f"comfort_profile_{user_id}.json"
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 重建档案对象
            profile = UserComfortProfile(
                user_id=data['user_id'],
                created_at=data['created_at'],
                updated_at=data['updated_at'],
                overall_pressure_preference=data.get('overall_pressure_preference', 0.5),
                speed_preference=data.get('speed_preference', 0.5),
                sensitivity_level=data.get('sensitivity_level', 0.5),
                special_needs=data.get('special_needs', []),
                has_disability=data.get('has_disability', False)
            )
            
            # 重建身体部位阈值
            for k, v in data.get('body_part_thresholds', {}).items():
                profile.body_part_thresholds[k] = ComfortThreshold(
                    min_pressure=v['min_pressure'],
                    optimal_pressure=v['optimal_pressure'],
                    max_pressure=v['max_pressure'],
                    body_part=v['body_part'],
                    technique=v.get('technique')
                )
            
            profile.acupoint_preferences = data.get('acupoint_preferences', {})
            profile.learned_parameters = data.get('learned_parameters', {})
            
            self.comfort_profiles[user_id] = profile
            self.current_profile = profile
            print(f"📂 舒适度档案已加载: {user_id}")
            return profile
        except FileNotFoundError:
            print(f"⚠️ 未找到档案文件，创建新档案")
            return self.load_or_create_profile(user_id)
        except Exception as e:
            print(f"❌ 加载档案失败: {e}")
            return None
    
    def get_system_report(self) -> Dict[str, Any]:
        """获取系统状态报告"""
        report = {
            'timestamp': time.time(),
            'control_state': {
                'current_pressure': self.control_state.current_pressure,
                'target_pressure': self.control_state.target_pressure,
                'stability_score': self.control_state.stability_score,
                'adjustment_in_progress': self.control_state.adjustment_in_progress
            },
            'context': {
                'acupoint': self.current_acupoint,
                'technique': self.current_technique,
                'body_part': self.current_body_part
            },
            'history_stats': {
                'pressure_readings': len(self.pressure_history),
                'biometric_samples': len(self.biometric_history),
                'feedback_count': len(self.feedback_history)
            }
        }
        
        if self.current_profile:
            report['profile'] = {
                'user_id': self.current_profile.user_id,
                'overall_pressure_preference': self.current_profile.overall_pressure_preference,
                'feedback_history_count': len(self.current_profile.feedback_history)
            }
        
        return report


def test_force_control_system():
    """测试力度控制系统"""
    print("="*70)
    print("          增强版力度控制与舒适度系统 - 测试程序")
    print("="*70)
    print()
    
    # 创建系统
    system = EnhancedForceControlSystem()
    
    # 加载用户档案
    profile = system.load_or_create_profile("test_user_001")
    print(f"👤 加载用户档案: {profile.user_id}")
    print(f"   初始压力偏好: {profile.overall_pressure_preference:.2f}")
    print()
    
    # 设置上下文
    system.set_current_context(
        acupoint="足三里",
        technique="揉按",
        body_part="腿部"
    )
    print(f"📍 设置按摩上下文:")
    print(f"   穴位: 足三里")
    print(f"   手法: 揉按")
    print(f"   部位: 腿部")
    print(f"   推荐压力: {system.get_recommended_pressure():.2f}")
    print()
    
    # 模拟压力传感器读数
    print("📊 模拟压力传感器读数...")
    for i in range(5):
        pressure = 0.4 + i * 0.05
        reading = PressureReading(
            timestamp=time.time(),
            pressure=pressure,
            position=(0.0, 0.0, 0.0),
            sensor_id="sensor_01"
        )
        system.update_pressure_reading(reading)
        time.sleep(0.1)
    
    # 模拟用户显式反馈
    print("\n💬 模拟用户反馈:")
    print("   用户说: '力度有点重，请稍微轻一点'")
    
    feedback = UserFeedback(
        feedback_type=FeedbackType.EXPLICIT,
        comfort_level=ComfortLevel.UNCOMFORTABLE,
        pressure_adjustment=-0.15,
        comments="力度有点重，请稍微轻一点",
        acupoint="足三里",
        technique="揉按"
    )
    system.process_feedback(feedback)
    
    print(f"   调整后推荐压力: {system.get_recommended_pressure():.2f}")
    print()
    
    # 模拟生物特征数据
    print("🔬 模拟生物特征数据（放松状态）:")
    bio_data = BiometricData(
        heart_rate=72,
        heart_rate_variability=60,
        skin_conductance=4,
        muscle_tension=2,
        respiratory_rate=12,
        facial_expression="relaxed"
    )
    system.update_biometric_data(bio_data)
    print()
    
    # 模拟多轮反馈学习
    print("📚 模拟多轮反馈学习过程...")
    for i in range(5):
        comfort = ComfortLevel.COMFORTABLE if i < 3 else ComfortLevel.VERY_COMFORTABLE
        feedback = UserFeedback(
            feedback_type=FeedbackType.IMPLICIT,
            comfort_level=comfort,
            pressure_adjustment=0.05,
            comments=f"第{i+1}轮反馈",
            acupoint="足三里"
        )
        system.process_feedback(feedback)
        time.sleep(0.1)
    
    print(f"   学习后压力偏好: {profile.overall_pressure_preference:.2f}")
    print()
    
    # 保存档案
    system.save_profile("test_user_001")
    print()
    
    # 显示系统报告
    print("📋 系统状态报告:")
    report = system.get_system_report()
    for key, value in report.items():
        if isinstance(value, dict):
            print(f"   {key}:")
            for k, v in value.items():
                print(f"     {k}: {v}")
        else:
            print(f"   {key}: {value}")
    
    print()
    print("="*70)
    print("          测试完成!")
    print("="*70)


if __name__ == "__main__":
    test_force_control_system()
