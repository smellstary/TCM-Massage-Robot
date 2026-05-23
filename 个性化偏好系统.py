#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
个性化姿势偏好记忆系统
Personalized Pose Preference Memory System

记录、分析和学习用户的按摩姿势偏好，提供个性化建议和优化体验
"""

import time
import json
import os
import math
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field, asdict
from enum import Enum
from collections import defaultdict, deque
import statistics


class ComfortLevel(Enum):
    """舒适度等级"""
    VERY_UNCOMFORTABLE = 1
    UNCOMFORTABLE = 2
    ACCEPTABLE = 3
    COMFORTABLE = 4
    VERY_COMFORTABLE = 5


class SuccessRating(Enum):
    """成功度评级"""
    FAILED = 1
    POOR = 2
    FAIR = 3
    GOOD = 4
    EXCELLENT = 5


class PreferenceType(Enum):
    """偏好类型"""
    POSE_SELECTION = "姿势选择"
    DURATION_PREFERENCE = "持续时间偏好"
    DIFFICULTY_PREFERENCE = "难度偏好"
    BODY_REGION_FOCUS = "身体部位重点"
    TIME_OF_DAY = "使用时间段"
    SESSION_FREQUENCY = "使用频率"


@dataclass
class PoseSessionRecord:
    """姿势会话记录"""
    session_id: str
    timestamp: float
    pose_name: str
    duration: float
    comfort_level: ComfortLevel
    success_rating: SuccessRating
    corrections_needed: int
    overall_score: float
    body_regions_treated: List[str]
    user_feedback: str = ""
    session_context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PosePreference:
    """姿势偏好数据"""
    pose_name: str
    total_sessions: int = 0
    average_comfort: float = 0.0
    average_success: float = 0.0
    average_score: float = 0.0
    preferred_duration: float = 0.0
    comfort_trend: List[float] = field(default_factory=list)
    success_trend: List[float] = field(default_factory=list)
    last_used: float = 0.0
    usage_frequency: float = 0.0  # 每月使用次数
    user_rating: float = 0.0  # 用户主观评分
    body_regions: Dict[str, int] = field(default_factory=dict)  # 各部位使用频率
    contextual_preferences: Dict[str, float] = field(default_factory=dict)  # 情境偏好


@dataclass
class UserProfile:
    """用户档案"""
    user_id: str
    created_time: float
    total_sessions: int = 0
    total_duration: float = 0.0
    pose_preferences: Dict[str, PosePreference] = field(default_factory=dict)
    learning_patterns: Dict[str, Any] = field(default_factory=dict)
    achievements: List[str] = field(default_factory=list)
    behavioral_insights: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PersonalizedRecommendation:
    """个性化推荐"""
    pose_name: str
    recommendation_type: str
    confidence: float  # 0-1
    reasoning: str
    expected_comfort: float
    expected_success: float
    alternative_poses: List[str]
    special_notes: List[str]


class PersonalizedPreferenceEngine:
    """个性化偏好引擎"""
    
    def __init__(self, user_id: str = "default_user"):
        self.user_id = user_id
        self.user_profile = None
        self.session_records = []
        self.data_file = f"user_profile_{user_id}.json"
        self.load_user_profile()
        
        # 偏好学习参数
        self.learning_rate = 0.1
        self.decay_factor = 0.95  # 偏好衰减因子
        self.min_sessions_for_learning = 3
        
    def load_user_profile(self):
        """加载用户档案"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.user_profile = UserProfile(**data)
                    # 转换回PosePreference对象
                    for pose_name, pose_data in self.user_profile.pose_preferences.items():
                        self.user_profile.pose_preferences[pose_name] = PosePreference(**pose_data)
            else:
                self.user_profile = UserProfile(
                    user_id=self.user_id,
                    created_time=time.time()
                )
        except Exception as e:
            print(f"加载用户档案失败: {e}")
            self.user_profile = UserProfile(
                user_id=self.user_id,
                created_time=time.time()
            )
    
    def save_user_profile(self):
        """保存用户档案"""
        try:
            # 处理behavioral_insights中的defaultdict，转换为普通dict
            def convert_defaultdict(obj):
                """递归将defaultdict转换为普通dict"""
                if isinstance(obj, dict):
                    for k, v in obj.items():
                        obj[k] = convert_defaultdict(v)
                    return dict(obj)
                elif isinstance(obj, list):
                    return [convert_defaultdict(item) for item in obj]
                return obj
            
            # 先深拷贝用户档案，避免修改原始数据
            import copy
            user_profile_copy = copy.deepcopy(self.user_profile)
            
            # 转换所有defaultdict
            if hasattr(user_profile_copy, 'behavioral_insights'):
                user_profile_copy.behavioral_insights = convert_defaultdict(user_profile_copy.behavioral_insights)
            
            # 转换数据为可序列化格式
            profile_dict = asdict(user_profile_copy)
            
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(profile_dict, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存用户档案失败: {e}")
    
    def record_session(self, session_record: PoseSessionRecord):
        """记录姿势会话"""
        # 添加到会话记录
        self.session_records.append(session_record)
        
        # 更新用户档案统计
        self.user_profile.total_sessions += 1
        self.user_profile.total_duration += session_record.duration
        
        # 更新或创建姿势偏好
        if session_record.pose_name not in self.user_profile.pose_preferences:
            self.user_profile.pose_preferences[session_record.pose_name] = PosePreference(
                pose_name=session_record.pose_name
            )
        
        pose_pref = self.user_profile.pose_preferences[session_record.pose_name]
        
        # 更新基础统计
        pose_pref.total_sessions += 1
        pose_pref.last_used = session_record.timestamp
        
        # 更新舒适度和成功率
        old_comfort_avg = pose_pref.average_comfort
        old_success_avg = pose_pref.average_success
        old_score_avg = pose_pref.average_score
        
        # 使用移动平均更新
        pose_pref.average_comfort = self._update_average(
            old_comfort_avg, session_record.comfort_level.value, pose_pref.total_sessions
        )
        pose_pref.average_success = self._update_average(
            old_success_avg, session_record.success_rating.value, pose_pref.total_sessions
        )
        pose_pref.average_score = self._update_average(
            old_score_avg, session_record.overall_score, pose_pref.total_sessions
        )
        
        # 更新趋势
        pose_pref.comfort_trend.append(session_record.comfort_level.value)
        pose_pref.success_trend.append(session_record.success_rating.value)
        
        # 限制趋势长度
        if len(pose_pref.comfort_trend) > 20:
            pose_pref.comfort_trend = pose_pref.comfort_trend[-20:]
        if len(pose_pref.success_trend) > 20:
            pose_pref.success_trend = pose_pref.success_trend[-20:]
        
        # 更新使用频率
        self._update_usage_frequency(session_record.pose_name, session_record.timestamp)
        
        # 更新身体部位偏好
        for body_region in session_record.body_regions_treated:
            pose_pref.body_regions[body_region] = pose_pref.body_regions.get(body_region, 0) + 1
        
        # 更新情境偏好
        self._update_contextual_preferences(session_record)
        
        # 学习用户行为模式
        self._learn_behavioral_patterns(session_record)
        
        # 保存用户档案
        self.save_user_profile()
        
        print(f"📝 已记录会话: {session_record.pose_name} "
              f"(舒适度: {session_record.comfort_level.name}, "
              f"成功率: {session_record.success_rating.name})")
    
    def _update_average(self, old_avg: float, new_value: float, total_count: int) -> float:
        """更新平均值"""
        if total_count == 1:
            return new_value
        return old_avg + (new_value - old_avg) / total_count
    
    def _update_usage_frequency(self, pose_name: str, timestamp: float):
        """更新使用频率"""
        # 计算最近30天内的使用次数
        recent_sessions = [
            r for r in self.session_records 
            if r.pose_name == pose_name and timestamp - r.timestamp <= 30 * 24 * 3600
        ]
        
        frequency = len(recent_sessions) / 30.0  # 每月使用次数
        self.user_profile.pose_preferences[pose_name].usage_frequency = frequency
    
    def _update_contextual_preferences(self, session_record: PoseSessionRecord):
        """更新情境偏好"""
        pose_pref = self.user_profile.pose_preferences[session_record.pose_name]
        
        # 时间段偏好
        hour = time.localtime(session_record.timestamp).tm_hour
        time_period = self._get_time_period(hour)
        pose_pref.contextual_preferences[time_period] = pose_pref.contextual_preferences.get(time_period, 0) + 1
        
        # 持续时间偏好
        duration_category = self._categorize_duration(session_record.duration)
        pose_pref.preferred_duration = self._update_average(
            pose_pref.preferred_duration, duration_category, pose_pref.total_sessions
        )
        
        # 难度偏好
        difficulty = self._assess_session_difficulty(session_record)
        difficulty_key = f"difficulty_{difficulty}"
        pose_pref.contextual_preferences[difficulty_key] = pose_pref.contextual_preferences.get(difficulty_key, 0) + 1
    
    def _get_time_period(self, hour: int) -> str:
        """获取时间段"""
        if 6 <= hour < 12:
            return "上午"
        elif 12 <= hour < 18:
            return "下午"
        elif 18 <= hour < 22:
            return "晚上"
        else:
            return "深夜"
    
    def _categorize_duration(self, duration: float) -> float:
        """持续时间分类"""
        if duration < 300:  # 5分钟
            return 1  # 短时间
        elif duration < 900:  # 15分钟
            return 2  # 中短时间
        elif duration < 1800:  # 30分钟
            return 3  # 中等时间
        elif duration < 3600:  # 1小时
            return 4  # 长时间
        else:
            return 5  # 超长时间
    
    def _assess_session_difficulty(self, session_record: PoseSessionRecord) -> int:
        """评估会话难度"""
        difficulty_score = 0
        
        # 基于纠正次数
        if session_record.corrections_needed > 5:
            difficulty_score += 3
        elif session_record.corrections_needed > 2:
            difficulty_score += 2
        elif session_record.corrections_needed > 0:
            difficulty_score += 1
        
        # 基于成功率
        if session_record.success_rating == SuccessRating.FAILED:
            difficulty_score += 2
        elif session_record.success_rating == SuccessRating.POOR:
            difficulty_score += 1
        
        # 基于得分
        if session_record.overall_score < 60:
            difficulty_score += 2
        elif session_record.overall_score < 75:
            difficulty_score += 1
        
        return min(difficulty_score, 5)  # 最大难度为5
    
    def _learn_behavioral_patterns(self, session_record: PoseSessionRecord):
        """学习用户行为模式"""
        # 学习时间模式
        hour = time.localtime(session_record.timestamp).tm_hour
        day_of_week = time.localtime(session_record.timestamp).tm_wday
        
        if "time_patterns" not in self.user_profile.behavioral_insights:
            self.user_profile.behavioral_insights["time_patterns"] = {
                "hour_distribution": defaultdict(int),
                "day_distribution": defaultdict(int)
            }
        
        self.user_profile.behavioral_insights["time_patterns"]["hour_distribution"][str(hour)] += 1
        self.user_profile.behavioral_insights["time_patterns"]["day_distribution"][str(day_of_week)] += 1
        
        # 学习持续时间偏好
        if "duration_preferences" not in self.user_profile.behavioral_insights:
            self.user_profile.behavioral_insights["duration_preferences"] = []
        
        self.user_profile.behavioral_insights["duration_preferences"].append(session_record.duration)
        
        # 保持最近100条记录
        if len(self.user_profile.behavioral_insights["duration_preferences"]) > 100:
            self.user_profile.behavioral_insights["duration_preferences"] = \
                self.user_profile.behavioral_insights["duration_preferences"][-100:]
    
    def generate_personalized_recommendations(self, context: Optional[Dict] = None) -> List[PersonalizedRecommendation]:
        """生成个性化推荐"""
        recommendations = []
        
        # 获取所有姿势偏好
        pose_preferences = list(self.user_profile.pose_preferences.values())
        
        if not pose_preferences:
            # 新用户，提供基础推荐
            basic_poses = ["坐姿挺直", "仰卧位", "俯卧位"]
            for pose in basic_poses:
                recommendations.append(PersonalizedRecommendation(
                    pose_name=pose,
                    recommendation_type="新手推荐",
                    confidence=0.7,
                    reasoning="适合初学者的基础姿势",
                    expected_comfort=3.5,
                    expected_success=3.0,
                    alternative_poses=[],
                    special_notes=["建议从简单姿势开始练习"]
                ))
            return recommendations
        
        # 分析用户偏好
        for pose_pref in pose_preferences:
            if pose_pref.total_sessions < self.min_sessions_for_learning:
                continue
            
            # 计算推荐置信度
            confidence = self._calculate_recommendation_confidence(pose_pref)
            
            # 基于上下文的推荐
            reasoning, expected_comfort, expected_success = self._analyze_pose_suitability(
                pose_pref, context or {}
            )
            
            # 生成推荐
            recommendation = PersonalizedRecommendation(
                pose_name=pose_pref.pose_name,
                recommendation_type="个性化推荐",
                confidence=confidence,
                reasoning=reasoning,
                expected_comfort=expected_comfort,
                expected_success=expected_success,
                alternative_poses=self._find_alternative_poses(pose_pref),
                special_notes=self._generate_special_notes(pose_pref)
            )
            
            recommendations.append(recommendation)
        
        # 按置信度排序
        recommendations.sort(key=lambda x: x.confidence, reverse=True)
        
        # 返回前5个推荐
        return recommendations[:5]
    
    def _calculate_recommendation_confidence(self, pose_pref: PosePreference) -> float:
        """计算推荐置信度"""
        confidence = 0.0
        
        # 基于使用频率 (40%)
        max_frequency = max([p.usage_frequency for p in self.user_profile.pose_preferences.values()])
        if max_frequency > 0:
            frequency_score = pose_pref.usage_frequency / max_frequency
            confidence += frequency_score * 0.4
        
        # 基于平均评分 (30%)
        confidence += (pose_pref.average_comfort / 5.0) * 0.15
        confidence += (pose_pref.average_success / 5.0) * 0.15
        
        # 基于最近使用 (20%)
        if self.user_profile.total_sessions > 0:
            recent_usage = self._calculate_recent_usage(pose_pref.pose_name)
            confidence += recent_usage * 0.2
        
        # 基于趋势 (10%)
        trend_score = self._analyze_trend(pose_pref)
        confidence += trend_score * 0.1
        
        return min(confidence, 1.0)
    
    def _calculate_recent_usage(self, pose_name: str) -> float:
        """计算最近使用情况"""
        recent_sessions = [
            r for r in self.session_records[-10:]  # 最近10次会话
            if r.pose_name == pose_name
        ]
        return len(recent_sessions) / 10.0
    
    def _analyze_trend(self, pose_pref: PosePreference) -> float:
        """分析趋势"""
        if len(pose_pref.comfort_trend) < 3:
            return 0.5
        
        # 分析舒适度趋势
        recent_comfort = pose_pref.comfort_trend[-3:]
        comfort_trend = (recent_comfort[-1] - recent_comfort[0]) / len(recent_comfort)
        
        # 分析成功率趋势
        recent_success = pose_pref.success_trend[-3:]
        success_trend = (recent_success[-1] - recent_success[0]) / len(recent_success)
        
        # 综合趋势得分
        trend_score = (comfort_trend + success_trend) / 2
        return max(0, min(1, (trend_score + 1) / 2))  # 归一化到0-1
    
    def _analyze_pose_suitability(self, pose_pref: PosePreference, context: Dict) -> Tuple[str, float, float]:
        """分析姿势适用性"""
        reasoning_parts = []
        expected_comfort = pose_pref.average_comfort
        expected_success = pose_pref.average_success
        
        # 基于舒适度分析
        if expected_comfort >= 4.0:
            reasoning_parts.append("舒适度表现优秀")
        elif expected_comfort >= 3.0:
            reasoning_parts.append("舒适度表现良好")
        else:
            reasoning_parts.append("舒适度需要改善")
            expected_comfort *= 0.9  # 调整期望值
        
        # 基于成功率分析
        if expected_success >= 4.0:
            reasoning_parts.append("成功率高")
        elif expected_success >= 3.0:
            reasoning_parts.append("成功率稳定")
        else:
            reasoning_parts.append("成功率较低")
            expected_success *= 0.9
        
        # 基于使用频率分析
        if pose_pref.usage_frequency >= 2.0:  # 每月2次以上
            reasoning_parts.append("使用频率高，用户熟悉")
        elif pose_pref.usage_frequency >= 0.5:
            reasoning_parts.append("偶尔使用")
        else:
            reasoning_parts.append("较少使用，建议重新熟悉")
        
        # 基于时间上下文
        current_hour = time.localtime().tm_hour
        time_period = self._get_time_period(current_hour)
        if time_period in pose_pref.contextual_preferences:
            time_preference = pose_pref.contextual_preferences[time_period]
            total_contextual = sum(pose_pref.contextual_preferences.values())
            if time_preference / total_contextual > 0.3:
                reasoning_parts.append(f"适合在{time_period}使用")
        
        return "；".join(reasoning_parts), expected_comfort, expected_success
    
    def _find_alternative_poses(self, pose_pref: PosePreference) -> List[str]:
        """找到替代姿势"""
        # 基于身体部位相似性找到替代姿势
        alternatives = []
        
        # 找到使用相同身体部位的姿势
        target_body_regions = set(pose_pref.body_regions.keys())
        
        for other_pose_name, other_pose_pref in self.user_profile.pose_preferences.items():
            if other_pose_name == pose_pref.pose_name:
                continue
            
            # 计算身体部位重叠度
            other_regions = set(other_pose_pref.body_regions.keys())
            overlap = len(target_body_regions & other_regions)
            total_regions = len(target_body_regions | other_regions)
            
            if total_regions > 0 and overlap / total_regions > 0.5:  # 50%以上重叠
                alternatives.append(other_pose_name)
        
        # 如果没有找到相似姿势，提供基础替代
        if not alternatives:
            alternatives = ["坐姿挺直", "仰卧位"]
        
        return alternatives[:3]  # 返回最多3个替代姿势
    
    def _generate_special_notes(self, pose_pref: PosePreference) -> List[str]:
        """生成特殊提示"""
        notes = []
        
        # 基于舒适度趋势
        if len(pose_pref.comfort_trend) >= 3:
            recent_trend = pose_pref.comfort_trend[-1] - pose_pref.comfort_trend[-3]
            if recent_trend > 0.5:
                notes.append("舒适度正在提升，建议保持当前练习频率")
            elif recent_trend < -0.5:
                notes.append("舒适度有所下降，建议检查姿势是否需要调整")
        
        # 基于使用频率
        if pose_pref.usage_frequency < 0.5:
            notes.append("建议增加练习频率以保持熟练度")
        elif pose_pref.usage_frequency > 5.0:
            notes.append("使用频率较高，注意适度休息")
        
        # 基于持续时间偏好
        if pose_pref.preferred_duration > 0:
            duration_hours = pose_pref.preferred_duration / 5.0  # 转换回实际时间
            if duration_hours < 2:
                notes.append("偏好短时间练习，适合日常快速保健")
            elif duration_hours > 4:
                notes.append("偏好长时间练习，适合深度调理")
        
        # 基于身体部位重点
        top_regions = sorted(pose_pref.body_regions.items(), key=lambda x: x[1], reverse=True)[:2]
        if top_regions:
            regions_str = "、".join([region for region, _ in top_regions])
            notes.append(f"重点关注身体部位：{regions_str}")
        
        return notes
    
    def analyze_learning_progress(self) -> Dict[str, Any]:
        """分析学习进度"""
        analysis = {
            "overview": {
                "total_sessions": self.user_profile.total_sessions,
                "total_duration_hours": round(self.user_profile.total_duration / 3600, 2),
                "poses_learned": len(self.user_profile.pose_preferences),
                "average_session_duration": round(self.user_profile.total_duration / max(self.user_profile.total_sessions, 1) / 60, 1)
            },
            "pose_performance": {},
            "learning_trends": {},
            "achievements": [],
            "recommendations": []
        }
        
        # 分析各姿势表现
        for pose_name, pose_pref in self.user_profile.pose_preferences.items():
            if pose_pref.total_sessions >= self.min_sessions_for_learning:
                analysis["pose_performance"][pose_name] = {
                    "sessions": pose_pref.total_sessions,
                    "comfort_score": round(pose_pref.average_comfort, 1),
                    "success_score": round(pose_pref.average_success, 1),
                    "overall_score": round(pose_pref.average_score, 1),
                    "frequency_per_month": round(pose_pref.usage_frequency, 1),
                    "trend": self._get_trend_description(pose_pref)
                }
        
        # 学习趋势分析
        if len(self.session_records) >= 10:
            recent_sessions = self.session_records[-10:]
            early_sessions = self.session_records[:10]
            
            recent_avg_score = statistics.mean([s.overall_score for s in recent_sessions])
            early_avg_score = statistics.mean([s.overall_score for s in early_sessions])
            
            improvement = recent_avg_score - early_avg_score
            analysis["learning_trends"]["score_improvement"] = round(improvement, 1)
            analysis["learning_trends"]["trend_direction"] = "提升" if improvement > 2 else "稳定" if improvement > -2 else "下降"
        
        # 成就系统
        analysis["achievements"] = self._calculate_achievements()
        
        # 个性化建议
        analysis["recommendations"] = self._generate_learning_recommendations()
        
        return analysis
    
    def _get_trend_description(self, pose_pref: PosePreference) -> str:
        """获取趋势描述"""
        if len(pose_pref.comfort_trend) < 3:
            return "数据不足"
        
        recent_comfort = pose_pref.comfort_trend[-3:]
        trend = recent_comfort[-1] - recent_comfort[0]
        
        if trend > 0.5:
            return "持续改善"
        elif trend > 0:
            return "稳步提升"
        elif trend > -0.5:
            return "保持稳定"
        else:
            return "需要改进"
    
    def _calculate_achievements(self) -> List[str]:
        """计算成就"""
        achievements = []
        
        # 会话数量成就
        if self.user_profile.total_sessions >= 1:
            achievements.append("初次体验")
        if self.user_profile.total_sessions >= 10:
            achievements.append("勤奋练习者")
        if self.user_profile.total_sessions >= 50:
            achievements.append("资深用户")
        if self.user_profile.total_sessions >= 100:
            achievements.append("按摩大师")
        
        # 持续时间成就
        total_hours = self.user_profile.total_duration / 3600
        if total_hours >= 1:
            achievements.append("累计1小时")
        if total_hours >= 10:
            achievements.append("累计10小时")
        if total_hours >= 50:
            achievements.append("累计50小时")
        
        # 姿势掌握成就
        poses_learned = len(self.user_profile.pose_preferences)
        if poses_learned >= 3:
            achievements.append("多姿势掌握")
        if poses_learned >= 5:
            achievements.append("姿势专家")
        
        # 表现成就
        for pose_pref in self.user_profile.pose_preferences.values():
            if pose_pref.average_comfort >= 4.5 and pose_pref.total_sessions >= 5:
                achievements.append(f"{pose_pref.pose_name}舒适大师")
            if pose_pref.average_success >= 4.5 and pose_pref.total_sessions >= 5:
                achievements.append(f"{pose_pref.pose_name}成功典范")
        
        return achievements
    
    def _generate_learning_recommendations(self) -> List[str]:
        """生成学习建议"""
        recommendations = []
        
        # 基于总会话数
        if self.user_profile.total_sessions < 5:
            recommendations.append("建议增加练习频率，熟能生巧")
        elif self.user_profile.total_sessions > 50:
            recommendations.append("练习已经很充分，可以尝试更复杂的姿势组合")
        
        # 基于平均会话时长
        avg_duration = self.user_profile.total_duration / max(self.user_profile.total_sessions, 1) / 60
        if avg_duration < 10:
            recommendations.append("可以适当延长单次练习时间，获得更好效果")
        elif avg_duration > 45:
            recommendations.append("练习时间较长，注意适当休息")
        
        # 基于姿势多样性
        poses_used = len(self.user_profile.pose_preferences)
        if poses_used < 3:
            recommendations.append("建议尝试更多不同类型的姿势")
        elif poses_used >= 5:
            recommendations.append("姿势种类很丰富，可以重点提升某些姿势的熟练度")
        
        # 基于表现分析
        high_performers = [name for name, pref in self.user_profile.pose_preferences.items() 
                          if pref.average_comfort >= 4.0 and pref.total_sessions >= 3]
        if high_performers:
            recommendations.append(f"您的优势姿势：{', '.join(high_performers[:2])}，可以重点发展")
        
        low_performers = [name for name, pref in self.user_profile.pose_preferences.items() 
                         if pref.average_comfort < 3.0 and pref.total_sessions >= 3]
        if low_performers:
            recommendations.append(f"需要加强的姿势：{', '.join(low_performers[:2])}，建议多练习")
        
        return recommendations
    
    def get_user_insights(self) -> Dict[str, Any]:
        """获取用户洞察"""
        insights = {
            "profile_summary": {
                "user_id": self.user_id,
                "member_since": time.strftime('%Y-%m-%d', time.localtime(self.user_profile.created_time)),
                "total_experience": f"{self.user_profile.total_sessions}次会话，{round(self.user_profile.total_duration/3600, 1)}小时"
            },
            "behavioral_patterns": {},
            "preference_rankings": {},
            "performance_insights": {}
        }
        
        # 行为模式分析
        if "time_patterns" in self.user_profile.behavioral_insights:
            time_patterns = self.user_profile.behavioral_insights["time_patterns"]
            
            # 找出最活跃的时间段
            hour_dist = time_patterns["hour_distribution"]
            if hour_dist:
                peak_hour = max(hour_dist.items(), key=lambda x: x[1])[0]
                insights["behavioral_patterns"]["peak_usage_hour"] = f"{peak_hour}:00"
            
            # 找出最活跃的星期
            day_dist = time_patterns["day_distribution"]
            if day_dist:
                peak_day = max(day_dist.items(), key=lambda x: x[1])[0]
                day_names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
                insights["behavioral_patterns"]["peak_usage_day"] = day_names[int(peak_day)]
        
        # 偏好排序
        pose_list = list(self.user_profile.pose_preferences.items())
        pose_list.sort(key=lambda x: x[1].average_comfort * x[1].average_success * x[1].usage_frequency, reverse=True)
        
        insights["preference_rankings"]["top_poses"] = [
            {
                "name": name,
                "comfort": round(pref.average_comfort, 1),
                "success": round(pref.average_success, 1),
                "frequency": round(pref.usage_frequency, 1)
            } for name, pref in pose_list[:5]
        ]
        
        # 表现洞察
        total_comfort = sum(pref.average_comfort for pref in self.user_profile.pose_preferences.values())
        total_success = sum(pref.average_success for pref in self.user_profile.pose_preferences.values())
        avg_poses = len(self.user_profile.pose_preferences)
        
        if avg_poses > 0:
            insights["performance_insights"]["overall_comfort_level"] = round(total_comfort / avg_poses, 1)
            insights["performance_insights"]["overall_success_rate"] = round(total_success / avg_poses, 1)
            
            if total_comfort / avg_poses >= 4.0:
                insights["performance_insights"]["comfort_rating"] = "优秀"
            elif total_comfort / avg_poses >= 3.0:
                insights["performance_insights"]["comfort_rating"] = "良好"
            else:
                insights["performance_insights"]["comfort_rating"] = "需要改进"
            
            if total_success / avg_poses >= 4.0:
                insights["performance_insights"]["success_rating"] = "优秀"
            elif total_success / avg_poses >= 3.0:
                insights["performance_insights"]["success_rating"] = "良好"
            else:
                insights["performance_insights"]["success_rating"] = "需要改进"
        
        return insights
    
    def export_user_data(self, filename: str = None) -> str:
        """导出用户数据"""
        if not filename:
            filename = f"user_data_export_{self.user_id}_{int(time.time())}.json"
        
        # 处理behavioral_insights中的defaultdict，转换为普通dict
        def convert_defaultdict(obj):
            """递归将defaultdict转换为普通dict"""
            if isinstance(obj, dict):
                for k, v in obj.items():
                    obj[k] = convert_defaultdict(v)
                return dict(obj)
            elif isinstance(obj, list):
                return [convert_defaultdict(item) for item in obj]
            return obj
        
        # 先深拷贝用户档案，避免修改原始数据
        import copy
        user_profile_copy = copy.deepcopy(self.user_profile)
        
        # 转换所有defaultdict
        if hasattr(user_profile_copy, 'behavioral_insights'):
            user_profile_copy.behavioral_insights = convert_defaultdict(user_profile_copy.behavioral_insights)
        
        export_data = {
            "export_time": time.strftime('%Y-%m-%d %H:%M:%S'),
            "user_profile": asdict(user_profile_copy),
            "session_records": [asdict(record) for record in self.session_records],
            "insights": self.get_user_insights()
        }
        
        # 处理不可序列化的类型
        for record in export_data["session_records"]:
            record["comfort_level"] = record["comfort_level"].name if hasattr(record["comfort_level"], 'name') else record["comfort_level"]
            record["success_rating"] = record["success_rating"].name if hasattr(record["success_rating"], 'name') else record["success_rating"]
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)
        
        return filename


