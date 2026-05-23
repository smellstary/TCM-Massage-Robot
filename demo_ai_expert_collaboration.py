#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI-医师协同决策框架演示脚本

演示内容：
1. 生成AI决策
2. 查看AI决策解释
3. 医师审阅决策
4. 医师修改决策
5. 创建远程会诊请求
6. 专家提交意见
7. 最终确定决策
8. 生成可视化解释
"""

import json
from datetime import datetime
from ai_expert_collaboration import AIExpertCollaborationFramework
from solar_term_health_planner import SolarTermHealthPlanner, SyndromeType

class AICollaborationDemo:
    """AI-医师协同决策框架演示"""
    
    def __init__(self):
        self.collaboration_framework = AIExpertCollaborationFramework()
        self.current_decision = None
        self.current_consultation_id = None
    
    def run_demo(self):
        """运行完整演示"""
        print("🎋 AI-医师协同决策框架完整演示")
        print("=" * 80)
        
        # 1. 生成AI决策
        self._demo_generate_ai_decision()
        
        # 2. 查看AI决策解释
        self._demo_view_ai_explanation()
        
        # 3. 医师审阅决策
        self._demo_physician_review()
        
        # 4. 医师修改决策
        self._demo_physician_modify()
        
        # 5. 创建远程会诊请求
        self._demo_create_consultation()
        
        # 6. 专家提交意见
        self._demo_submit_expert_opinion()
        
        # 7. 最终确定决策
        self._demo_finalize_decision()
        
        # 8. 生成可视化解释
        self._demo_generate_visual_explanation()
        
        print("\n" + "=" * 80)
        print("🎉 AI-医师协同决策框架演示完成！")
        print("=" * 80)
    
    def _demo_generate_ai_decision(self):
        """演示生成AI决策"""
        print("\n📊 1. 演示生成AI决策")
        print("-" * 50)
        
        # 创建测试用户资料
        user_profile = {
            "user_id": "demo_user_001",
            "constitution_type": "气虚质",
            "age": 40,
            "gender": "男",
            "symptoms": ["疲劳", "气短", "自汗", "容易感冒"],
            "medical_history": ["慢性咽炎", "过敏性鼻炎"],
            "lifestyle": {
                "exercise_frequency": "每周1-2次",
                "sleep_quality": "较差",
                "diet_preference": "偏油腻"
            }
        }
        
        print("📋 用户资料：")
        print(f"   体质类型：{user_profile['constitution_type']}")
        print(f"   年龄：{user_profile['age']}岁")
        print(f"   症状：{', '.join(user_profile['symptoms'])}")
        
        # 生成AI决策
        self.current_decision = self.collaboration_framework.generate_ai_decision(
            "personalized_preventive_plan",
            user_profile
        )
        
        print("\n✅ AI决策生成成功：")
        print(f"   决策ID：{self.current_decision['decision_id']}")
        print(f"   决策类型：{self.current_decision['decision_type']}")
        print(f"   置信度：{self.current_decision['confidence_score']}")
        print(f"   决策状态：{self.current_decision['decision_status']}")
        print(f"   生成时间：{self.current_decision['timestamp']}")
        
        # 展示AI决策内容
        plan = self.current_decision['decision_content']
        print(f"\n📋 AI生成的个性化预防方案：")
        print(f"   当前节气：{plan.get('current_solar_term')}")
        print(f"   养生重点：{plan.get('health_focus')}")
        print(f"   饮食原则：{plan.get('diet_recommendations', {}).get('principle')}")
        print(f"   推荐食物：{plan.get('diet_recommendations', {}).get('recommended_food')}")
        print(f"   生活方式建议：{plan.get('lifestyle_recommendations', {}).get('daily_schedule')}")
        print(f"   按摩穴位：{plan.get('massage_recommendations', {}).get('points')}")
    
    def _demo_view_ai_explanation(self):
        """演示查看AI决策解释"""
        print("\n🔍 2. 演示查看AI决策解释")
        print("-" * 50)
        
        if not self.current_decision:
            print("❌ 没有当前决策")
            return
        
        # 获取AI决策解释
        explanation = self.collaboration_framework.get_decision_explanation(self.current_decision['decision_id'])
        
        print("✅ AI决策解释：")
        print(f"   决策ID：{explanation['decision_id']}")
        print(f"   解释生成时间：{explanation['timestamp']}")
        print(f"   置信度：{explanation['confidence_score']}")
        
        print("\n📚 AI决策依据：")
        for i, evidence in enumerate(explanation['ai_evidence']):
            print(f"   {i+1}. {evidence}")
        
        print("\n📖 中医理论依据：")
        for i, basis in enumerate(explanation['tcm_theory_basis']):
            print(f"   {i+1}. {basis}")
        
        print("\n💾 数据来源：")
        for i, source in enumerate(explanation['data_sources']):
            print(f"   {i+1}. {source}")
    
    def _demo_physician_review(self):
        """演示医师审阅决策"""
        print("\n👨‍⚕️ 3. 演示医师审阅决策")
        print("-" * 50)
        
        if not self.current_decision:
            print("❌ 没有当前决策")
            return
        
        # 医师审阅决策
        review_comments = "AI生成的个性化预防方案基本合理，饮食建议和生活方式指导符合中医理论，按摩穴位选择恰当。建议进一步考虑患者的过敏史，调整饮食推荐。"
        
        reviewed_decision = self.collaboration_framework.review_decision(
            self.current_decision['decision_id'],
            review_comments
        )
        
        print("✅ 医师审阅完成：")
        print(f"   决策状态：{reviewed_decision['decision_status']}")
        print(f"   审阅意见：{reviewed_decision['review_comments']}")
        print(f"   审阅时间：{reviewed_decision['reviewed_at']}")
        
        # 更新当前决策
        self.current_decision = reviewed_decision
    
    def _demo_physician_modify(self):
        """演示医师修改决策"""
        print("\n✏️  4. 演示医师修改决策")
        print("-" * 50)
        
        if not self.current_decision:
            print("❌ 没有当前决策")
            return
        
        # 医师修改决策
        modifications = {
            "diet_recommendations": {
                "recommended_food": ["黄芪", "党参", "山药", "红枣", "银耳"],
                "avoid_food": ["生冷", "油腻", "辛辣刺激", "海鲜"]  # 增加海鲜以避免过敏
            },
            "lifestyle_recommendations": {
                "exercise": "建议每天进行30分钟温和运动，如散步、太极拳",
                "sleep": "建议每天保持7-8小时睡眠，睡前避免使用电子设备"
            },
            "preventive_measures": [
                "避免接触过敏原",
                "加强体育锻炼，增强体质",
                "保持良好的睡眠习惯",
                "定期进行中医体质调理"
            ]
        }
        
        modify_reason = "根据患者的过敏史，调整饮食推荐，避免食用容易引起过敏的海鲜；增加睡眠指导和运动建议，以改善患者的整体健康状况。"
        
        modified_decision = self.collaboration_framework.modify_decision(
            self.current_decision['decision_id'],
            modifications,
            modify_reason
        )
        
        print("✅ 医师修改完成：")
        print(f"   新决策ID：{modified_decision['decision_id']}")
        print(f"   决策状态：{modified_decision['decision_status']}")
        print(f"   修改原因：{modified_decision['modify_reason']}")
        print(f"   修改时间：{modified_decision['timestamp']}")
        
        # 展示修改内容
        print("\n📝 修改内容：")
        print(f"   饮食推荐调整：增加了黄芪、党参等补气食材，避免海鲜")
        print(f"   运动建议：每天30分钟温和运动")
        print(f"   睡眠建议：保持7-8小时睡眠")
        
        # 更新当前决策
        self.current_decision = modified_decision
    
    def _demo_create_consultation(self):
        """演示创建远程会诊请求"""
        print("\n🌐 5. 演示创建远程会诊请求")
        print("-" * 50)
        
        if not self.current_decision:
            print("❌ 没有当前决策")
            return
        
        # 创建会诊请求数据
        consultation_request = {
            "user_id": "demo_user_001",
            "user_profile": {
                "constitution_type": "气虚质",
                "age": 40,
                "symptoms": ["疲劳", "气短", "自汗", "容易感冒"]
            },
            "ai_decision": self.current_decision,
            "ai_explanation": self.collaboration_framework.get_decision_explanation(self.current_decision['decision_id']),
            "request_reason": "患者存在过敏性鼻炎和慢性咽炎病史，AI生成的预防方案需要进一步结合专家意见，优化针对过敏体质的调理方案",
            "requesting_physician": {
                "physician_id": "physician_001",
                "physician_name": "李医生",
                "department": "中医内科"
            },
            "priority": "medium"  # 优先级：high, medium, low
        }
        
        # 创建远程会诊请求
        self.current_consultation_id = self.collaboration_framework.create_consultation(consultation_request)
        
        print("✅ 远程会诊请求创建成功：")
        print(f"   会诊ID：{self.current_consultation_id}")
        print(f"   请求原因：{consultation_request['request_reason']}")
        print(f"   请求医师：{consultation_request['requesting_physician']['physician_name']}")
        print(f"   优先级：{consultation_request['priority']}")
    
    def _demo_submit_expert_opinion(self):
        """演示专家提交意见"""
        print("\n👨‍⚕️ 6. 演示专家提交意见")
        print("-" * 50)
        
        if not self.current_consultation_id:
            print("❌ 没有当前会诊请求")
            return
        
        # 专家意见
        expert_opinion = {
            "expert_id": "expert_001",
            "expert_name": "王教授",
            "expert_title": "中医内科主任医师",
            "expert_specialty": "中医体质调理",
            "opinion": "AI生成的个性化预防方案结合了节气和体质特点，基本合理。针对患者的过敏性鼻炎和慢性咽炎，建议增加肺经穴位按摩，如太渊、鱼际等；饮食方面，建议增加具有抗过敏作用的食物，如胡萝卜、金针菇等；同时，可以考虑使用中药膏方进行调理。",
            "modifications": {
                "massage_recommendations": {
                    "points": ["足三里", "三阴交", "太渊", "鱼际", "肺俞"],
                    "frequency": "每周3-4次"
                },
                "diet_recommendations": {
                    "recommended_food": ["黄芪", "党参", "山药", "红枣", "银耳", "胡萝卜", "金针菇", "百合"]
                },
                "additional_recommendations": [
                    "考虑使用中药膏方调理",
                    "定期进行肺功能检查",
                    "避免接触过敏原，如花粉、尘螨等"
                ]
            },
            "confidence_rating": "high"  # 信心评级：high, medium, low
        }
        
        # 提交专家意见
        success = self.collaboration_framework.submit_expert_opinion(self.current_consultation_id, expert_opinion)
        
        print("✅ 专家意见提交成功：")
        print(f"   专家姓名：{expert_opinion['expert_name']} ({expert_opinion['expert_title']})")
        print(f"   专业领域：{expert_opinion['expert_specialty']}")
        print(f"   信心评级：{expert_opinion['confidence_rating']}")
        print(f"   核心建议：{expert_opinion['opinion'][:100]}...")
        
        # 展示专家修改建议
        print("\n💡 专家修改建议：")
        print(f"   按摩穴位调整：增加太渊、鱼际、肺俞等肺经穴位")
        print(f"   饮食建议调整：增加胡萝卜、金针菇等抗过敏食物")
        print(f"   额外建议：考虑中药膏方调理，定期肺功能检查")
    
    def _demo_finalize_decision(self):
        """演示最终确定决策"""
        print("\n✅ 7. 演示最终确定决策")
        print("-" * 50)
        
        if not self.current_decision:
            print("❌ 没有当前决策")
            return
        
        # 最终确定决策
        finalized_decision = self.collaboration_framework.finalize_decision(self.current_decision['decision_id'])
        
        print("✅ 决策最终确定成功：")
        print(f"   决策ID：{finalized_decision['decision_id']}")
        print(f"   决策状态：{finalized_decision['decision_status']}")
        print(f"   最终确定时间：{finalized_decision['finalized_at']}")
        
        # 更新当前决策
        self.current_decision = finalized_decision
    
    def _demo_generate_visual_explanation(self):
        """演示生成可视化解释"""
        print("\n🎨 8. 演示生成可视化解释")
        print("-" * 50)
        
        if not self.current_decision:
            print("❌ 没有当前决策")
            return
        
        # 获取AI决策解释 - 使用原始决策的解释
        # 检查是否有原始决策
        if 'original_decision' in self.current_decision:
            # 使用原始AI决策的解释
            explanation = self.current_decision['original_decision'].get('ai_explanation', {})
        else:
            # 获取当前决策的解释
            explanation = self.collaboration_framework.get_decision_explanation(self.current_decision['decision_id'])
        
        # 生成可视化解释
        visual_explanation = self.collaboration_framework.explainability_module.generate_visual_explanation(explanation)
        
        print("✅ 可视化解释生成成功：")
        print(f"   标题：{visual_explanation['title']}")
        print(f"   置信度：{visual_explanation['confidence_score']}")
        print(f"   生成时间：{visual_explanation['timestamp']}")
        
        # 展示关键发现
        print("\n🔍 关键发现：")
        if visual_explanation['key_findings']:
            for i, finding in enumerate(visual_explanation['key_findings']):
                print(f"   {i+1}. {finding}")
        else:
            print("   无关键发现")
        
        # 展示解释章节
        print("\n📚 解释章节：")
        if visual_explanation['sections']:
            for i, section in enumerate(visual_explanation['sections']):
                print(f"   {i+1}. {section['title']}")
                if section['content']:
                    for j, content in enumerate(section['content'][:2]):  # 只显示前两项内容
                        print(f"      - {content}")
                    if len(section['content']) > 2:
                        print(f"      - ... 等共{len(section['content'])}项内容")
                else:
                    print(f"      - 无内容")
        else:
            print("   无解释章节")
        
        # 保存可视化解释到文件
        with open(f"visual_explanation_{self.current_decision['decision_id']}.json", "w", encoding="utf-8") as f:
            json.dump(visual_explanation, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 可视化解释已保存到文件：visual_explanation_{self.current_decision['decision_id']}.json")

if __name__ == "__main__":
    demo = AICollaborationDemo()
    demo.run_demo()
