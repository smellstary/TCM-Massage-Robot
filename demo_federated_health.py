#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
联邦学习架构与节气养生智能规划系统集成演示

功能：
1. 展示如何使用联邦学习保护用户健康数据隐私
2. 演示联邦学习模型训练和预测过程
3. 集成到节气养生智能规划系统
4. 保护用户健康数据不离开本地
5. 实现个性化养生方案生成
"""

import json
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any
from federated_learning_framework import FLHealthDataPrivacySystem, FLModelType
from solar_term_health_planner import SolarTermHealthPlanner

class FederatedHealthDemo:
    """联邦学习健康数据隐私保护演示"""
    
    def __init__(self):
        self.fl_system = FLHealthDataPrivacySystem()
        self.solar_term_planner = SolarTermHealthPlanner()
        self.clients = []
    
    def setup_demo_environment(self):
        """设置演示环境"""
        print("🎋 设置联邦学习健康数据隐私保护演示环境")
        print("=" * 80)
        
        # 创建测试客户端
        self.clients = [f"client_{i}" for i in range(5)]
        
        # 注册客户端
        for client_id in self.clients:
            self.fl_system.register_client(client_id, FLModelType.PERSONALIZED_PREVENTIVE_PLAN)
        
        # 为每个客户端添加健康数据
        for client_id in self.clients:
            health_data = self._generate_synthetic_health_data(client_id, 20)
            self.fl_system.add_client_data(client_id, health_data)
            print(f"✅ 客户端 {client_id} 添加了 {len(health_data)} 条健康数据")
    
    def _generate_synthetic_health_data(self, client_id: str, count: int) -> List[Dict[str, Any]]:
        """生成合成健康数据"""
        health_data = []
        
        # 模拟不同体质类型的用户
        constitution_types = ["平和质", "气虚质", "阳虚质", "阴虚质", "痰湿质"]
        constitution_type = random.choice(constitution_types)
        
        for i in range(count):
            data = {
                "user_id": f"user_{client_id}_{i}",
                "constitution_type": constitution_type,
                "age": random.randint(25, 65),
                "gender": random.choice(["男", "女"]),
                "symptoms": random.sample(["疲劳", "气短", "自汗", "失眠", "头痛", "关节疼痛"], k=2),
                "fatigue": random.uniform(0.3, 0.8),
                "sleep_quality": random.uniform(0.4, 0.9),
                "stress_level": random.uniform(0.2, 0.7),
                "digestion": random.uniform(0.3, 0.8),
                "immune_function": random.uniform(0.4, 0.9),
                "timestamp": (datetime.now() - timedelta(days=i)).isoformat()
            }
            health_data.append(data)
        
        return health_data
    
    def train_federated_model(self):
        """训练联邦学习模型"""
        print("\n🔄 训练联邦学习模型")
        print("-" * 50)
        
        # 训练个性化预防方案模型
        result = self.fl_system.create_and_train_model(
            FLModelType.PERSONALIZED_PREVENTIVE_PLAN,
            epochs=2
        )
        
        if "error" in result:
            print(f"❌ 模型训练失败：{result['error']}")
            return None
        
        print(f"✅ 模型训练成功")
        print(f"   模型ID：{result['model_id']}")
        print(f"   任务ID：{result['job_id']}")
        print(f"   任务状态：{result['job_status']}")
        
        return result['model_id']
    
    def generate_personalized_plan_with_fl(self, model_id: str, user_profile: Dict[str, Any]):
        """使用联邦学习模型生成个性化养生方案"""
        print("\n📋 使用联邦学习模型生成个性化养生方案")
        print("-" * 50)
        
        # 使用联邦学习模型获取预测
        fl_predictions = self.fl_system.get_model_predictions(model_id, user_profile)
        
        # 使用节气养生智能规划系统生成个性化方案
        personalized_plan = self.solar_term_planner.generate_personalized_preventive_plan(user_profile)
        
        # 合并联邦学习预测和个性化方案
        combined_plan = {
            "user_profile": user_profile,
            "federated_learning_predictions": fl_predictions,
            "personalized_plan": personalized_plan,
            "generated_at": datetime.now().isoformat(),
            "privacy_protection": "联邦学习保护，本地数据未离开客户端"
        }
        
        return combined_plan
    
    def run_health_risk_assessment(self, model_id: str, user_profile: Dict[str, Any]):
        """运行健康风险评估"""
        print("\n⚠️  运行健康风险评估")
        print("-" * 50)
        
        # 使用联邦学习模型获取健康风险评估
        predictions = self.fl_system.get_model_predictions(model_id, user_profile)
        
        return predictions
    
    def demonstrate_privacy_protection(self):
        """演示隐私保护机制"""
        print("\n🔒 演示隐私保护机制")
        print("-" * 50)
        
        # 展示系统状态
        system_status = self.fl_system.get_system_status()
        print(f"✅ 联邦学习系统状态：")
        print(f"   全局模型数量：{system_status['global_models_count']}")
        print(f"   客户端数量：{system_status['clients_count']}")
        print(f"   训练任务数量：{system_status['training_jobs_count']}")
        print(f"   已完成训练任务：{system_status['completed_training_jobs_count']}")
        print(f"   活动训练任务：{system_status['active_training_jobs_count']}")
        
        print("\n💡 隐私保护机制：")
        print("   1. 本地数据不出境，所有训练在客户端完成")
        print("   2. 使用差分隐私添加噪声保护")
        print("   3. 仅共享模型参数，不共享原始数据")
        print("   4. 模型聚合采用加权平均")
        print("   5. 支持多方安全计算")
    
    def run_demo(self):
        """运行完整演示"""
        # 设置演示环境
        self.setup_demo_environment()
        
        # 训练联邦学习模型
        model_id = self.train_federated_model()
        
        if model_id:
            # 演示个性化方案生成
            user_profile = {
                "user_id": "demo_user_001",
                "constitution_type": "气虚质",
                "age": 40,
                "gender": "男",
                "symptoms": ["疲劳", "气短", "自汗"]
            }
            
            combined_plan = self.generate_personalized_plan_with_fl(model_id, user_profile)
            print(f"✅ 生成个性化养生方案成功")
            print(f"   用户ID：{combined_plan['user_profile']['user_id']}")
            print(f"   体质类型：{combined_plan['user_profile']['constitution_type']}")
            print(f"   养生重点：{combined_plan['personalized_plan']['health_focus']}")
            print(f"   饮食原则：{combined_plan['personalized_plan']['diet_recommendations']['principle']}")
            
            # 运行健康风险评估
            risk_assessment = self.run_health_risk_assessment(model_id, user_profile)
            print(f"✅ 健康风险评估完成")
            print(f"   健康风险：{risk_assessment['predictions']['health_risk']}")
            print(f"   证候转化：{risk_assessment['predictions']['syndrome_transition']}")
        
        # 演示隐私保护机制
        self.demonstrate_privacy_protection()
        
        print("\n" + "=" * 80)
        print("🎉 联邦学习健康数据隐私保护演示完成！")
        print("=" * 80)

if __name__ == "__main__":
    demo = FederatedHealthDemo()
    demo.run_demo()