def demo_personalized_system():
    """演示个性化系统"""
    print("🎯 演示个性化姿势偏好记忆系统")
    print("=" * 50)
    
    # 创建个性化引擎
    engine = PersonalizedPreferenceEngine("demo_user")
    
    # 模拟用户会话记录
    import random
    
    # 模拟会话数据
    poses = ["坐姿挺直", "俯卧位", "仰卧位", "侧卧位"]
    comfort_levels = list(ComfortLevel)
    success_ratings = list(SuccessRating)
    
    print("📝 模拟用户会话记录...")
    
    for i in range(20):  # 生成20个模拟会话
        pose = random.choice(poses)
        comfort = random.choice(comfort_levels)
        success = random.choice(success_ratings)
        
        # 模拟逐渐改善的趋势
        if i > 10:  # 后半段表现更好
            if comfort.value < 5:
                comfort = ComfortLevel(comfort.value + 1)
            if success.value < 5:
                success = SuccessRating(success.value + 1)
        
        session_record = PoseSessionRecord(
            session_id=f"session_{i+1}",
            timestamp=time.time() - (20-i) * 3600,  # 分布在最近20小时
            pose_name=pose,
            duration=random.uniform(300, 1800),  # 5-30分钟
            comfort_level=comfort,
            success_rating=success,
            corrections_needed=max(0, 5 - i//4),  # 纠正次数逐渐减少
            overall_score=comfort.value * 20 + success.value * 15 + random.uniform(-10, 10),
            body_regions_treated=random.sample(["头部", "肩颈", "背部", "腰部", "腿部"], 2),
            user_feedback=f"会话{i+1}反馈"
        )
        
        engine.record_session(session_record)
    
    print("\n📊 生成个性化推荐...")
    
    # 生成推荐
    recommendations = engine.generate_personalized_recommendations()
    
    print("\n🎯 个性化推荐结果:")
    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. {rec.pose_name}")
        print(f"   推荐类型: {rec.recommendation_type}")
        print(f"   置信度: {rec.confidence:.1%}")
        print(f"   推荐理由: {rec.reasoning}")
        print(f"   预期舒适度: {rec.expected_comfort:.1f}/5.0")
        print(f"   预期成功率: {rec.expected_success:.1f}/5.0")
        if rec.alternative_poses:
            print(f"   替代姿势: {', '.join(rec.alternative_poses)}")
        if rec.special_notes:
            print(f"   特别提示: {'; '.join(rec.special_notes)}")
    
    print("\n📈 学习进度分析...")
    
    # 学习进度分析
    progress = engine.analyze_learning_progress()
    
    print(f"\n📋 学习概览:")
    overview = progress["overview"]
    print(f"   总会话数: {overview['total_sessions']}")
    print(f"   总时长: {overview['total_duration_hours']}小时")
    print(f"   已学姿势: {overview['poses_learned']}个")
    print(f"   平均时长: {overview['average_session_duration']}分钟")
    
    if progress["pose_performance"]:
        print(f"\n🎯 各姿势表现:")
        for pose_name, performance in progress["pose_performance"].items():
            print(f"   {pose_name}: 舒适度{performance['comfort_score']}/5.0, "
                  f"成功率{performance['success_score']}/5.0, "
                  f"总体{performance['overall_score']}/100, "
                  f"趋势: {performance['trend']}")
    
    if progress["achievements"]:
        print(f"\n🏆 成就解锁: {', '.join(progress['achievements'])}")
    
    if progress["recommendations"]:
        print(f"\n💡 学习建议:")
        for rec in progress["recommendations"]:
            print(f"   • {rec}")
    
    print("\n🔍 用户洞察...")
    
    # 用户洞察
    insights = engine.get_user_insights()
    
    print(f"\n👤 用户档案:")
    profile = insights["profile_summary"]
    print(f"   用户ID: {profile['user_id']}")
    print(f"   加入时间: {profile['member_since']}")
    print(f"   总体体验: {profile['total_experience']}")
    
    if insights["behavioral_patterns"]:
        patterns = insights["behavioral_patterns"]
        print(f"\n📊 使用模式:")
        if "peak_usage_hour" in patterns:
            print(f"   活跃时段: {patterns['peak_usage_hour']}")
        if "peak_usage_day" in patterns:
            print(f"   活跃日期: {patterns['peak_usage_day']}")
    
    if insights["preference_rankings"]["top_poses"]:
        print(f"\n🥇 偏好排序:")
        for pose in insights["preference_rankings"]["top_poses"][:3]:
            print(f"   {pose['name']}: 舒适度{pose['comfort']}, "
                  f"成功率{pose['success']}, 频率{pose['frequency']}/月")
    
    if insights["performance_insights"]:
        perf = insights["performance_insights"]
        print(f"\n📈 表现评估:")
        print(f"   整体舒适度: {perf['overall_comfort_level']}/5.0 ({perf['comfort_rating']})")
        print(f"   整体成功率: {perf['overall_success_rate']}/5.0 ({perf['success_rating']})")
    
    print(f"\n💾 导出用户数据...")
    
    # 导出数据
    export_file = engine.export_user_data()
    print(f"✅ 用户数据已导出到: {export_file}")


if __name__ == "__main__":
    demo_personalized_system()