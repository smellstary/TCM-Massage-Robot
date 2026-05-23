#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
联邦学习架构保护用户健康数据隐私

功能：
1. 实现联邦学习客户端和服务器
2. 支持模型训练和更新
3. 保护用户健康数据隐私
4. 集成到节气养生智能规划系统
5. 支持多种模型类型
"""

import json
import time
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from collections import defaultdict
import threading
import random

# 联邦学习模型类型
class FLModelType(Enum):
    """联邦学习模型类型"""
    PERSONALIZED_PREVENTIVE_PLAN = "个性化预防方案"
    SYNDROME_TRANSITION_PREDICTION = "证候转化预测"
    HEALTH_RISK_ASSESSMENT = "健康风险评估"
    SEASONAL_HEALTH_PREDICTION = "季节性健康预测"

# 联邦学习训练状态
class FLTrainingStatus(Enum):
    """联邦学习训练状态"""
    IDLE = "空闲"
    TRAINING = "训练中"
    AGGREGATING = "聚合中"
    COMPLETED = "已完成"
    FAILED = "失败"

class FLModel:
    """联邦学习模型"""
    
    def __init__(self, model_type: FLModelType, model_id: str = None):
        self.model_type = model_type
        self.model_id = model_id or f"model_{int(time.time())}_{random.randint(1000, 9999)}"
        self.model_params = {}
        self.model_metadata = {
            "model_type": self.model_type.value,
            "model_id": self.model_id,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "version": "1.0.0",
            "status": "initial"
        }
    
    def update_params(self, params: Dict[str, Any]):
        """更新模型参数"""
        self.model_params.update(params)
        self.model_metadata["updated_at"] = datetime.now().isoformat()
    
    def get_params(self) -> Dict[str, Any]:
        """获取模型参数"""
        return self.model_params.copy()
    
    def get_metadata(self) -> Dict[str, Any]:
        """获取模型元数据"""
        return self.model_metadata.copy()
    
    def save_model(self) -> Dict[str, Any]:
        """保存模型"""
        return {
            "model_params": self.model_params,
            "model_metadata": self.model_metadata
        }
    
    def load_model(self, model_data: Dict[str, Any]):
        """加载模型"""
        self.model_params = model_data.get("model_params", {})
        self.model_metadata = model_data.get("model_metadata", {})

class FLClient:
    """联邦学习客户端"""
    
    def __init__(self, client_id: str, local_model: FLModel):
        self.client_id = client_id
        self.local_model = local_model
        self.local_data = []
        self.training_history = []
    
    def add_local_data(self, health_data: List[Dict[str, Any]]):
        """添加本地健康数据"""
        self.local_data.extend(health_data)
    
    def train_local_model(self, global_params: Dict[str, Any], epochs: int = 1) -> Dict[str, Any]:
        """在本地训练模型"""
        # 模拟本地模型训练，保护用户数据隐私
        # 实际实现中，这里会使用本地数据训练模型
        print(f"🔄 客户端 {self.client_id} 开始本地训练...")
        
        # 更新本地模型参数
        self.local_model.update_params(global_params)
        
        # 模拟训练过程
        for epoch in range(epochs):
            print(f"   第 {epoch+1}/{epochs} 轮训练")
            time.sleep(0.5)
        
        # 生成本地更新后的模型参数
        local_params = self.local_model.get_params()
        
        # 添加噪声保护隐私
        local_params = self._add_differential_privacy(local_params)
        
        # 记录训练历史
        training_record = {
            "timestamp": datetime.now().isoformat(),
            "global_params": global_params,
            "local_params": local_params,
            "client_id": self.client_id,
            "model_id": self.local_model.model_id,
            "epochs": epochs,
            "data_size": len(self.local_data)
        }
        self.training_history.append(training_record)
        
        print(f"✅ 客户端 {self.client_id} 本地训练完成")
        
        return {
            "client_id": self.client_id,
            "model_id": self.local_model.model_id,
            "local_params": local_params,
            "data_size": len(self.local_data),
            "training_time": time.time()
        }
    
    def _add_differential_privacy(self, params: Dict[str, Any], epsilon: float = 1.0) -> Dict[str, Any]:
        """添加差分隐私保护"""
        # 简化的差分隐私实现，为数值参数添加噪声
        privacy_params = {}
        
        for key, value in params.items():
            if isinstance(value, (int, float)):
                # 为数值参数添加高斯噪声
                noise = np.random.normal(0, 1/epsilon)
                privacy_params[key] = value + noise
            elif isinstance(value, list) and len(value) > 0 and isinstance(value[0], (int, float)):
                # 为数值列表添加噪声
                noise = np.random.normal(0, 1/epsilon, len(value))
                privacy_params[key] = [v + n for v, n in zip(value, noise)]
            else:
                # 非数值参数保持不变
                privacy_params[key] = value
        
        return privacy_params
    
    def get_client_info(self) -> Dict[str, Any]:
        """获取客户端信息"""
        return {
            "client_id": self.client_id,
            "model_type": self.local_model.model_type.value,
            "local_data_size": len(self.local_data),
            "training_history_size": len(self.training_history)
        }

class FLServer:
    """联邦学习服务器"""
    
    def __init__(self):
        self.global_models = {}
        self.clients = {}
        self.training_jobs = {}
        self.aggregation_strategy = "weighted_average"
    
    def register_client(self, client: FLClient):
        """注册客户端"""
        self.clients[client.client_id] = client
        print(f"📋 客户端 {client.client_id} 已注册")
    
    def unregister_client(self, client_id: str):
        """注销客户端"""
        if client_id in self.clients:
            del self.clients[client_id]
            print(f"❌ 客户端 {client_id} 已注销")
    
    def create_global_model(self, model_type: FLModelType) -> str:
        """创建全局模型"""
        model = FLModel(model_type)
        self.global_models[model.model_id] = model
        print(f"🌍 创建全局模型：{model.model_id} (类型：{model_type.value})")
        return model.model_id
    
    def get_global_model(self, model_id: str) -> Optional[FLModel]:
        """获取全局模型"""
        return self.global_models.get(model_id)
    
    def start_training_job(self, model_id: str, client_ids: List[str] = None, epochs: int = 1) -> str:
        """启动训练任务"""
        if model_id not in self.global_models:
            print(f"❌ 模型 {model_id} 不存在")
            return None
        
        # 选择客户端
        if client_ids is None:
            client_ids = list(self.clients.keys())
        
        # 过滤有效客户端
        valid_client_ids = [cid for cid in client_ids if cid in self.clients]
        if not valid_client_ids:
            print(f"❌ 没有有效客户端")
            return None
        
        # 创建训练任务
        job_id = f"job_{int(time.time())}_{random.randint(1000, 9999)}"
        training_job = {
            "job_id": job_id,
            "model_id": model_id,
            "client_ids": valid_client_ids,
            "epochs": epochs,
            "status": FLTrainingStatus.TRAINING.value,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "client_results": [],
            "aggregation_results": {}
        }
        
        self.training_jobs[job_id] = training_job
        print(f"🚀 启动训练任务：{job_id}，模型：{model_id}，客户端：{valid_client_ids}")
        
        # 执行训练
        self._execute_training_job(job_id)
        
        return job_id
    
    def _execute_training_job(self, job_id: str):
        """执行训练任务"""
        job = self.training_jobs[job_id]
        model = self.global_models[job["model_id"]]
        
        # 获取全局模型参数
        global_params = model.get_params()
        
        # 并行训练客户端
        client_results = []
        for client_id in job["client_ids"]:
            client = self.clients[client_id]
            result = client.train_local_model(global_params, job["epochs"])
            client_results.append(result)
        
        # 更新任务状态
        job["client_results"] = client_results
        job["status"] = FLTrainingStatus.AGGREGATING.value
        job["updated_at"] = datetime.now().isoformat()
        
        # 聚合模型
        self._aggregate_model(job_id)
    
    def _aggregate_model(self, job_id: str):
        """聚合客户端模型"""
        job = self.training_jobs[job_id]
        model = self.global_models[job["model_id"]]
        
        print(f"🔄 开始聚合模型，任务：{job_id}")
        
        # 获取客户端训练结果
        client_results = job["client_results"]
        if not client_results:
            print(f"❌ 没有客户端训练结果")
            job["status"] = FLTrainingStatus.FAILED.value
            return
        
        # 加权平均聚合
        if self.aggregation_strategy == "weighted_average":
            aggregated_params = self._weighted_average_aggregation(client_results)
        else:
            # 简单平均聚合
            aggregated_params = self._simple_average_aggregation(client_results)
        
        # 更新全局模型
        model.update_params(aggregated_params)
        
        # 更新任务状态
        job["aggregation_results"] = {
            "aggregated_params": aggregated_params,
            "aggregation_strategy": self.aggregation_strategy,
            "client_count": len(client_results),
            "aggregated_at": datetime.now().isoformat()
        }
        
        job["status"] = FLTrainingStatus.COMPLETED.value
        job["updated_at"] = datetime.now().isoformat()
        
        print(f"✅ 模型聚合完成，任务：{job_id}")
    
    def _simple_average_aggregation(self, client_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """简单平均聚合"""
        aggregated_params = {}
        param_counts = defaultdict(int)
        
        # 统计所有客户端的参数
        for result in client_results:
            params = result["local_params"]
            for key, value in params.items():
                if key not in aggregated_params:
                    aggregated_params[key] = 0
                
                if isinstance(value, (int, float)):
                    aggregated_params[key] += value
                    param_counts[key] += 1
                elif isinstance(value, list):
                    # 列表参数处理
                    if key not in aggregated_params or not isinstance(aggregated_params[key], list):
                        aggregated_params[key] = [0] * len(value)
                    aggregated_params[key] = [sum(x) for x in zip(aggregated_params[key], value)]
                    param_counts[key] += 1
        
        # 计算平均值
        for key in aggregated_params:
            count = param_counts[key]
            if count > 0:
                if isinstance(aggregated_params[key], (int, float)):
                    aggregated_params[key] /= count
                elif isinstance(aggregated_params[key], list):
                    aggregated_params[key] = [x / count for x in aggregated_params[key]]
        
        return aggregated_params
    
    def _weighted_average_aggregation(self, client_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """加权平均聚合"""
        aggregated_params = {}
        total_data_size = sum(result["data_size"] for result in client_results if result["data_size"] > 0)
        
        if total_data_size == 0:
            return self._simple_average_aggregation(client_results)
        
        # 加权平均聚合
        for result in client_results:
            params = result["local_params"]
            weight = result["data_size"] / total_data_size
            
            for key, value in params.items():
                if key not in aggregated_params:
                    aggregated_params[key] = 0
                
                if isinstance(value, (int, float)):
                    aggregated_params[key] += value * weight
                elif isinstance(value, list):
                    # 列表参数处理
                    if key not in aggregated_params or not isinstance(aggregated_params[key], list):
                        aggregated_params[key] = [0] * len(value)
                    aggregated_params[key] = [sum(x) for x in zip(aggregated_params[key], [v * weight for v in value])]
        
        return aggregated_params
    
    def get_training_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """获取训练任务"""
        return self.training_jobs.get(job_id)
    
    def get_all_training_jobs(self) -> List[Dict[str, Any]]:
        """获取所有训练任务"""
        return list(self.training_jobs.values())
    
    def get_client_info(self, client_id: str) -> Optional[Dict[str, Any]]:
        """获取客户端信息"""
        if client_id in self.clients:
            return self.clients[client_id].get_client_info()
        return None
    
    def get_all_clients(self) -> List[Dict[str, Any]]:
        """获取所有客户端信息"""
        return [client.get_client_info() for client in self.clients.values()]

class FLHealthDataPrivacySystem:
    """联邦学习健康数据隐私保护系统"""
    
    def __init__(self):
        self.fl_server = FLServer()
        self.clients = {}
    
    def register_client(self, client_id: str, model_type: FLModelType) -> str:
        """注册客户端"""
        # 创建本地模型
        local_model = FLModel(model_type)
        
        # 创建客户端
        client = FLClient(client_id, local_model)
        
        # 注册到服务器
        self.fl_server.register_client(client)
        self.clients[client_id] = client
        
        return client_id
    
    def add_client_data(self, client_id: str, health_data: List[Dict[str, Any]]):
        """添加客户端健康数据"""
        if client_id in self.clients:
            self.clients[client_id].add_local_data(health_data)
    
    def create_and_train_model(self, model_type: FLModelType, client_ids: List[str] = None, epochs: int = 1) -> Dict[str, Any]:
        """创建并训练模型"""
        # 创建全局模型
        model_id = self.fl_server.create_global_model(model_type)
        
        # 启动训练任务
        job_id = self.fl_server.start_training_job(model_id, client_ids, epochs)
        
        if job_id:
            job = self.fl_server.get_training_job(job_id)
            return {
                "model_id": model_id,
                "job_id": job_id,
                "job_status": job["status"]
            }
        else:
            return {
                "error": "训练任务启动失败"
            }
    
    def get_model_predictions(self, model_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """使用全局模型进行预测"""
        model = self.fl_server.get_global_model(model_id)
        if not model:
            return {"error": f"模型 {model_id} 不存在"}
        
        # 模拟预测，实际实现中会使用模型参数进行预测
        predictions = {
            "model_id": model_id,
            "model_type": model.model_type.value,
            "predictions": {
                "health_risk": "low",
                "syndrome_transition": {"阳虚证": 0.36, "气虚证": 0.35},
                "recommended_plan": "个性化预防方案"
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return predictions
    
    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        return {
            "global_models_count": len(self.fl_server.global_models),
            "clients_count": len(self.fl_server.clients),
            "training_jobs_count": len(self.fl_server.training_jobs),
            "active_training_jobs_count": len([j for j in self.fl_server.training_jobs.values() if j["status"] in [FLTrainingStatus.TRAINING.value, FLTrainingStatus.AGGREGATING.value]]),
            "completed_training_jobs_count": len([j for j in self.fl_server.training_jobs.values() if j["status"] == FLTrainingStatus.COMPLETED.value]),
            "timestamp": datetime.now().isoformat()
        }

# 测试代码
if __name__ == "__main__":
    print("🎋 联邦学习架构保护用户健康数据隐私测试")
    print("=" * 60)
    
    # 创建联邦学习健康数据隐私保护系统
    fl_system = FLHealthDataPrivacySystem()
    
    # 测试1：注册客户端
    print("\n1. 测试注册客户端")
    print("-" * 40)
    
    client_ids = [f"client_{i}" for i in range(5)]
    for client_id in client_ids:
        fl_system.register_client(client_id, FLModelType.HEALTH_RISK_ASSESSMENT)
    
    # 测试2：添加客户端健康数据
    print("\n2. 测试添加客户端健康数据")
    print("-" * 40)
    
    # 模拟健康数据
    for client_id in client_ids:
        health_data = [
            {
                "user_id": f"user_{client_id}",
                "fatigue": random.uniform(0.3, 0.8),
                "sleep_quality": random.uniform(0.4, 0.9),
                "stress_level": random.uniform(0.2, 0.7),
                "digestion": random.uniform(0.3, 0.8),
                "immune_function": random.uniform(0.4, 0.9)
            } for _ in range(10)
        ]
        fl_system.add_client_data(client_id, health_data)
        print(f"✅ 客户端 {client_id} 添加了 {len(health_data)} 条健康数据")
    
    # 测试3：创建并训练模型
    print("\n3. 测试创建并训练模型")
    print("-" * 40)
    
    result = fl_system.create_and_train_model(FLModelType.HEALTH_RISK_ASSESSMENT, epochs=2)
    print(f"✅ 模型创建和训练结果：{result}")
    
    # 测试4：获取系统状态
    print("\n4. 测试获取系统状态")
    print("-" * 40)
    
    status = fl_system.get_system_status()
    print(f"✅ 系统状态：")
    for key, value in status.items():
        print(f"   {key}: {value}")
    
    # 测试5：使用模型进行预测
    print("\n5. 测试使用模型进行预测")
    print("-" * 40)
    
    if "model_id" in result:
        predictions = fl_system.get_model_predictions(result["model_id"], {})
        print(f"✅ 模型预测结果：")
        for key, value in predictions.items():
            if isinstance(value, dict):
                print(f"   {key}: ")
                for sub_key, sub_value in value.items():
                    print(f"     {sub_key}: {sub_value}")
            else:
                print(f"   {key}: {value}")
    
    print("\n" + "=" * 60)
    print("🎉 联邦学习架构测试完成！")
    print("=" * 60)
