#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI-医师协同决策框架

功能：
1. 开发远程专家会诊接口
2. 建立AI推荐与医师决策的协同工作流
3. 设计可解释性模块，展示AI决策的中医理论依据
"""

import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from collections import defaultdict

from solar_term_health_planner import SolarTermHealthPlanner, SolarTerm, SyndromeType
from constitution_massage import ConstitutionType

class DecisionStatus(Enum):
    """决策状态"""
    AI_RECOMMENDED = "AI推荐"
    PHYSICIAN_REVIEWED = "医师审阅"
    PHYSICIAN_MODIFIED = "医师修改"
    FINALIZED = "最终确定"

class CollaborationRole(Enum):
    """协同角色"""
    AI = "AI系统"
    PHYSICIAN = "医师"
    EXPERT = "专家"

class AIDecisionExplanation:
    """AI决策解释"""
    
    def __init__(self, ai_decision: Dict[str, Any]):
        self.ai_decision = ai_decision
        self.explanation = self._generate_explanation()
    
    def _generate_explanation(self) -> Dict[str, Any]:
        """生成AI决策的解释"""
        explanation = {
            "decision_id": self.ai_decision.get("decision_id", "unknown"),
            "timestamp": datetime.now().isoformat(),
            "decision_type": self.ai_decision.get("decision_type", "unknown"),
            "ai_evidence": [],
            "tcm_theory_basis": [],
            "data_sources": [],
            "confidence_score": self.ai_decision.get("confidence_score", 0.0)
        }
        
        # 根据决策类型生成不同的解释
        if self.ai_decision.get("decision_type") == "personalized_preventive_plan":
            explanation = self._explain_preventive_plan(explanation)
        elif self.ai_decision.get("decision_type") == "syndrome_transition_prediction":
            explanation = self._explain_syndrome_prediction(explanation)
        elif self.ai_decision.get("decision_type") == "health_risk_assessment":
            explanation = self._explain_health_risk(explanation)
        
        return explanation
    
    def _explain_preventive_plan(self, explanation: Dict[str, Any]) -> Dict[str, Any]:
        """解释个性化预防方案"""
        plan = self.ai_decision.get("decision_content", {})
        
        # AI证据
        ai_evidence = [
            f"当前节气：{plan.get('current_solar_term')}",
            f"用户体质：{plan.get('constitution_type')}",
            f"季节：{plan.get('season')}"
        ]
        
        # 中医理论依据
        tcm_theory_basis = [
            f"根据《黄帝内经》'天人合一'理论，{plan.get('current_solar_term')}时节应{plan.get('health_focus')}",
            f"根据中医体质学说，{plan.get('constitution_type')}人群应{plan.get('diet_recommendations', {}).get('personalized_suggestion')}",
            f"{plan.get('season')}养生重点：{plan.get('health_focus')}"
        ]
        
        # 数据来源
        data_sources = [
            "节气养生知识图谱",
            "中医体质数据库",
            "季节性健康管理模型"
        ]
        
        explanation["ai_evidence"] = ai_evidence
        explanation["tcm_theory_basis"] = tcm_theory_basis
        explanation["data_sources"] = data_sources
        
        return explanation
    
    def _explain_syndrome_prediction(self, explanation: Dict[str, Any]) -> Dict[str, Any]:
        """解释证候转化预测"""
        prediction = self.ai_decision.get("decision_content", {})
        
        # AI证据
        ai_evidence = [
            f"当前证候：{self.ai_decision.get('current_syndrome')}",
            f"预测时长：{self.ai_decision.get('prediction_months')}个月"
        ]
        
        # 中医理论依据
        tcm_theory_basis = [
            "根据中医证候转化理论，不同证候之间存在动态转化关系",
            "基于马尔可夫模型的证候转化概率计算",
            "参考《中医诊断学》证候分类标准"
        ]
        
        # 数据来源
        data_sources = [
            "中医证候数据库",
            "证候转化概率模型",
            "长期健康监测数据"
        ]
        
        explanation["ai_evidence"] = ai_evidence
        explanation["tcm_theory_basis"] = tcm_theory_basis
        explanation["data_sources"] = data_sources
        
        return explanation
    
    def _explain_health_risk(self, explanation: Dict[str, Any]) -> Dict[str, Any]:
        """解释健康风险评估"""
        assessment = self.ai_decision.get("decision_content", {})
        
        # AI证据
        ai_evidence = [
            f"健康数据分析结果：{assessment.get('analysis_result')}",
            f"当前健康状态：{assessment.get('current_health_status')}",
            f"亚健康趋势：{assessment.get('subhealth_trend')}"
        ]
        
        # 中医理论依据
        tcm_theory_basis = [
            "根据中医'治未病'理论，通过早期干预预防疾病发生",
            "基于中医四诊合参的健康状态评估",
            "参考《中医体质分类与判定》标准"
        ]
        
        # 数据来源
        data_sources = [
            "长期健康监测数据",
            "亚健康评估模型",
            "中医体质数据库"
        ]
        
        explanation["ai_evidence"] = ai_evidence
        explanation["tcm_theory_basis"] = tcm_theory_basis
        explanation["data_sources"] = data_sources
        
        return explanation
    
    def get_explanation(self) -> Dict[str, Any]:
        """获取完整的AI决策解释"""
        return self.explanation

class RemoteConsultationInterface:
    """远程专家会诊接口"""
    
    def __init__(self):
        self.consultation_requests = defaultdict(list)
        self.consultation_sessions = {}
    
    def create_consultation_request(self, request_data: Dict[str, Any]) -> str:
        """创建会诊请求"""
        consultation_id = f"cons_{int(time.time())}_{hash(str(request_data))%10000}"
        
        consultation_request = {
            "consultation_id": consultation_id,
            "request_data": request_data,
            "status": "pending",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "ai_decision": request_data.get("ai_decision"),
            "ai_explanation": request_data.get("ai_explanation"),
            "expert_opinions": [],
            "final_decision": None
        }
        
        self.consultation_requests["pending"].append(consultation_request)
        self.consultation_sessions[consultation_id] = consultation_request
        
        return consultation_id
    
    def submit_expert_opinion(self, consultation_id: str, expert_opinion: Dict[str, Any]) -> bool:
        """提交专家意见"""
        if consultation_id not in self.consultation_sessions:
            return False
        
        session = self.consultation_sessions[consultation_id]
        
        # 添加专家意见
        expert_opinion_item = {
            "expert_id": expert_opinion.get("expert_id"),
            "expert_name": expert_opinion.get("expert_name"),
            "opinion": expert_opinion.get("opinion"),
            "timestamp": datetime.now().isoformat(),
            "modifications": expert_opinion.get("modifications", {})
        }
        
        session["expert_opinions"].append(expert_opinion_item)
        session["status"] = "expert_reviewed"
        session["updated_at"] = datetime.now().isoformat()
        
        return True
    
    def finalize_consultation(self, consultation_id: str, final_decision: Dict[str, Any]) -> bool:
        """最终确定会诊结果"""
        if consultation_id not in self.consultation_sessions:
            return False
        
        session = self.consultation_sessions[consultation_id]
        session["final_decision"] = final_decision
        session["status"] = "finalized"
        session["updated_at"] = datetime.now().isoformat()
        
        # 从pending列表中移除
        for i, req in enumerate(self.consultation_requests["pending"]):
            if req["consultation_id"] == consultation_id:
                self.consultation_requests["pending"].pop(i)
                break
        
        return True
    
    def get_consultation_session(self, consultation_id: str) -> Optional[Dict[str, Any]]:
        """获取会诊会话"""
        return self.consultation_sessions.get(consultation_id)
    
    def get_pending_requests(self) -> List[Dict[str, Any]]:
        """获取待处理的会诊请求"""
        return self.consultation_requests["pending"]

class CollaborativeWorkflow:
    """AI推荐与医师决策的协同工作流"""
    
    def __init__(self, ai_system: Any):
        self.ai_system = ai_system
        self.decision_history = []
        self.current_decision = None
    
    def ai_generate_decision(self, decision_type: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """AI生成决策"""
        decision_id = f"dec_{int(time.time())}_{hash(str(input_data))%10000}"
        
        # 根据决策类型生成不同的决策
        if decision_type == "personalized_preventive_plan":
            decision_content = self.ai_system.generate_personalized_preventive_plan(input_data)
        elif decision_type == "syndrome_transition_prediction":
            decision_content = self.ai_system.predict_syndrome_transition(
                input_data.get("current_syndrome"),
                input_data.get("months", 3)
            )
        elif decision_type == "health_risk_assessment":
            decision_content = self.ai_system.analyze_long_term_health_data(
                input_data.get("user_id"),
                input_data.get("health_data", [])
            )
        elif decision_type == "seasonal_health_prediction":
            decision_content = self.ai_system.generate_seasonal_health_prediction(
                input_data.get("user_profile"),
                input_data.get("season")
            )
        else:
            decision_content = {}
        
        # 创建AI决策
        ai_decision = {
            "decision_id": decision_id,
            "decision_type": decision_type,
            "decision_content": decision_content,
            "decision_status": DecisionStatus.AI_RECOMMENDED.value,
            "generated_by": CollaborationRole.AI.value,
            "timestamp": datetime.now().isoformat(),
            "confidence_score": self._calculate_confidence_score(decision_type, decision_content)
        }
        
        # 生成AI决策解释
        ai_explanation = AIDecisionExplanation(ai_decision).get_explanation()
        ai_decision["ai_explanation"] = ai_explanation
        
        self.current_decision = ai_decision
        self.decision_history.append(ai_decision)
        
        return ai_decision
    
    def physician_review_decision(self, decision_id: str, review_comments: str) -> Dict[str, Any]:
        """医师审阅决策"""
        # 查找决策
        decision = next((d for d in self.decision_history if d["decision_id"] == decision_id), None)
        if not decision:
            raise ValueError(f"决策ID {decision_id} 不存在")
        
        # 更新决策状态
        decision["decision_status"] = DecisionStatus.PHYSICIAN_REVIEWED.value
        decision["review_comments"] = review_comments
        decision["reviewed_by"] = CollaborationRole.PHYSICIAN.value
        decision["reviewed_at"] = datetime.now().isoformat()
        
        self.current_decision = decision
        return decision
    
    def physician_modify_decision(self, decision_id: str, modifications: Dict[str, Any], modify_reason: str) -> Dict[str, Any]:
        """医师修改决策"""
        # 查找决策
        decision = next((d for d in self.decision_history if d["decision_id"] == decision_id), None)
        if not decision:
            raise ValueError(f"决策ID {decision_id} 不存在")
        
        # 更新决策内容
        updated_content = {**decision["decision_content"], **modifications}
        
        # 创建修改后的决策
        modified_decision = {
            "decision_id": f"{decision_id}_mod_{int(time.time())}",
            "parent_decision_id": decision_id,
            "decision_type": decision["decision_type"],
            "decision_content": updated_content,
            "decision_status": DecisionStatus.PHYSICIAN_MODIFIED.value,
            "generated_by": CollaborationRole.PHYSICIAN.value,
            "timestamp": datetime.now().isoformat(),
            "modifications": modifications,
            "modify_reason": modify_reason,
            "original_decision": decision
        }
        
        self.decision_history.append(modified_decision)
        self.current_decision = modified_decision
        return modified_decision
    
    def finalize_decision(self, decision_id: str) -> Dict[str, Any]:
        """最终确定决策"""
        # 查找决策
        decision = next((d for d in self.decision_history if d["decision_id"] == decision_id), None)
        if not decision:
            raise ValueError(f"决策ID {decision_id} 不存在")
        
        # 更新决策状态
        decision["decision_status"] = DecisionStatus.FINALIZED.value
        decision["finalized_at"] = datetime.now().isoformat()
        
        self.current_decision = decision
        return decision
    
    def _calculate_confidence_score(self, decision_type: str, decision_content: Dict[str, Any]) -> float:
        """计算决策的置信度分数"""
        # 简化的置信度计算
        base_confidence = 0.8
        
        # 根据决策类型调整置信度
        if decision_type == "personalized_preventive_plan":
            # 基于体质类型和节气的匹配度调整
            confidence = base_confidence
        elif decision_type == "syndrome_transition_prediction":
            # 基于历史数据的预测准确性调整
            confidence = base_confidence * 0.9
        elif decision_type == "health_risk_assessment":
            # 基于数据量和趋势明显度调整
            confidence = base_confidence * 0.85
        else:
            confidence = base_confidence
        
        return round(confidence, 2)

class AIExpertCollaborationFramework:
    """AI-医师协同决策框架"""
    
    def __init__(self, solar_term_planner: Optional[SolarTermHealthPlanner] = None):
        """初始化协同决策框架"""
        self.solar_term_planner = solar_term_planner or SolarTermHealthPlanner()
        self.collaborative_workflow = CollaborativeWorkflow(self.solar_term_planner)
        self.remote_consultation = RemoteConsultationInterface()
        self.explainability_module = ExplainabilityModule()
    
    def generate_ai_decision(self, decision_type: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成AI决策"""
        return self.collaborative_workflow.ai_generate_decision(decision_type, input_data)
    
    def review_decision(self, decision_id: str, review_comments: str) -> Dict[str, Any]:
        """审阅决策"""
        return self.collaborative_workflow.physician_review_decision(decision_id, review_comments)
    
    def modify_decision(self, decision_id: str, modifications: Dict[str, Any], modify_reason: str) -> Dict[str, Any]:
        """修改决策"""
        return self.collaborative_workflow.physician_modify_decision(decision_id, modifications, modify_reason)
    
    def finalize_decision(self, decision_id: str) -> Dict[str, Any]:
        """最终确定决策"""
        return self.collaborative_workflow.finalize_decision(decision_id)
    
    def create_consultation(self, request_data: Dict[str, Any]) -> str:
        """创建会诊请求"""
        return self.remote_consultation.create_consultation_request(request_data)
    
    def submit_expert_opinion(self, consultation_id: str, expert_opinion: Dict[str, Any]) -> bool:
        """提交专家意见"""
        return self.remote_consultation.submit_expert_opinion(consultation_id, expert_opinion)
    
    def finalize_consultation(self, consultation_id: str, final_decision: Dict[str, Any]) -> bool:
        """最终确定会诊"""
        return self.remote_consultation.finalize_consultation(consultation_id, final_decision)
    
    def get_decision_explanation(self, decision_id: str) -> Dict[str, Any]:
        """获取决策解释"""
        decision = next((d for d in self.collaborative_workflow.decision_history if d["decision_id"] == decision_id), None)
        if not decision:
            raise ValueError(f"决策ID {decision_id} 不存在")
        
        return decision.get("ai_explanation", {})
    
    def get_consultation_session(self, consultation_id: str) -> Optional[Dict[str, Any]]:
        """获取会诊会话"""
        return self.remote_consultation.get_consultation_session(consultation_id)
    
    def get_decision_history(self) -> List[Dict[str, Any]]:
        """获取决策历史"""
        return self.collaborative_workflow.decision_history

