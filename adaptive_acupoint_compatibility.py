#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自适应穴位配伍算法模块

功能：
1. 构建中医经典穴位配伍知识图谱
2. 结合强化学习，优化个性化穴位组合
3. 设计治疗-反馈闭环，持续验证与优化方案
"""

import json
import os
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Tuple, Set
from collections import defaultdict
import random
from enum import Enum

# 穴位功效类型枚举
class AcupointEffectType(Enum):
    """穴位功效类型枚举"""
    QI_REGULATION = "理气"
    BLOOD_CIRCULATION = "活血"
    YIN_NOURISHMENT = "滋阴"
    YANG_WARMING = "温阳"
    DAMP_RESOLVING = "祛湿"
    HEAT_CLEARING = "清热"
    SPLEEN_STOMACH = "脾胃"
    LIVER_GALLBLADDER = "肝胆"
    HEART_KIDNEY = "心肾"
    LUNG_LARGE_INTESTINE = "肺大肠"
    PAIN_RELIEF = "止痛"
    CALMING = "安神"

# 穴位类
class Acupoint:
    """穴位类"""
    def __init__(self, name: str, meridian: str, effects: List[AcupointEffectType], indications: List[str], priority: float = 1.0):
        self.name = name
        self.meridian = meridian
        self.effects = effects
        self.indications = indications
        self.priority = priority
        self.compatibility_graph = defaultdict(float)  # 穴位配伍关系图

# 穴位配伍知识图谱
class AcupointCompatibilityKnowledgeGraph:
    """穴位配伍知识图谱"""
    
    def __init__(self):
        self.acupoints = {}  # 穴位字典
        self.compatibility_rules = {}  # 配伍规则
        self.meridian_acupoints = defaultdict(list)  # 经络-穴位映射
        self.effect_acupoints = defaultdict(list)  # 功效-穴位映射
        
        # 初始化知识图谱
        self._init_knowledge_graph()
    
    def _init_knowledge_graph(self):
        """初始化知识图谱"""
        # 添加穴位数据
        self._add_acupoints()
        
        # 添加配伍规则
        self._add_compatibility_rules()
        
        # 构建配伍关系图
        self._build_compatibility_graph()
    
    def _add_acupoints(self):
        """添加穴位数据"""
        acupoint_data = [
            {
                "name": "百会",
                "meridian": "督脉",
                "effects": [AcupointEffectType.CALMING, AcupointEffectType.QI_REGULATION],
                "indications": ["头痛", "眩晕", "失眠", "健忘", "中风"],
                "priority": 1.0
            },
            {
                "name": "风池",
                "meridian": "足少阳胆经",
                "effects": [AcupointEffectType.HEAT_CLEARING, AcupointEffectType.LIVER_GALLBLADDER],
                "indications": ["头痛", "眩晕", "感冒", "目赤肿痛", "颈项强痛"],
                "priority": 0.9
            },
            {
                "name": "足三里",
                "meridian": "足阳明胃经",
                "effects": [AcupointEffectType.SPLEEN_STOMACH, AcupointEffectType.QI_REGULATION],
                "indications": ["胃痛", "呕吐", "腹泻", "便秘", "下肢痿痹"],
                "priority": 1.0
            },
            {
                "name": "三阴交",
                "meridian": "足太阴脾经",
                "effects": [AcupointEffectType.YIN_NOURISHMENT, AcupointEffectType.BLOOD_CIRCULATION],
                "indications": ["月经不调", "失眠", "腹泻", "水肿", "下肢痿痹"],
                "priority": 0.9
            },
            {
                "name": "关元",
                "meridian": "任脉",
                "effects": [AcupointEffectType.YANG_WARMING, AcupointEffectType.QI_REGULATION],
                "indications": ["腹痛", "腹泻", "阳痿", "遗精", "月经不调"],
                "priority": 1.0
            },
            {
                "name": "气海",
                "meridian": "任脉",
                "effects": [AcupointEffectType.QI_REGULATION, AcupointEffectType.YANG_WARMING],
                "indications": ["腹痛", "腹泻", "乏力", "阳痿", "月经不调"],
                "priority": 0.9
            },
            {
                "name": "中脘",
                "meridian": "任脉",
                "effects": [AcupointEffectType.SPLEEN_STOMACH, AcupointEffectType.DAMP_RESOLVING],
                "indications": ["胃痛", "呕吐", "腹泻", "便秘", "黄疸"],
                "priority": 0.9
            },
            {
                "name": "合谷",
                "meridian": "手阳明大肠经",
                "effects": [AcupointEffectType.HEAT_CLEARING, AcupointEffectType.PAIN_RELIEF],
                "indications": ["头痛", "牙痛", "咽喉肿痛", "目赤肿痛", "感冒"],
                "priority": 0.8
            },
            {
                "name": "太冲",
                "meridian": "足厥阴肝经",
                "effects": [AcupointEffectType.LIVER_GALLBLADDER, AcupointEffectType.BLOOD_CIRCULATION],
                "indications": ["头痛", "眩晕", "胁痛", "月经不调", "高血压"],
                "priority": 0.8
            },
            {
                "name": "肾俞",
                "meridian": "足太阳膀胱经",
                "effects": [AcupointEffectType.HEART_KIDNEY, AcupointEffectType.YANG_WARMING],
                "indications": ["腰痛", "遗精", "阳痿", "月经不调", "耳鸣"],
                "priority": 0.9
            },
            {
                "name": "脾俞",
                "meridian": "足太阳膀胱经",
                "effects": [AcupointEffectType.SPLEEN_STOMACH, AcupointEffectType.DAMP_RESOLVING],
                "indications": ["胃痛", "腹泻", "呕吐", "水肿", "乏力"],
                "priority": 0.8
            },
            {
                "name": "肺俞",
                "meridian": "足太阳膀胱经",
                "effects": [AcupointEffectType.LUNG_LARGE_INTESTINE, AcupointEffectType.HEAT_CLEARING],
                "indications": ["咳嗽", "气喘", "感冒", "盗汗", "皮肤瘙痒"],
                "priority": 0.8
            }
        ]
        
        # 添加穴位到字典
        for data in acupoint_data:
            acupoint = Acupoint(
                name=data["name"],
                meridian=data["meridian"],
                effects=data["effects"],
                indications=data["indications"],
                priority=data["priority"]
            )
            self.acupoints[data["name"]] = acupoint
            self.meridian_acupoints[data["meridian"]].append(acupoint)
            
            # 功效-穴位映射
            for effect in data["effects"]:
                self.effect_acupoints[effect].append(acupoint)
    
    def _add_compatibility_rules(self):
        """添加配伍规则"""
        # 经典配伍规则
        self.compatibility_rules = {
            ("百会", "风池"): {
                "synergy_score": 0.9,
                "effect": "协同增效，增强醒脑开窍作用",
                "indications": ["头痛", "眩晕", "失眠"],
                "source": "中医经典配伍"
            },
            ("足三里", "中脘"): {
                "synergy_score": 0.95,
                "effect": "协同增效，增强脾胃调理作用",
                "indications": ["胃痛", "呕吐", "腹泻"],
                "source": "中医经典配伍"
            },
            ("关元", "肾俞"): {
                "synergy_score": 0.9,
                "effect": "协同增效，增强补肾壮阳作用",
                "indications": ["阳痿", "遗精", "腰痛"],
                "source": "中医经典配伍"
            },
            ("三阴交", "太冲"): {
                "synergy_score": 0.85,
                "effect": "协同增效，增强疏肝理气、活血化瘀作用",
                "indications": ["月经不调", "痛经", "胁痛"],
                "source": "中医经典配伍"
            },
            ("合谷", "太冲"): {
                "synergy_score": 0.8,
                "effect": "开四关，调和气血，通经活络",
                "indications": ["头痛", "眩晕", "失眠", "痛经"],
                "source": "中医经典配伍"
            },
            ("气海", "足三里"): {
                "synergy_score": 0.85,
                "effect": "协同增效，增强补气健脾作用",
                "indications": ["乏力", "腹泻", "贫血"],
                "source": "中医经典配伍"
            },
            ("百会", "关元"): {
                "synergy_score": 0.75,
                "effect": "上下呼应，调和气血，平衡阴阳",
                "indications": ["失眠", "眩晕", "乏力"],
                "source": "中医经典配伍"
            },
            ("肺俞", "脾俞"): {
                "synergy_score": 0.8,
                "effect": "肺脾同治，增强补气健脾、宣肺止咳作用",
                "indications": ["咳嗽", "气喘", "乏力", "腹泻"],
                "source": "中医经典配伍"
            }
        }
    
    def _build_compatibility_graph(self):
        """构建配伍关系图"""
        # 初始化配伍关系
        for acupoint_name1 in self.acupoints:
            for acupoint_name2 in self.acupoints:
                if acupoint_name1 == acupoint_name2:
                    self.acupoints[acupoint_name1].compatibility_graph[acupoint_name2] = 1.0
                else:
                    # 检查是否有经典配伍规则
                    if (acupoint_name1, acupoint_name2) in self.compatibility_rules:
                        score = self.compatibility_rules[(acupoint_name1, acupoint_name2)]["synergy_score"]
                        self.acupoints[acupoint_name1].compatibility_graph[acupoint_name2] = score
                        self.acupoints[acupoint_name2].compatibility_graph[acupoint_name1] = score
                    else:
                        # 基于功效相似度计算配伍分数
                        score = self._calculate_effect_similarity(acupoint_name1, acupoint_name2)
                        self.acupoints[acupoint_name1].compatibility_graph[acupoint_name2] = score
                        self.acupoints[acupoint_name2].compatibility_graph[acupoint_name1] = score
    
    def _calculate_effect_similarity(self, acupoint_name1: str, acupoint_name2: str) -> float:
        """计算两个穴位的功效相似度"""
        acupoint1 = self.acupoints[acupoint_name1]
        acupoint2 = self.acupoints[acupoint_name2]
        
        # 计算功效交集
        common_effects = set(acupoint1.effects) & set(acupoint2.effects)
        
        # 计算功效相似度
        if not acupoint1.effects or not acupoint2.effects:
            return 0.5
        
        similarity = len(common_effects) / max(len(acupoint1.effects), len(acupoint2.effects))
        
        # 基于经络关系调整相似度
        if acupoint1.meridian == acupoint2.meridian:
            similarity *= 1.2
        
        return min(0.95, similarity)
    
    def get_compatibility_score(self, acupoint_name1: str, acupoint_name2: str) -> float:
        """获取两个穴位的配伍分数"""
        if acupoint_name1 not in self.acupoints or acupoint_name2 not in self.acupoints:
            return 0.0
        
        # 检查正向和反向的配伍规则
        if (acupoint_name1, acupoint_name2) in self.compatibility_rules:
            return self.compatibility_rules[(acupoint_name1, acupoint_name2)]["synergy_score"]
        elif (acupoint_name2, acupoint_name1) in self.compatibility_rules:
            return self.compatibility_rules[(acupoint_name2, acupoint_name1)]["synergy_score"]
        else:
            return self.acupoints[acupoint_name1].compatibility_graph[acupoint_name2]
    
    def get_recommended_acupoints(self, target_effects: List[AcupointEffectType], num_acupoints: int = 5) -> List[str]:
        """根据目标功效获取推荐穴位"""
        # 计算每个穴位的匹配度
        acupoint_scores = {}
        
        for acupoint_name, acupoint in self.acupoints.items():
            # 功效匹配度
            effect_match = len(set(acupoint.effects) & set(target_effects)) / len(target_effects) if target_effects else 0.5
            
            # 综合分数 = 功效匹配度 * 优先级
            total_score = effect_match * acupoint.priority
            acupoint_scores[acupoint_name] = total_score
        
        # 排序并返回前num_acupoints个穴位
        sorted_acupoints = sorted(acupoint_scores.items(), key=lambda x: x[1], reverse=True)[:num_acupoints]
        return [acupoint_name for acupoint_name, score in sorted_acupoints]
    
    def get_compatible_acupoint_set(self, base_acupoint: str, num_additional: int = 3) -> List[str]:
        """获取与基础穴位配伍的穴位集合"""
        if base_acupoint not in self.acupoints:
            return [base_acupoint]
        
        # 获取配伍分数
        compatibility_scores = self.acupoints[base_acupoint].compatibility_graph
        
        # 排序并返回前num_additional个最兼容的穴位
        sorted_acupoints = sorted(compatibility_scores.items(), key=lambda x: x[1], reverse=True)[1:num_additional+1]
        
        return [base_acupoint] + [acupoint_name for acupoint_name, score in sorted_acupoints]

# 强化学习智能体 - 自适应穴位配伍优化
class AcupointCompatibilityRLAgent:
    """自适应穴位配伍强化学习智能体"""
    
    def __init__(self, knowledge_graph: AcupointCompatibilityKnowledgeGraph):
        self.knowledge_graph = knowledge_graph
        self.state_space = list(self.knowledge_graph.acupoints.keys())
        self.action_space = list(self.knowledge_graph.acupoints.keys())
        self.n_states = len(self.state_space)
        self.n_actions = len(self.action_space)
        
        # Q表初始化
        self.q_table = np.zeros((self.n_states, self.n_actions))
        
        # 强化学习参数
        self.alpha = 0.1  # 学习率
        self.gamma = 0.9  # 折扣因子
        self.epsilon = 0.2  # 探索率
        self.max_steps = 10  # 最大步骤数
        
        # 治疗-反馈闭环数据
        self.treatment_feedback_data = []
    
    def get_state_index(self, state: str) -> int:
        """获取状态索引"""
        return self.state_space.index(state) if state in self.state_space else 0
    
    def get_action_index(self, action: str) -> int:
        """获取动作索引"""
        return self.action_space.index(action) if action in self.action_space else 0
    
    def choose_action(self, state: str, current_acupoints: List[str]) -> str:
        """选择动作"""
        state_idx = self.get_state_index(state)
        
        # epsilon-贪婪策略
        if random.uniform(0, 1) < self.epsilon:
            # 探索：随机选择一个未使用的穴位
            available_actions = [action for action in self.action_space if action not in current_acupoints]
            if available_actions:
                return random.choice(available_actions)
            else:
                return self.action_space[np.argmax(self.q_table[state_idx, :])]
        else:
            # 利用：选择Q值最大的动作
            q_values = self.q_table[state_idx, :].copy()
            
            # 排除已使用的穴位
            for acupoint in current_acupoints:
                if acupoint in self.action_space:
                    q_values[self.get_action_index(acupoint)] = -np.inf
            
            if np.all(q_values == -np.inf):
                return random.choice(self.action_space)
            
            return self.action_space[np.argmax(q_values)]
    
    def calculate_reward(self, acupoint_set: List[str], user_feedback: Dict[str, Any]) -> float:
        """计算奖励"""
        # 基础奖励：穴位配伍分数
        base_reward = self._calculate_compatibility_reward(acupoint_set)
        
        # 反馈奖励：用户反馈调整
        feedback_reward = self._calculate_feedback_reward(user_feedback)
        
        # 综合奖励
        total_reward = base_reward + feedback_reward
        
        return total_reward
    
    def _calculate_compatibility_reward(self, acupoint_set: List[str]) -> float:
        """计算穴位配伍奖励"""
        if len(acupoint_set) < 2:
            return 1.0
        
        # 计算所有穴位对的配伍分数
        total_score = 0.0
        num_pairs = 0
        
        for i in range(len(acupoint_set)):
            for j in range(i+1, len(acupoint_set)):
                score = self.knowledge_graph.get_compatibility_score(acupoint_set[i], acupoint_set[j])
                total_score += score
                num_pairs += 1
        
        return total_score / num_pairs if num_pairs > 0 else 1.0
    
    def _calculate_feedback_reward(self, user_feedback: Dict[str, Any]) -> float:
        """计算反馈奖励"""
        if not user_feedback:
            return 0.0
        
        # 简化的反馈奖励计算
        comfort_level = user_feedback.get("comfort_level", 0.5)
        effectiveness = user_feedback.get("effectiveness", 0.5)
        
        feedback_reward = (comfort_level + effectiveness) * 0.5
        
        return feedback_reward
    
    def learn(self, state: str, action: str, reward: float, next_state: str):
        """强化学习更新"""
        state_idx = self.get_state_index(state)
        action_idx = self.get_action_index(action)
        next_state_idx = self.get_state_index(next_state)
        
        # Q学习更新公式
        old_q = self.q_table[state_idx, action_idx]
        next_max_q = np.max(self.q_table[next_state_idx, :])
        
        self.q_table[state_idx, action_idx] = old_q + self.alpha * (reward + self.gamma * next_max_q - old_q)
    
    def optimize_acupoint_combination(self, initial_acupoint: str, target_effects: List[AcupointEffectType], user_feedback: Dict[str, Any] = None) -> List[str]:
        """优化穴位组合"""
        # 基于知识图谱获取初始推荐穴位
        recommended_acupoints = self.knowledge_graph.get_recommended_acupoints(target_effects, num_acupoints=8)
        
        # 如果初始穴位不在推荐列表中，添加进去
        if initial_acupoint not in recommended_acupoints:
            recommended_acupoints.insert(0, initial_acupoint)
        
        # 使用强化学习优化穴位组合
        current_state = initial_acupoint
        current_acupoints = [initial_acupoint]
        
        # 生成优化后的穴位组合
        for step in range(self.max_steps):
            # 选择下一个穴位
            next_action = self.choose_action(current_state, current_acupoints)
            
            # 添加到当前穴位组合
            if next_action not in current_acupoints:
                current_acupoints.append(next_action)
            
            # 计算奖励
            reward = self.calculate_reward(current_acupoints, user_feedback or {})
            
            # 更新Q表
            self.learn(current_state, next_action, reward, next_action)
            
            # 更新状态
            current_state = next_action
            
            # 如果穴位组合达到目标数量，停止
            if len(current_acupoints) >= 5:
                break
        
        # 保存治疗-反馈数据
        self._save_treatment_feedback(current_acupoints, target_effects, user_feedback)
        
        return current_acupoints
    
    def _save_treatment_feedback(self, acupoint_set: List[str], target_effects: List[AcupointEffectType], user_feedback: Dict[str, Any] = None):
        """保存治疗-反馈数据"""
        treatment_data = {
            "timestamp": datetime.now().isoformat(),
            "acupoint_set": acupoint_set,
            "target_effects": [effect.value for effect in target_effects],
            "user_feedback": user_feedback or {},
            "compatibility_score": self._calculate_compatibility_reward(acupoint_set)
        }
        
        self.treatment_feedback_data.append(treatment_data)
        
        # 如果数据量超过100，保存到文件
        if len(self.treatment_feedback_data) > 100:
            self._save_feedback_data_to_file()
    
    def _save_feedback_data_to_file(self):
        """保存反馈数据到文件"""
        file_path = "treatment_feedback_data.json"
        
        # 读取现有数据
        existing_data = []
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
        
        # 合并数据
        existing_data.extend(self.treatment_feedback_data)
        
        # 只保留最近500条数据
        if len(existing_data) > 500:
            existing_data = existing_data[-500:]
        
        # 保存到文件
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, ensure_ascii=False, indent=2)
        
        # 清空内存数据
        self.treatment_feedback_data = []
    
    def get_optimized_plan(self, user_profile: Dict[str, Any], target_effects: List[AcupointEffectType], num_plans: int = 3) -> List[Dict[str, Any]]:
        """获取优化后的治疗方案"""
        plans = []
        
        # 基于用户体质获取初始穴位
        initial_acupoint = self._get_initial_acupoint_by_constitution(user_profile.get("constitution_type", "平和质"))
        
        # 生成多个优化方案
        for i in range(num_plans):
            # 微调epsilon探索率，生成不同的方案
            original_epsilon = self.epsilon
            self.epsilon = 0.2 + i * 0.1  # 逐步增加探索率
            
            # 优化穴位组合
            acupoint_set = self.optimize_acupoint_combination(initial_acupoint, target_effects)
            
            # 计算方案评分
            plan_score = self.calculate_reward(acupoint_set, {})
            
            # 生成方案
            plan = {
                "plan_id": f"plan_{i+1}",
                "acupoint_set": acupoint_set,
                "target_effects": [effect.value for effect in target_effects],
                "plan_score": plan_score,
                "compatibility_score": self._calculate_compatibility_reward(acupoint_set),
                "timestamp": datetime.now().isoformat()
            }
            plans.append(plan)
            
            # 恢复原epsilon
            self.epsilon = original_epsilon
        
        # 按方案评分排序
        plans.sort(key=lambda x: x["plan_score"], reverse=True)
        
        return plans
    
    def _get_initial_acupoint_by_constitution(self, constitution_type: str) -> str:
        """根据体质获取初始穴位"""
        constitution_acupoint_map = {
            "平和质": "百会",
            "气虚质": "气海",
            "阳虚质": "关元",
            "阴虚质": "三阴交",
            "痰湿质": "足三里",
            "湿热质": "合谷",
            "血瘀质": "太冲",
            "气郁质": "太冲",
            "特禀质": "足三里"
        }
        
        return constitution_acupoint_map.get(constitution_type, "百会")
    
    def update_feedback(self, plan_id: str, user_feedback: Dict[str, Any]):
        """更新用户反馈"""
        # 这里简化实现，实际应根据plan_id找到对应的治疗方案并更新
        pass

# 自适应穴位配伍系统
class AdaptiveAcupointCompatibilitySystem:
    """自适应穴位配伍系统"""
    
    def __init__(self):
        # 初始化知识图谱
        self.knowledge_graph = AcupointCompatibilityKnowledgeGraph()
        
        # 初始化强化学习智能体
        self.rl_agent = AcupointCompatibilityRLAgent(self.knowledge_graph)
        
        # 治疗-反馈闭环管理
        self.treatment_feedback_manager = {
            "ongoing_treatments": {},
            "completed_treatments": [],
            "optimization_history": []
        }
    
    def generate_personalized_acupoint_combination(self, user_profile: Dict[str, Any], target_effects: List[str], num_plans: int = 3) -> List[Dict[str, Any]]:
        """生成个性化穴位组合"""
        # 转换目标功效为枚举类型
        effect_enums = []
        for effect_str in target_effects:
            try:
                effect_enum = AcupointEffectType(effect_str)
                effect_enums.append(effect_enum)
            except ValueError:
                # 忽略无效的功效类型
                continue
        
        if not effect_enums:
            # 默认功效
            effect_enums = [AcupointEffectType.QI_REGULATION, AcupointEffectType.CALMING]
        
        # 使用强化学习生成优化方案
        optimized_plans = self.rl_agent.get_optimized_plan(user_profile, effect_enums, num_plans=num_plans)
        
        # 添加到正在进行的治疗
        for plan in optimized_plans:
            self.treatment_feedback_manager["ongoing_treatments"][plan["plan_id"]] = plan
        
        return optimized_plans
    
    def update_treatment_feedback(self, plan_id: str, feedback: Dict[str, Any]):
        """更新治疗反馈"""
        if plan_id in self.treatment_feedback_manager["ongoing_treatments"]:
            # 更新治疗方案的反馈
            plan = self.treatment_feedback_manager["ongoing_treatments"][plan_id]
            plan["user_feedback"] = feedback
            plan["feedback_timestamp"] = datetime.now().isoformat()
            
            # 将治疗转移到已完成列表
            self.treatment_feedback_manager["completed_treatments"].append(plan)
            del self.treatment_feedback_manager["ongoing_treatments"][plan_id]
            
            # 使用反馈优化RL模型
            self._optimize_model_with_feedback(plan)
    
    def _optimize_model_with_feedback(self, completed_plan: Dict[str, Any]):
        """使用反馈优化模型"""
        # 提取优化历史
        optimization_data = {
            "plan_id": completed_plan["plan_id"],
            "acupoint_set": completed_plan["acupoint_set"],
            "target_effects": completed_plan["target_effects"],
            "user_feedback": completed_plan["user_feedback"],
            "compatibility_score": completed_plan["compatibility_score"],
            "plan_score": completed_plan["plan_score"],
            "timestamp": datetime.now().isoformat()
        }
        
        # 添加到优化历史
        self.treatment_feedback_manager["optimization_history"].append(optimization_data)
        
        # 这里可以添加更复杂的模型优化逻辑
        print(f"✅ 使用反馈优化模型: {completed_plan['plan_id']}")
    
    def get_treatment_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取治疗历史"""
        return self.treatment_feedback_manager["completed_treatments"][-limit:]
    
    def get_optimal_plan(self, user_profile: Dict[str, Any], target_effects: List[str]) -> Dict[str, Any]:
        """获取最优方案"""
        plans = self.generate_personalized_acupoint_combination(user_profile, target_effects, num_plans=5)
        return plans[0] if plans else {}

