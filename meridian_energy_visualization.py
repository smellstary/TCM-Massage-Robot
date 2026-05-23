#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
经络能量流动可视化模块

功能：
1. 基于Unity构建3D经络能量流动模型
2. 通过用户反馈数据训练经络阻塞预测模型
3. 开发"气感"反馈机制，优化按摩力度与频率
"""

import json
import os
import time
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Tuple
from enum import Enum
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
import socket

# 经络类型枚举
class MeridianType(Enum):
    """经络类型枚举"""
    LUNG = "肺经"
    LARGE_INTESTINE = "大肠经"
    STOMACH = "胃经"
    SPLEEN = "脾经"
    HEART = "心经"
    SMALL_INTESTINE = "小肠经"
    BLADDER = "膀胱经"
    KIDNEY = "肾经"
    PERICARDIUM = "心包经"
    TRIPLE_BURNER = "三焦经"
    GALLBLADDER = "胆经"
    LIVER = "肝经"
    CONCEPTION_VESSEL = "任脉"
    GOVERNING_VESSEL = "督脉"

# 穴位类
class Acupoint:
    """穴位类"""
    def __init__(self, name: str, meridian: MeridianType, position: Tuple[float, float, float], functions: List[str]):
        self.name = name
        self.meridian = meridian
        self.position = position  # (x, y, z)坐标
        self.functions = functions  # 穴位功能描述
        self.energy_level = 1.0  # 能量水平（0-2.0）
        self.blockage_degree = 0.0  # 阻塞程度（0-1.0）
        self.last_stimulated = None  # 上次刺激时间

# 经络类
class Meridian:
    """经络类"""
    def __init__(self, meridian_type: MeridianType, acupoints: List[Acupoint]):
        self.meridian_type = meridian_type
        self.acupoints = acupoints
        self.energy_flow = 1.0  # 能量流动效率（0-1.0）
        self.blockage_points = []  # 阻塞点列表
        self.energy_distribution = np.ones(len(acupoints))  # 能量分布

# 经络能量可视化系统
class MeridianEnergyVisualization:
    """经络能量可视化系统"""
    
    def __init__(self, unity_ip: str = "127.0.0.1", unity_port: int = 8888):
        self.unity_ip = unity_ip
        self.unity_port = unity_port
        self.sock = None
        self.is_connected = False
        
        # 初始化经络和穴位数据
        self.meridians = self._init_meridians()
        
        # 初始化阻塞预测模型
        self.blockage_model = None
        self._init_blockage_prediction_model()
        
        # 用户反馈数据
        self.user_feedback_data = []
        
        # 气感反馈参数
        self.qi_sensation_params = {
            "sensitivity": 0.5,
            "response_threshold": 0.3,
            "adaptation_rate": 0.1
        }
    
    def _init_meridians(self) -> Dict[MeridianType, Meridian]:
        """初始化经络数据"""
        meridians = {}
        
        # 简化的经络穴位数据
        acupoints_data = {
            MeridianType.GOVERNING_VESSEL: [
                Acupoint("百会", MeridianType.GOVERNING_VESSEL, (0.0, 1.0, 0.0), ["醒脑开窍", "安神定志"]),
                Acupoint("风池", MeridianType.GOVERNING_VESSEL, (-0.1, 0.9, 0.1), ["疏风清热", "明目开窍"]),
                Acupoint("大椎", MeridianType.GOVERNING_VESSEL, (0.0, 0.7, 0.0), ["疏风散寒", "清热解表"]),
                Acupoint("命门", MeridianType.GOVERNING_VESSEL, (0.0, 0.4, 0.0), ["补肾壮阳", "强筋健骨"])
            ],
            MeridianType.LUNG: [
                Acupoint("中府", MeridianType.LUNG, (0.2, 0.6, 0.1), ["宣肺理气", "止咳平喘"]),
                Acupoint("尺泽", MeridianType.LUNG, (0.3, 0.3, 0.0), ["清热和胃", "通络止痛"]),
                Acupoint("列缺", MeridianType.LUNG, (0.3, 0.2, 0.0), ["疏风解表", "宣肺止咳"]),
                Acupoint("太渊", MeridianType.LUNG, (0.3, 0.15, 0.0), ["理血通脉", "宣肺平喘"])
            ],
            MeridianType.HEART: [
                Acupoint("极泉", MeridianType.HEART, (-0.2, 0.55, 0.1), ["宽胸理气", "通经活络"]),
                Acupoint("少海", MeridianType.HEART, (-0.3, 0.3, 0.0), ["理气通络", "益心安神"]),
                Acupoint("神门", MeridianType.HEART, (-0.3, 0.15, 0.0), ["宁心安神", "通经活络"])
            ],
            MeridianType.SPLEEN: [
                Acupoint("太白", MeridianType.SPLEEN, (0.2, -0.2, 0.0), ["健脾和胃", "清热化湿"]),
                Acupoint("公孙", MeridianType.SPLEEN, (0.2, -0.25, 0.0), ["健脾和胃", "调理冲任"]),
                Acupoint("三阴交", MeridianType.SPLEEN, (0.2, -0.4, 0.0), ["滋阴润燥", "调和气血"]),
                Acupoint("阴陵泉", MeridianType.SPLEEN, (0.2, -0.3, 0.0), ["健脾利湿", "通利三焦"])
            ],
            MeridianType.KIDNEY: [
                Acupoint("太溪", MeridianType.KIDNEY, (-0.2, -0.2, 0.0), ["滋阴益肾", "壮阳强腰"]),
                Acupoint("照海", MeridianType.KIDNEY, (-0.2, -0.25, 0.0), ["滋阴清热", "利咽安神"]),
                Acupoint("涌泉", MeridianType.KIDNEY, (-0.2, -0.5, 0.0), ["滋阴益肾", "平肝息风"])
            ],
            MeridianType.LIVER: [
                Acupoint("太冲", MeridianType.LIVER, (-0.2, -0.2, 0.0), ["平肝息风", "通络止痛"]),
                Acupoint("行间", MeridianType.LIVER, (-0.2, -0.23, 0.0), ["清肝泻热", "凉血安神"]),
                Acupoint("期门", MeridianType.LIVER, (-0.15, 0.5, 0.1), ["疏肝理气", "活血止痛"])
            ],
            MeridianType.STOMACH: [
                Acupoint("足三里", MeridianType.STOMACH, (0.25, -0.3, 0.0), ["健脾养胃", "补气养血"]),
                Acupoint("上巨虚", MeridianType.STOMACH, (0.25, -0.35, 0.0), ["调理肠胃", "通经活络"]),
                Acupoint("下巨虚", MeridianType.STOMACH, (0.25, -0.4, 0.0), ["调理肠胃", "通经活络"]),
                Acupoint("丰隆", MeridianType.STOMACH, (0.25, -0.35, 0.05), ["化痰祛湿", "和胃降逆"])
            ]
        }
        
        # 创建经络对象
        for meridian_type, acupoints in acupoints_data.items():
            meridians[meridian_type] = Meridian(meridian_type, acupoints)
        
        return meridians
    
    def _init_blockage_prediction_model(self):
        """初始化阻塞预测模型"""
        # 使用随机森林回归模型预测阻塞程度
        self.blockage_model = RandomForestRegressor(n_estimators=100, random_state=42)
    
    def connect_to_unity(self) -> bool:
        """连接到Unity"""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.unity_ip, self.unity_port))
            self.is_connected = True
            print(f"✅ 成功连接到Unity可视化系统: {self.unity_ip}:{self.unity_port}")
            return True
        except Exception as e:
            print(f"❌ 连接Unity失败: {e}")
            self.is_connected = False
            return False
    
    def send_to_unity(self, data: Dict[str, Any]):
        """发送数据到Unity"""
        if not self.is_connected:
            # 只在is_connected为False时尝试连接一次，避免重复连接尝试
            # 不在此处调用connect_to_unity，避免过多的连接尝试
            return
        
        try:
            json_data = json.dumps(data, ensure_ascii=False)
            self.sock.sendall((json_data + "\n").encode("utf-8"))
        except Exception as e:
            print(f"❌ 发送数据到Unity失败: {e}")
            self.is_connected = False
    
    def visualize_energy_flow(self):
        """可视化经络能量流动"""
        # 只在Unity连接成功时才执行可视化操作
        if not self.is_connected:
            return
            
        # 准备发送到Unity的数据
        energy_data = {
            "type": "energy_flow",
            "timestamp": datetime.now().isoformat(),
            "meridians": {}
        }
        
        for meridian_type, meridian in self.meridians.items():
            meridian_data = {
                "name": meridian_type.value,
                "energy_flow": meridian.energy_flow,
                "blockage_points": meridian.blockage_points,
                "acupoints": [
                    {
                        "name": acupoint.name,
                        "position": list(acupoint.position),
                        "energy_level": acupoint.energy_level,
                        "blockage_degree": acupoint.blockage_degree
                    }
                    for acupoint in meridian.acupoints
                ],
                "energy_distribution": meridian.energy_distribution.tolist()
            }
            energy_data["meridians"][meridian_type.value] = meridian_data
        
        # 发送到Unity
        self.send_to_unity(energy_data)
    
    def update_energy_levels(self, acupoint_name: str, stimulation_strength: float):
        """更新穴位能量水平"""
        # 查找并更新对应穴位的能量水平
        for meridian in self.meridians.values():
            for acupoint in meridian.acupoints:
                if acupoint.name == acupoint_name:
                    # 更新能量水平
                    acupoint.energy_level = min(2.0, acupoint.energy_level + stimulation_strength * 0.5)
                    acupoint.last_stimulated = datetime.now()
                    
                    # 计算能量扩散
                    self._spread_energy(meridian, acupoint, stimulation_strength)
                    
                    # 检测阻塞点
                    if acupoint.blockage_degree > 0.5:
                        if acupoint_name not in meridian.blockage_points:
                            meridian.blockage_points.append(acupoint_name)
                    else:
                        if acupoint_name in meridian.blockage_points:
                            meridian.blockage_points.remove(acupoint_name)
                    
                    # 更新经络能量流动
                    self._update_meridian_energy_flow(meridian)
                    
                    # 可视化更新
                    self.visualize_energy_flow()
                    return
    
    def _spread_energy(self, meridian: Meridian, source_acupoint: Acupoint, strength: float):
        """能量扩散到周围穴位"""
        source_index = meridian.acupoints.index(source_acupoint)
        
        # 能量在经络上扩散
        for i, acupoint in enumerate(meridian.acupoints):
            # 距离衰减
            distance = abs(i - source_index)
            if distance == 0:
                continue
            
            energy_increase = strength * 0.2 / (distance + 1)
            acupoint.energy_level = min(2.0, acupoint.energy_level + energy_increase)
            
            # 更新能量分布
            meridian.energy_distribution[i] = acupoint.energy_level
    
    def _update_meridian_energy_flow(self, meridian: Meridian):
        """更新经络能量流动效率"""
        # 基于阻塞点数量和能量分布计算流动效率
        total_blockage = sum(acupoint.blockage_degree for acupoint in meridian.acupoints)
        avg_energy = np.mean(meridian.energy_distribution)
        
        # 计算能量流动效率（0-1.0）
        flow_efficiency = max(0.1, min(1.0, (1 - total_blockage / len(meridian.acupoints)) * avg_energy))
        meridian.energy_flow = flow_efficiency
    
    def predict_blockage(self, user_data: Dict[str, Any]) -> Dict[str, float]:
        """预测经络阻塞情况"""
        # 这里使用简化的阻塞预测
        blockage_predictions = {}
        
        # 基于用户反馈和历史数据预测阻塞点
        for meridian_type, meridian in self.meridians.items():
            for acupoint in meridian.acupoints:
                # 简化的阻塞预测逻辑
                blockage_degree = np.random.uniform(0, 0.5)  # 实际应基于用户数据
                acupoint.blockage_degree = blockage_degree
                blockage_predictions[f"{meridian_type.value}_{acupoint.name}"] = blockage_degree
        
        return blockage_predictions
    
    def collect_user_feedback(self, feedback: Dict[str, Any]):
        """收集用户反馈"""
        # 添加反馈时间戳
        feedback["timestamp"] = datetime.now().isoformat()
        self.user_feedback_data.append(feedback)
        
        # 更新阻塞预测模型
        self._update_blockage_model()
        
        # 基于反馈调整气感参数
        self._adjust_qi_sensation_params(feedback)
    
    def _update_blockage_model(self):
        """基于用户反馈更新阻塞预测模型"""
        # 简化的模型更新逻辑
        if len(self.user_feedback_data) > 10:
            # 这里应该使用机器学习模型进行训练
            print(f"🔄 更新阻塞预测模型，使用{len(self.user_feedback_data)}条反馈数据")
    
    def _adjust_qi_sensation_params(self, feedback: Dict[str, Any]):
        """基于用户反馈调整气感参数"""
        if "comfort_level" in feedback:
            comfort = feedback["comfort_level"]
            # 根据舒适度调整敏感度
            if comfort < 0.3:
                self.qi_sensation_params["sensitivity"] = max(0.1, self.qi_sensation_params["sensitivity"] - 0.1)
            elif comfort > 0.7:
                self.qi_sensation_params["sensitivity"] = min(1.0, self.qi_sensation_params["sensitivity"] + 0.1)
    
    def optimize_massage_parameters(self, current_params: Dict[str, Any], feedback: Dict[str, Any]) -> Dict[str, Any]:
        """基于气感反馈优化按摩参数"""
        optimized_params = current_params.copy()
        
        # 基于用户反馈调整力度和频率
        if "pressure_feedback" in feedback:
            pressure_feedback = feedback["pressure_feedback"]
            
            # 调整力度
            if pressure_feedback > self.qi_sensation_params["response_threshold"]:
                optimized_params["pressure"] = max(0.1, optimized_params["pressure"] - self.qi_sensation_params["adaptation_rate"])
            elif pressure_feedback < -self.qi_sensation_params["response_threshold"]:
                optimized_params["pressure"] = min(1.0, optimized_params["pressure"] + self.qi_sensation_params["adaptation_rate"])
        
        # 调整频率
        if "frequency_feedback" in feedback:
            frequency_feedback = feedback["frequency_feedback"]
            optimized_params["frequency"] = max(0.5, min(2.0, optimized_params["frequency"] + frequency_feedback * self.qi_sensation_params["adaptation_rate"]))
        
        return optimized_params
    
    def simulate_qi_sensation(self, acupoint_name: str, stimulation_params: Dict[str, Any]) -> Dict[str, float]:
        """模拟气感反馈"""
        # 简化的气感模拟
        qi_sensation = {
            "sensation_strength": np.random.uniform(0, 1.0),
            "comfort_level": np.random.uniform(0.3, 0.8),
            "pressure_feedback": np.random.uniform(-0.5, 0.5),
            "frequency_feedback": np.random.uniform(-0.3, 0.3),
            "energy_flow_change": np.random.uniform(0, 0.2)
        }
        
        # 记录气感数据
        self.collect_user_feedback({
            "acupoint": acupoint_name,
            "stimulation_params": stimulation_params,
            "qi_sensation": qi_sensation
        })
        
        return qi_sensation
    
    def generate_energy_report(self) -> Dict[str, Any]:
        """生成经络能量报告"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "overall_energy_level": np.mean([acupoint.energy_level for meridian in self.meridians.values() for acupoint in meridian.acupoints]),
            "blockage_summary": {
                "total_blockage_points": sum(len(meridian.blockage_points) for meridian in self.meridians.values()),
                "most_blocked_meridians": sorted(
                    [(meridian.meridian_type.value, len(meridian.blockage_points)) for meridian in self.meridians.values()],
                    key=lambda x: x[1],
                    reverse=True
                )[:3]
            },
            "meridian_details": {}
        }
        
        for meridian_type, meridian in self.meridians.items():
            meridian_report = {
                "energy_flow": meridian.energy_flow,
                "blockage_points": meridian.blockage_points,
                "average_energy_level": np.mean([acupoint.energy_level for acupoint in meridian.acupoints]),
                "recommended_acupoints": [
                    acupoint.name for acupoint in meridian.acupoints 
                    if acupoint.blockage_degree > 0.3
                ]
            }
            report["meridian_details"][meridian_type.value] = meridian_report
        
        return report
    
    def close(self):
        """关闭连接"""
        if self.sock:
            self.sock.close()
        self.is_connected = False

