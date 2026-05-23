#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实时姿势监测与纠正模块
Real-time Pose Monitoring and Correction Module

提供实时的姿势检测、指导、纠正和反馈功能
"""

import time
import math
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
from collections import deque
import json
import os


class PoseStatus(Enum):
    """姿势状态"""
    CORRECT = "correct"
    NEEDS_ADJUSTMENT = "needs_adjustment"
    INCORRECT = "incorrect"
    UNKNOWN = "unknown"


class BodyRegion(Enum):
    """身体区域"""
    HEAD = "头部"
    NECK = "颈部"
    SHOULDERS = "肩部"
    BACK = "背部"
    ARMS = "手臂"
    HANDS = "手部"
    WAIST = "腰部"
    LEGS = "腿部"
    FEET = "足部"


class CorrectionType(Enum):
    """纠正类型"""
    POSITION = "位置调整"
    ALIGNMENT = "对齐调整"
    RELAXATION = "放松调整"
    STABILITY = "稳定性调整"


@dataclass
class PoseMetrics:
    """姿势度量指标"""
    head_angle: float = 0.0  # 头部角度 (度)
    shoulder_alignment: float = 0.0  # 肩部对齐度 (0-1)
    back_straightness: float = 0.0  # 背部挺直度 (0-1)
    arm_position: float = 0.0  # 手臂位置正确度 (0-1)
    leg_position: float = 0.0  # 腿部位置正确度 (0-1)
    overall_stability: float = 0.0  # 整体稳定性 (0-1)
    comfort_level: float = 0.0  # 舒适度 (0-1)
    timestamp: float = field(default_factory=time.time)


@dataclass
class CorrectionInstruction:
    """纠正指导"""
    body_region: BodyRegion
    correction_type: CorrectionType
    instruction_text: str
    urgency_level: int  # 1-5, 5最高
    expected_improvement: float
    verification_method: str


@dataclass
class PoseSession:
    """姿势会话记录"""
    session_id: str
    start_time: float
    pose_name: str
    metrics_history: List[PoseMetrics] = field(default_factory=list)
    corrections_given: List[CorrectionInstruction] = field(default_factory=list)
    duration: float = 0.0
    final_score: float = 0.0


class PoseCorrectionEngine:
    """姿势纠正引擎"""
    
    def __init__(self):
        self.session_history = []
        self.pose_thresholds = self._load_pose_thresholds()
        self.correction_strategies = self._load_correction_strategies()
        self.session_data_path = "pose_sessions.json"
        self.current_session = None
        
    def _load_pose_thresholds(self) -> Dict[str, Dict[str, float]]:
        """加载姿势阈值设置"""
        return {
            "坐姿挺直": {
                "head_angle_min": -10.0,
                "head_angle_max": 10.0,
                "shoulder_alignment_min": 0.8,
                "back_straightness_min": 0.7,
                "arm_position_min": 0.6,
                "overall_stability_min": 0.7
            },
            "俯卧位": {
                "head_angle_min": -5.0,
                "head_angle_max": 5.0,
                "back_straightness_min": 0.8,
                "arm_position_min": 0.7,
                "leg_position_min": 0.8,
                "overall_stability_min": 0.8
            },
            "仰卧位": {
                "head_angle_min": -5.0,
                "head_angle_max": 5.0,
                "back_straightness_min": 0.9,
                "arm_position_min": 0.6,
                "leg_position_min": 0.8,
                "overall_stability_min": 0.8
            },
            "侧卧位": {
                "head_angle_min": -15.0,
                "head_angle_max": 15.0,
                "shoulder_alignment_min": 0.7,
                "back_straightness_min": 0.6,
                "arm_position_min": 0.7,
                "leg_position_min": 0.8,
                "overall_stability_min": 0.7
            }
        }
    
    def _load_correction_strategies(self) -> Dict[str, Dict]:
        """加载纠正策略"""
        return {
            "head_angle": {
                "too_forward": {
                    "instruction": "请将头部向后收一些，下巴微收",
                    "body_region": BodyRegion.HEAD,
                    "correction_type": CorrectionType.POSITION,
                    "urgency": 3,
                    "expected_improvement": 0.3
                },
                "too_backward": {
                    "instruction": "请将头部稍微前倾，眼睛平视前方",
                    "body_region": BodyRegion.HEAD,
                    "correction_type": CorrectionType.POSITION,
                    "urgency": 3,
                    "expected_improvement": 0.3
                },
                "too_tilted": {
                    "instruction": "请保持头部正直，不要左右倾斜",
                    "body_region": BodyRegion.HEAD,
                    "correction_type": CorrectionType.ALIGNMENT,
                    "urgency": 2,
                    "expected_improvement": 0.2
                }
            },
            "shoulder_alignment": {
                "uneven": {
                    "instruction": "请调整肩膀位置，保持左右对称",
                    "body_region": BodyRegion.SHOULDERS,
                    "correction_type": CorrectionType.ALIGNMENT,
                    "urgency": 4,
                    "expected_improvement": 0.4
                },
                "too_raised": {
                    "instruction": "请放松肩膀，让它们自然下垂",
                    "body_region": BodyRegion.SHOULDERS,
                    "correction_type": CorrectionType.RELAXATION,
                    "urgency": 3,
                    "expected_improvement": 0.3
                }
            },
            "back_straightness": {
                "too_curved": {
                    "instruction": "请挺直背部，保持脊柱自然弯曲",
                    "body_region": BodyRegion.BACK,
                    "correction_type": CorrectionType.ALIGNMENT,
                    "urgency": 4,
                    "expected_improvement": 0.4
                },
                "too_stiff": {
                    "instruction": "请放松背部肌肉，保持自然姿态",
                    "body_region": BodyRegion.BACK,
                    "correction_type": CorrectionType.RELAXATION,
                    "urgency": 2,
                    "expected_improvement": 0.2
                }
            },
            "arm_position": {
                "incorrect": {
                    "instruction": "请调整手臂位置，放置在舒适的位置",
                    "body_region": BodyRegion.ARMS,
                    "correction_type": CorrectionType.POSITION,
                    "urgency": 2,
                    "expected_improvement": 0.3
                }
            },
            "leg_position": {
                "incorrect": {
                    "instruction": "请调整腿部位置，确保舒适和稳定",
                    "body_region": BodyRegion.LEGS,
                    "correction_type": CorrectionType.POSITION,
                    "urgency": 3,
                    "expected_improvement": 0.3
                }
            },
            "overall_stability": {
                "unstable": {
                    "instruction": "请调整整体姿势，增强稳定性",
                    "body_region": BodyRegion.WAIST,
                    "correction_type": CorrectionType.STABILITY,
                    "urgency": 5,
                    "expected_improvement": 0.5
                }
            }
        }
    
    def start_pose_session(self, pose_name: str) -> str:
        """开始姿势监测会话"""
        session_id = f"session_{int(time.time())}"
        self.current_session = PoseSession(
            session_id=session_id,
            start_time=time.time(),
            pose_name=pose_name
        )
        print(f"🎯 开始姿势监测会话: {pose_name}")
        print(f"会话ID: {session_id}")
        return session_id
    
    def analyze_pose(self, pose_metrics: PoseMetrics, pose_name: str) -> Tuple[PoseStatus, List[CorrectionInstruction]]:
        """分析姿势状态并生成纠正指导"""
        if pose_name not in self.pose_thresholds:
            return PoseStatus.UNKNOWN, []
        
        thresholds = self.pose_thresholds[pose_name]
        corrections = []
        status = PoseStatus.CORRECT
        
        # 检查各项指标
        issues_found = []
        
        # 头部角度检查
        if "head_angle_min" in thresholds and "head_angle_max" in thresholds:
            if not (thresholds["head_angle_min"] <= pose_metrics.head_angle <= thresholds["head_angle_max"]):
                issues_found.append("head_angle")
                if pose_metrics.head_angle > thresholds["head_angle_max"]:
                    issues_found.append("head_angle_too_forward")
                elif pose_metrics.head_angle < thresholds["head_angle_min"]:
                    issues_found.append("head_angle_too_backward")
        
        # 肩部对齐度检查
        if "shoulder_alignment_min" in thresholds:
            if pose_metrics.shoulder_alignment < thresholds["shoulder_alignment_min"]:
                issues_found.append("shoulder_alignment")
                if pose_metrics.shoulder_alignment < thresholds["shoulder_alignment_min"] * 0.7:
                    issues_found.append("shoulder_alignment_uneven")
        
        # 背部挺直度检查
        if "back_straightness_min" in thresholds:
            if pose_metrics.back_straightness < thresholds["back_straightness_min"]:
                issues_found.append("back_straightness")
                if pose_metrics.back_straightness < thresholds["back_straightness_min"] * 0.6:
                    issues_found.append("back_straightness_too_curved")
        
        # 手臂位置检查
        if "arm_position_min" in thresholds:
            if pose_metrics.arm_position < thresholds["arm_position_min"]:
                issues_found.append("arm_position")
        
        # 腿部位置检查
        if "leg_position_min" in thresholds:
            if pose_metrics.leg_position < thresholds["leg_position_min"]:
                issues_found.append("leg_position")
        
        # 整体稳定性检查
        if "overall_stability_min" in thresholds:
            if pose_metrics.overall_stability < thresholds["overall_stability_min"]:
                issues_found.append("overall_stability")
        
        # 生成纠正指导
        for issue in issues_found:
            correction = self._generate_correction(issue, pose_metrics)
            if correction:
                corrections.append(correction)
        
        # 确定姿势状态
        if corrections:
            high_urgency_corrections = [c for c in corrections if c.urgency_level >= 4]
            if high_urgency_corrections:
                status = PoseStatus.INCORRECT
            else:
                status = PoseStatus.NEEDS_ADJUSTMENT
        
        # 记录到当前会话
        if self.current_session:
            self.current_session.metrics_history.append(pose_metrics)
            self.current_session.corrections_given.extend(corrections)
        
        return status, corrections
    
    def _generate_correction(self, issue: str, pose_metrics: PoseMetrics) -> Optional[CorrectionInstruction]:
        """根据问题生成纠正指导"""
        for category, strategies in self.correction_strategies.items():
            if issue.startswith(category):
                for strategy_name, strategy in strategies.items():
                    if strategy_name in issue:
                        return CorrectionInstruction(
                            body_region=strategy["body_region"],
                            correction_type=strategy["correction_type"],
                            instruction_text=strategy["instruction"],
                            urgency_level=strategy["urgency"],
                            expected_improvement=strategy["expected_improvement"],
                            verification_method=f"检查{strategy['body_region'].value}位置"
                        )
        
        return None
    
    def generate_pose_feedback(self, pose_name: str, metrics: PoseMetrics, status: PoseStatus, 
                             corrections: List[CorrectionInstruction]) -> Dict[str, Any]:
        """生成姿势反馈信息"""
        feedback = {
            "pose_name": pose_name,
            "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
            "status": status.value,
            "overall_score": self._calculate_overall_score(metrics),
            "detailed_scores": {
                "head_angle": max(0, 100 - abs(metrics.head_angle) * 2),
                "shoulder_alignment": metrics.shoulder_alignment * 100,
                "back_straightness": metrics.back_straightness * 100,
                "arm_position": metrics.arm_position * 100,
                "leg_position": metrics.leg_position * 100,
                "overall_stability": metrics.overall_stability * 100,
                "comfort_level": metrics.comfort_level * 100
            },
            "corrections_needed": len(corrections),
            "corrections": [
                {
                    "body_region": c.body_region.value,
                    "correction_type": c.correction_type.value,
                    "instruction": c.instruction_text,
                    "urgency": c.urgency_level,
                    "expected_improvement": c.expected_improvement
                } for c in corrections
            ],
            "recommendations": self._generate_recommendations(status, corrections, metrics)
        }
        
        return feedback
    
    def _calculate_overall_score(self, metrics: PoseMetrics) -> float:
        """计算整体姿势得分"""
        weights = {
            "head_angle": 0.15,
            "shoulder_alignment": 0.20,
            "back_straightness": 0.25,
            "arm_position": 0.15,
            "leg_position": 0.15,
            "overall_stability": 0.10
        }
        
        # 标准化各项得分
        head_score = max(0, 100 - abs(metrics.head_angle) * 2)
        scores = {
            "head_angle": head_score,
            "shoulder_alignment": metrics.shoulder_alignment * 100,
            "back_straightness": metrics.back_straightness * 100,
            "arm_position": metrics.arm_position * 100,
            "leg_position": metrics.leg_position * 100,
            "overall_stability": metrics.overall_stability * 100
        }
        
        overall_score = sum(scores[key] * weights[key] for key in weights.keys())
        return round(overall_score, 1)
    
    def _generate_recommendations(self, status: PoseStatus, corrections: List[CorrectionInstruction], 
                                metrics: PoseMetrics) -> List[str]:
        """生成个性化建议"""
        recommendations = []
        
        if status == PoseStatus.CORRECT:
            recommendations.append("姿势保持得很好！继续保持当前状态。")
            if metrics.comfort_level > 0.8:
                recommendations.append("您的姿势非常舒适，可以开始按摩。")
        elif status == PoseStatus.NEEDS_ADJUSTMENT:
            recommendations.append("姿势需要小幅调整，请参考以下指导。")
            if len(corrections) == 1:
                recommendations.append("只有一个问题需要调整，调整后效果会更好。")
        elif status == PoseStatus.INCORRECT:
            recommendations.append("姿势需要重要调整，请认真按照指导进行调整。")
            recommendations.append("建议重新学习正确的姿势要领。")
        
        # 基于指标的特定建议
        if metrics.comfort_level < 0.5:
            recommendations.append("当前姿势可能不够舒适，建议寻找更舒适的体位。")
        
        if metrics.overall_stability < 0.6:
            recommendations.append("姿势稳定性不足，可能影响按摩效果。")
        
        if metrics.back_straightness < 0.6:
            recommendations.append("背部姿态需要改善，这对脊柱健康很重要。")
        
        return recommendations
    
    def end_pose_session(self) -> Dict[str, Any]:
        """结束姿势监测会话"""
        if not self.current_session:
            return {"error": "没有活跃的姿势会话"}
        
        self.current_session.duration = time.time() - self.current_session.start_time
        
        # 计算最终得分
        if self.current_session.metrics_history:
            latest_metrics = self.current_session.metrics_history[-1]
            self.current_session.final_score = self._calculate_overall_score(latest_metrics)
        
        # 保存会话数据
        self.session_history.append(self.current_session)
        self._save_session_data()
        
        # 生成会话总结
        summary = {
            "session_id": self.current_session.session_id,
            "pose_name": self.current_session.pose_name,
            "duration": round(self.current_session.duration, 2),
            "final_score": self.current_session.final_score,
            "corrections_given": len(self.current_session.corrections_given),
            "metrics_count": len(self.current_session.metrics_history),
            "improvement_trend": self._calculate_improvement_trend()
        }
        
        print(f"\n📊 姿势会话总结:")
        print(f"   持续时间: {summary['duration']:.1f}秒")
        print(f"   最终得分: {summary['final_score']:.1f}/100")
        print(f"   纠正次数: {summary['corrections_given']}")
        print(f"   数据点数: {summary['metrics_count']}")
        print(f"   改进趋势: {summary['improvement_trend']}")
        
        self.current_session = None
        return summary
    
    def _calculate_improvement_trend(self) -> str:
        """计算改进趋势"""
        if not self.current_session or len(self.current_session.metrics_history) < 3:
            return "数据不足"
        
        scores = [self._calculate_overall_score(m) for m in self.current_session.metrics_history]
        
        # 比较前半段和后半段的平均得分
        mid_point = len(scores) // 2
        early_avg = sum(scores[:mid_point]) / mid_point if mid_point > 0 else scores[0]
        late_avg = sum(scores[mid_point:]) / (len(scores) - mid_point)
        
        improvement = late_avg - early_avg
        
        if improvement > 5:
            return "显著改善 📈"
        elif improvement > 2:
            return "逐步改善 📊"
        elif improvement > -2:
            return "保持稳定 ➡️"
        elif improvement > -5:
            return "轻微下降 📉"
        else:
            return "需要改进 ⬇️"
    
    def _save_session_data(self):
        """保存会话数据"""
        try:
            # 准备保存的数据
            save_data = []
            for session in self.session_history[-20:]:  # 只保存最近20个会话
                session_dict = {
                    "session_id": session.session_id,
                    "start_time": session.start_time,
                    "pose_name": session.pose_name,
                    "duration": session.duration,
                    "final_score": session.final_score,
                    "metrics_history": [
                        {
                            "head_angle": m.head_angle,
                            "shoulder_alignment": m.shoulder_alignment,
                            "back_straightness": m.back_straightness,
                            "arm_position": m.arm_position,
                            "leg_position": m.leg_position,
                            "overall_stability": m.overall_stability,
                            "comfort_level": m.comfort_level,
                            "timestamp": m.timestamp
                        } for m in session.metrics_history
                    ],
                    "corrections_given": [
                        {
                            "body_region": c.body_region.value,
                            "correction_type": c.correction_type.value,
                            "instruction_text": c.instruction_text,
                            "urgency_level": c.urgency_level,
                            "expected_improvement": c.expected_improvement,
                            "verification_method": c.verification_method
                        } for c in session.corrections_given
                    ]
                }
                save_data.append(session_dict)
            
            with open(self.session_data_path, "w", encoding="utf-8") as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            print(f"保存会话数据失败: {e}")
    
    def simulate_pose_monitoring(self, pose_name: str, duration: int = 30) -> List[Dict]:
        """模拟姿势监测过程"""
        print(f"\n🎬 开始模拟姿势监测: {pose_name} (持续{duration}秒)")
        print("=" * 50)
        
        # 开始会话
        session_id = self.start_pose_session(pose_name)
        
        feedback_history = []
        
        # 模拟实时监测
        for i in range(duration):
            # 生成模拟的姿势数据
            time.sleep(1)  # 模拟实时间隔
            
            # 随着时间推移，姿势逐渐改善
            improvement_factor = i / duration
            
            # 生成模拟指标
            metrics = PoseMetrics(
                head_angle=np.random.normal(0, 5) * (1 - improvement_factor),
                shoulder_alignment=0.6 + 0.3 * improvement_factor + np.random.normal(0, 0.1),
                back_straightness=0.5 + 0.4 * improvement_factor + np.random.normal(0, 0.1),
                arm_position=0.7 + 0.2 * improvement_factor + np.random.normal(0, 0.1),
                leg_position=0.8 + 0.15 * improvement_factor + np.random.normal(0, 0.1),
                overall_stability=0.6 + 0.3 * improvement_factor + np.random.normal(0, 0.1),
                comfort_level=0.7 + 0.2 * improvement_factor + np.random.normal(0, 0.1)
            )
            
            # 分析姿势
            status, corrections = self.analyze_pose(metrics, pose_name)
            
            # 生成反馈
            feedback = self.generate_pose_feedback(pose_name, metrics, status, corrections)
            feedback_history.append(feedback)
            
            # 显示当前状态
            print(f"⏰ {i+1:2d}s | 得分: {feedback['overall_score']:5.1f} | 状态: {status.value}")
            
            # 显示纠正指导
            if corrections:
                high_priority = [c for c in corrections if c.urgency_level >= 4]
                if high_priority:
                    print(f"   ⚠️  重要调整: {high_priority[0].instruction_text}")
                elif corrections:
                    print(f"   📝 调整建议: {corrections[0].instruction_text}")
            
            # 每10秒显示详细状态
            if (i + 1) % 10 == 0:
                print(f"   📊 详细评分 - 头部:{feedback['detailed_scores']['head_angle']:.0f} "
                      f"肩部:{feedback['detailed_scores']['shoulder_alignment']:.0f} "
                      f"背部:{feedback['detailed_scores']['back_straightness']:.0f}")
        
        # 结束会话
        summary = self.end_pose_session()
        
        return feedback_history


def test_pose_monitoring():
    """测试姿势监测系统"""
    print("🧪 测试实时姿势监测与纠正系统")
    
    # 创建纠正引擎
    engine = PoseCorrectionEngine()
    
    # 测试不同姿势
    test_poses = ["坐姿挺直", "俯卧位", "仰卧位"]
    
    for pose in test_poses:
        print(f"\n🎯 测试姿势: {pose}")
        print("=" * 40)
        
        # 模拟监测过程
        feedback_history = engine.simulate_pose_monitoring(pose, duration=15)
        
        # 分析改进趋势
        if feedback_history:
            scores = [f['overall_score'] for f in feedback_history]
            print(f"\n📈 得分变化: {scores[0]:.1f} → {scores[-1]:.1f} "
                  f"(变化: {scores[-1] - scores[0]:+.1f})")
        
        print("\n" + "-" * 60)


if __name__ == "__main__":
    test_pose_monitoring()