# 测试代码
if __name__ == "__main__":
    # 创建自适应穴位配伍系统
    compatibility_system = AdaptiveAcupointCompatibilitySystem()
    
    # 测试知识图谱功能
    print("🔍 测试知识图谱功能...")
    
    # 获取两个穴位的配伍分数
    compatibility_score = compatibility_system.knowledge_graph.get_compatibility_score("百会", "风池")
    print(f"百会与风池的配伍分数: {compatibility_score:.2f}")
    
    compatibility_score = compatibility_system.knowledge_graph.get_compatibility_score("足三里", "中脘")
    print(f"足三里与中脘的配伍分数: {compatibility_score:.2f}")
    
    # 获取推荐穴位
    recommended_acupoints = compatibility_system.knowledge_graph.get_recommended_acupoints(
        [AcupointEffectType.CALMING, AcupointEffectType.QI_REGULATION],
        num_acupoints=5
    )
    print(f"基于安神理气功效的推荐穴位: {recommended_acupoints}")
    
    # 测试强化学习优化
    print("\n🤖 测试强化学习优化...")
    
    # 用户配置文件
    user_profile = {
        "user_id": "test_user",
        "constitution_type": "气虚质",
        "age": 35,
        "gender": "男",
        "symptoms": ["失眠", "疲劳", "头痛"]
    }
    
    # 目标功效
    target_effects = ["安神", "理气", "滋阴"]
    
    # 生成个性化穴位组合
    optimized_plans = compatibility_system.generate_personalized_acupoint_combination(user_profile, target_effects, num_plans=3)
    
    # 打印优化方案
    for i, plan in enumerate(optimized_plans, 1):
        print(f"\n📋 优化方案 {i}:")
        print(f"   穴位组合: {plan['acupoint_set']}")
        print(f"   目标功效: {plan['target_effects']}")
        print(f"   方案评分: {plan['plan_score']:.2f}")
        print(f"   配伍分数: {plan['compatibility_score']:.2f}")
    
    # 模拟用户反馈
    print("\n📊 测试治疗-反馈闭环...")
    
    # 模拟用户反馈
    user_feedback = {
        "comfort_level": 0.8,
        "effectiveness": 0.75,
        "symptom_relief": {
            "失眠": 0.8,
            "疲劳": 0.7,
            "头痛": 0.6
        }
    }
    
    # 更新治疗反馈
    compatibility_system.update_treatment_feedback(optimized_plans[0]["plan_id"], user_feedback)
    
    # 获取治疗历史
    treatment_history = compatibility_system.get_treatment_history()
    print(f"治疗历史记录数: {len(treatment_history)}")
    
    # 生成更新后的最优方案
    updated_optimal_plan = compatibility_system.get_optimal_plan(user_profile, target_effects)
    print(f"\n🔝 更新后的最优方案: {updated_optimal_plan['acupoint_set']}")
    print(f"   方案评分: {updated_optimal_plan['plan_score']:.2f}")
    
    print("\n✅ 自适应穴位配伍算法测试完成！")