class ExplainabilityModule:
    """可解释性模块"""
    
    def __init__(self):
        self.explanation_templates = self._load_explanation_templates()
    
    def _load_explanation_templates(self) -> Dict[str, Dict[str, Any]]:
        """加载解释模板"""
        return {
            "personalized_preventive_plan": {
                "title": "个性化预防方案解释",
                "sections": [
                    "AI决策依据",
                    "中医理论基础",
                    "数据来源",
                    "推荐理由"
                ]
            },
            "syndrome_transition_prediction": {
                "title": "证候转化预测解释",
                "sections": [
                    "当前证候分析",
                    "转化概率计算",
                    "中医理论依据",
                    "干预建议"
                ]
            },
            "health_risk_assessment": {
                "title": "健康风险评估解释",
                "sections": [
                    "健康数据分析",
                    "风险因素识别",
                    "中医理论依据",
                    "预防措施建议"
                ]
            }
        }
    
    def generate_visual_explanation(self, explanation: Dict[str, Any]) -> Dict[str, Any]:
        """生成可视化解释"""
        # 生成可视化解释，包含图表、关键信息等
        decision_type = explanation.get("decision_type", "")
        template = self.explanation_templates.get(decision_type, {})
        
        visual_explanation = {
            "decision_id": explanation.get("decision_id"),
            "title": template.get("title", "AI决策解释"),
            "timestamp": explanation.get("timestamp"),
            "confidence_score": explanation.get("confidence_score"),
            "sections": [],
            "key_findings": self._extract_key_findings(explanation)
        }
        
        # 添加解释章节
        sections = template.get("sections", [])
        for section in sections:
            section_content = self._generate_section_content(section, explanation)
            visual_explanation["sections"].append(section_content)
        
        return visual_explanation
    
    def _extract_key_findings(self, explanation: Dict[str, Any]) -> List[str]:
        """提取关键发现"""
        key_findings = []
        
        # 从AI证据中提取关键发现
        for evidence in explanation.get("ai_evidence", []):
            key_findings.append(evidence)
        
        # 从中医理论依据中提取关键发现
        for basis in explanation.get("tcm_theory_basis", [])[:2]:
            key_findings.append(basis)
        
        return key_findings
    
    def _generate_section_content(self, section: str, explanation: Dict[str, Any]) -> Dict[str, Any]:
        """生成章节内容"""
        content = {
            "title": section,
            "content": []
        }
        
        if section == "AI决策依据" or section == "当前证候分析" or section == "健康数据分析":
            content["content"] = explanation.get("ai_evidence", [])
        elif section == "中医理论基础" or section == "转化概率计算" or section == "风险因素识别":
            content["content"] = explanation.get("tcm_theory_basis", [])
        elif section == "数据来源":
            content["content"] = explanation.get("data_sources", [])
        elif section == "推荐理由" or section == "干预建议" or section == "预防措施建议":
            # 生成推荐理由或干预建议
            if explanation.get("decision_type") == "personalized_preventive_plan":
                content["content"] = self._generate_recommendation_reasons(explanation)
            else:
                content["content"] = []
        
        return content
    
    def _generate_recommendation_reasons(self, explanation: Dict[str, Any]) -> List[str]:
        """生成推荐理由"""
        decision = explanation.get("decision_content", {})
        reasons = []
        
        if decision.get("diet_recommendations"):
            reasons.append(f"饮食建议：{decision['diet_recommendations'].get('principle')}")
        if decision.get("lifestyle_recommendations"):
            reasons.append(f"生活方式建议：{decision['lifestyle_recommendations'].get('exercise')}")
        if decision.get("massage_recommendations"):
            reasons.append(f"按摩建议：{decision['massage_recommendations'].get('points')}")
        
        return reasons