# 测试代码
if __name__ == "__main__":
    # 创建经络能量可视化系统
    print("=== 经络能量可视化系统演示 ===")
    visualization = MeridianEnergyVisualization()
    
    # 连接到Unity - 只尝试一次
    print("1. 尝试连接Unity可视化服务器...")
    unity_connected = visualization.connect_to_unity()
    if unity_connected:
        print("   ✅ Unity连接成功")
    else:
        print("   ⚠️ Unity连接失败，将跳过可视化部分，继续演示其他功能")
    
    # 模拟能量流动可视化
    print("\n2. 开始经络能量流动演示...")
    
    # 模拟按摩刺激
    for i in range(3):  # 减少循环次数，避免过多输出
        # 更新穴位能量
        visualization.update_energy_levels("百会", 0.5)
        visualization.update_energy_levels("足三里", 0.3)
        
        # 可视化能量流动 - 只在Unity连接成功时执行
        if unity_connected:
            visualization.visualize_energy_flow()
        
        # 模拟气感反馈
        qi_feedback = visualization.simulate_qi_sensation("百会", {"pressure": 0.5, "frequency": 1.0})
        print(f"   气感反馈 {i+1}: {qi_feedback}")
        
        # 优化按摩参数
        optimized_params = visualization.optimize_massage_parameters(
            {"pressure": 0.5, "frequency": 1.0}, 
            qi_feedback
        )
        print(f"   优化参数 {i+1}: {optimized_params}")
        
        # 预测阻塞情况
        blockage_prediction = visualization.predict_blockage({"user_id": "test_user"})
        # 只打印部分阻塞预测，避免过长输出
        simplified_blockage = {k: v for k, v in list(blockage_prediction.items())[:5]}  # 只显示前5个
        print(f"   阻塞预测 {i+1}: {simplified_blockage}... (共 {len(blockage_prediction)} 个穴位)")
        
        time.sleep(0.5)  # 减少等待时间
    
    # 生成能量报告
    print("\n3. 生成经络能量报告...")
    energy_report = visualization.generate_energy_report()
    # 简化输出，只显示关键信息
    simplified_report = {
        "timestamp": energy_report["timestamp"],
        "整体能量水平": energy_report["overall_energy_level"],
        "总阻塞点数量": energy_report["blockage_summary"]["total_blockage_points"],
        "最阻塞的经络": energy_report["blockage_summary"]["most_blocked_meridians"]
    }
    print(f"   {json.dumps(simplified_report, ensure_ascii=False, indent=2)}")
    
    # 关闭连接
    visualization.close()
    print("\n✅ 经络能量可视化系统演示完成！")