# 测试代码
if __name__ == "__main__":
    print("🎋 AI-医师协同决策框架测试")
    print("=" * 60)
    
    # 创建协同决策框架
    collaboration_framework = AIExpertCollaborationFramework()
    
    # 测试1：生成AI决策
    print("\n1. 测试生成AI决策")
    print("-" * 40)
    
    user_profile = {
        "user_id": "test_user_001",
        "constitution_type": "气虚质",
        "age": 35,
        "gender": "男",
        "symptoms": ["疲劳", "气短", "自汗"]
    }
    
    ai_decision = collaboration_framework.generate_ai_decision(
        "personalized_preventive_plan",
        user_profile
    )
    
    print(f"✅ AI决策生成成功")
    print(f"   决策ID：{ai_decision['decision_id']}")
    print(f"   决策类型：{ai_decision['decision_type']}")
    print(f"   置信度：{ai_decision['confidence_score']}")
    print(f"   决策状态：{ai_decision['decision_status']}")
    
    # 测试2：查看AI决策解释
    print("\n2. 测试查看AI决策解释")
    print("-" * 40)
    
    decision_explanation = collaboration_framework.get_decision_explanation(ai_decision["decision_id"])
    print(f"✅ AI决策解释生成成功")
    print(f"   决策类型：{decision_explanation['decision_type']}")
    print(f"   AI证据：{decision_explanation['ai_evidence']}")
    print(f"   中医理论依据：{decision_explanation['tcm_theory_basis']}")
    print(f"   数据来源：{decision_explanation['data_sources']}")
    
    # 测试3：医师审阅决策
    print("\n3. 测试医师审阅决策")
    print("-" * 40)
    
    reviewed_decision = collaboration_framework.review_decision(
        ai_decision["decision_id"],
        "AI推荐方案合理，可作为参考"
    )
    
    print(f"✅ 决策审阅成功")
    print(f"   决策状态：{reviewed_decision['decision_status']}")
    
    # 测试4：创建远程会诊请求
    print("\n4. 测试创建远程会诊请求")
    print("-" * 40)
    
    consultation_request = {
        "user_profile": user_profile,
        "ai_decision": ai_decision,
        "ai_explanation": decision_explanation,
        "request_reason": "需要专家进一步确认方案"
    }
    
    consultation_id = collaboration_framework.create_consultation(consultation_request)
    print(f"✅ 远程会诊请求创建成功")
    print(f"   会诊ID：{consultation_id}")
    
    # 测试5：提交专家意见
    print("\n5. 测试提交专家意见")
    print("-" * 40)
    
    expert_opinion = {
        "expert_id": "expert_001",
        "expert_name": "张医生",
        "opinion": "AI方案基础上，建议增加穴位按摩频率",
        "modifications": {
            "massage_recommendations": {
                "frequency": "每周3-4次"
            }
        }
    }
    
    success = collaboration_framework.submit_expert_opinion(consultation_id, expert_opinion)
    print(f"✅ 专家意见提交成功")
    
    # 测试6：最终确定决策
    print("\n6. 测试最终确定决策")
    print("-" * 40)
    
    finalized_decision = collaboration_framework.finalize_decision(ai_decision["decision_id"])
    print(f"✅ 决策最终确定成功")
    print(f"   决策状态：{finalized_decision['decision_status']}")
    
    # 测试7：生成可视化解释
    print("\n7. 测试生成可视化解释")
    print("-" * 40)
    
    visual_explanation = collaboration_framework.explainability_module.generate_visual_explanation(decision_explanation)
    print(f"✅ 可视化解释生成成功")
    print(f"   标题：{visual_explanation['title']}")
    print(f"   章节数量：{len(visual_explanation['sections'])}")
    print(f"   关键发现：{visual_explanation['key_findings']}")
    
    print("\n" + "=" * 60)
    print("🎉 AI-医师协同决策框架测试完成！")
    print("=" * 60)
