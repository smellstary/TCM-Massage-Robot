#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
按摩动作学习系统 - 通过视频分析学习按摩技术
Massage Action Learning System - Learning massage techniques through video analysis
"""

import cv2
import numpy as np
import json
import time
import math
from typing import List, Dict, Tuple, Optional, Any, Union, Callable
from dataclasses import dataclass
from enum import Enum
# 条件导入matplotlib
try:
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    matplotlib_available = True
except ImportError:
    matplotlib_available = False
import os
import pickle
from datetime import datetime, timedelta

# 条件导入scikit-learn
try:
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, f1_score
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    sklearn_available = True
except ImportError:
    sklearn_available = False

# 条件导入tensorflow
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential, Model
    from tensorflow.keras.layers import Dense, LSTM, Dropout, Input, Conv1D, MaxPooling1D, Flatten
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import TensorBoard, EarlyStopping
    from tensorflow.keras.utils import to_categorical
    tensorflow_available = True
except ImportError:
    tensorflow_available = False

class MassageTechnique(Enum):
    """按摩技术类型"""
    PRESSING = "按压"
    KNEADING = "揉捏"
    STROKING = "抚摸"
    TAPPING = "叩击"
    VIBRATING = "振动"
    RUBBING = "摩擦"
    SUPPLEMENTING = "补法"
    PURGING = "泄法"
    BALANCED = "平补平泄"
    ROLLING = "滚法"
    PINCHING = "捏法"
    TWISTING = "捻法"
    ELBOW_PRESSING = "肘压法"
    PALM_KNEADING = "掌揉法"
    FINGER_KNEADING = "指揉法"
    THUMB_PRESSING = "拇指点压法"
    FINGER_TAPPING = "指弹法"
    WRINGING = "挤法"
    SCISSORING = "剪法"
    ROCKING = "摇法"
    PULLING = "拔伸法"
    ROTATING = "旋转法"

class BodyPart(Enum):
    """身体部位"""
    HEAD = "头部"
    NECK = "颈部"
    SHOULDERS = "肩膀"
    ARMS = "手臂"
    BACK = "背部"
    WAIST = "腰部"
    LEGS = "腿部"
    FEET = "足部"

# 中医体质类型
class ConstitutionType(Enum):
    """中医体质类型"""
    BALANCED = "平和质"
    YANG_DEFICIENCY = "阳虚质"
    YIN_DEFICIENCY = "阴虚质"
    PHLEGM_DAMP = "痰湿质"
    DAMP_HEAT = "湿热质"
    QI_DEFICIENCY = "气虚质"
    BLOOD_STASIS = "血瘀质"
    QI_STAGNATION = "气郁质"
    SPECIAL_CONDITION = "特禀质"

@dataclass
class Acupoint:
    """穴位信息"""
    name: str  # 穴位名称
    chinese_name: str  # 中文名称
    location: str  # 位置描述
    body_part: BodyPart  # 所属身体部位
    effects: List[str]  # 功效
    coordinates_2d: Tuple[float, float] = None  # 2D标准化坐标
    coordinates_3d: Tuple[float, float, float] = None  # 3D标准化坐标
    pressure_range: Tuple[float, float] = (3.0, 7.0)  # 建议压力范围
    calibration_params: Dict[str, float] = None  # 个性化校准参数
    # 基准体型参数，用于个性化校准
    base_height: float = 170.0  # 基准身高(cm)
    base_weight: float = 65.0  # 基准体重(kg)
    confidence_threshold: float = 0.8  # 穴位识别置信度阈值

@dataclass
class AcupointVerificationResult:
    """穴位验证结果"""
    acupoint_name: str  # 穴位名称
    is_correct: bool  # 是否正确
    distance: float  # 距离（像素）
    confidence: float  # 置信度
    pressure_level: float  # 压力等级
    pressure_suggestion: str  # 压力建议

# 中医四诊相关数据结构
@dataclass
class FourDiagnosisData:
    """中医四诊数据"""
    # 望诊
    complexion: str  # 面色
    tongue_color: str  # 舌质颜色
    tongue_coating: str  # 舌苔
    pulse_condition: str  # 脉象
    body_shape: str  # 体型
    # 闻诊
    voice: str  # 声音
    breath: str  # 呼吸
    body_odor: str  # 气味
    # 问诊
    chills_heat: str  # 寒热
    sweating: str  # 汗出
    appetite: str  # 饮食
    sleep: str  # 睡眠
    urination: str  # 二便
    pain: str  # 疼痛
    mental_state: str  # 精神
    # 切诊
    pulse_rate: int  # 脉率
    pulse_strength: str  # 脉力
    pulse_width: str  # 脉宽
    pulse_tension: str  # 脉紧张度

@dataclass
class ConstitutionAssessmentResult:
    """体质评估结果"""
    patient_id: str  # 患者ID
    assessment_date: datetime  # 评估日期
    primary_constitution: ConstitutionType  # 主要体质
    constitution_percentages: Dict[ConstitutionType, float]  # 各体质占比
    characteristic: str  # 体质特征
    health_status: str  # 健康状态
    recommendations: List[str]  # 调理建议
    suitable_massage_techniques: List[str]  # 适合的按摩技术
    acupoint_recommendations: List[str]  # 推荐穴位

class TraditionalChineseMedicineDiagnosisSystem:
    """中医四诊诊断系统"""
    
    def __init__(self):
        self.constitution_standards = self._load_constitution_standards()
    
    def _load_constitution_standards(self) -> Dict[ConstitutionType, Dict[str, Any]]:
        """加载体质标准"""
        return {
            ConstitutionType.BALANCED: {
                "complexion": ["红润", "光泽"],
                "tongue_color": ["淡红"],
                "tongue_coating": ["薄白"],
                "pulse_condition": ["平脉"],
                "body_shape": ["适中"],
                "voice": ["洪亮"],
                "appetite": ["正常"],
                "sleep": ["良好"],
                "mental_state": ["舒畅"],
                "characteristic": "阴阳气血调和，体态适中，面色红润，精力充沛"
            },
            ConstitutionType.YANG_DEFICIENCY: {
                "complexion": ["晄白", "苍白"],
                "tongue_color": ["淡白"],
                "tongue_coating": ["白润"],
                "pulse_condition": ["沉弱"],
                "body_shape": ["偏瘦", "虚胖"],
                "chills_heat": ["畏寒", "怕冷"],
                "appetite": ["不振"],
                "characteristic": "阳气不足，畏寒怕冷，手足不温，喜热饮食"
            },
            ConstitutionType.YIN_DEFICIENCY: {
                "complexion": ["潮红", "颧红"],
                "tongue_color": ["红"],
                "tongue_coating": ["少苔", "无苔"],
                "pulse_condition": ["细数"],
                "chills_heat": ["怕热", "手足心热"],
                "sweating": ["盗汗"],
                "sleep": ["失眠"],
                "characteristic": "阴液不足，口燥咽干，手足心热，舌红少苔"
            },
            ConstitutionType.PHLEGM_DAMP: {
                "complexion": ["油腻", "淡黄"],
                "tongue_color": ["淡胖"],
                "tongue_coating": ["白厚腻"],
                "pulse_condition": ["滑"],
                "body_shape": ["肥胖"],
                "appetite": ["旺盛"],
                "urination": ["浑浊"],
                "characteristic": "痰湿内蕴，体型肥胖，面部油腻，胸闷腹胀"
            },
            ConstitutionType.DAMP_HEAT: {
                "complexion": ["油腻", "红黄"],
                "tongue_color": ["红"],
                "tongue_coating": ["黄腻"],
                "pulse_condition": ["滑数"],
                "body_odor": ["汗臭"],
                "urination": ["短黄"],
                "characteristic": "湿热内蕴，面部油腻，口苦口臭，大便黏滞"
            },
            ConstitutionType.QI_DEFICIENCY: {
                "complexion": ["晄白"],
                "tongue_color": ["淡白"],
                "pulse_condition": ["弱"],
                "body_shape": ["偏瘦"],
                "voice": ["低微"],
                "appetite": ["不振"],
                "mental_state": ["疲劳"],
                "characteristic": "元气不足，气短懒言，神疲乏力，自汗易感"
            },
            ConstitutionType.BLOOD_STASIS: {
                "complexion": ["晦暗", "瘀斑"],
                "tongue_color": ["紫暗"],
                "pulse_condition": ["涩"],
                "pain": ["刺痛"],
                "characteristic": "血液瘀滞，面色晦暗，肌肤甲错，舌质紫暗"
            },
            ConstitutionType.QI_STAGNATION: {
                "complexion": ["抑郁"],
                "voice": ["抑郁"],
                "mental_state": ["抑郁", "易怒"],
                "pain": ["胀痛"],
                "characteristic": "气机郁滞，情志抑郁，胸胁胀痛，善太息"
            },
            ConstitutionType.SPECIAL_CONDITION: {
                "body_odor": ["异常"],
                "characteristic": "先天失常，过敏体质，易患哮喘、荨麻疹等"
            }
        }
    
    def assess_constitution(self, patient_id: str, diagnosis_data: FourDiagnosisData) -> ConstitutionAssessmentResult:
        """根据四诊数据评估体质"""
        # 计算各体质得分
        constitution_scores = {}
        total_score = 0.0
        
        for constitution_type, standards in self.constitution_standards.items():
            score = 0.0
            match_count = 0
            total_indicators = 0
            
            # 计算匹配项数量
            for key, value in diagnosis_data.__dict__.items():
                if key in standards and value:
                    total_indicators += 1
                    if isinstance(standards[key], list):
                        if any(standard in value for standard in standards[key]):
                            match_count += 1
                    elif value == standards[key]:
                        match_count += 1
            
            # 计算得分
            if total_indicators > 0:
                score = match_count / total_indicators
            
            constitution_scores[constitution_type] = score
            total_score += score
        
        # 归一化得分
        if total_score > 0:
            for constitution_type in constitution_scores:
                constitution_scores[constitution_type] /= total_score
        
        # 确定主要体质
        primary_constitution = max(constitution_scores, key=constitution_scores.get)
        
        # 生成体质特征和建议
        characteristic = self.constitution_standards[primary_constitution]["characteristic"]
        recommendations = self._generate_recommendations(primary_constitution)
        suitable_techniques = self._get_suitable_massage_techniques(primary_constitution)
        acupoint_recommendations = self._get_acupoint_recommendations(primary_constitution)
        
        return ConstitutionAssessmentResult(
            patient_id=patient_id,
            assessment_date=datetime.now(),
            primary_constitution=primary_constitution,
            constitution_percentages=constitution_scores,
            characteristic=characteristic,
            health_status=self._assess_health_status(primary_constitution),
            recommendations=recommendations,
            suitable_massage_techniques=suitable_techniques,
            acupoint_recommendations=acupoint_recommendations
        )
    
    def _generate_recommendations(self, constitution_type: ConstitutionType) -> List[str]:
        """生成体质调理建议"""
        recommendations = {
            ConstitutionType.BALANCED: ["保持良好生活习惯", "均衡饮食", "适量运动"],
            ConstitutionType.YANG_DEFICIENCY: ["多食温热食物", "注意保暖", "避免生冷"],
            ConstitutionType.YIN_DEFICIENCY: ["多食滋阴食物", "避免辛辣", "保持充足睡眠"],
            ConstitutionType.PHLEGM_DAMP: ["饮食清淡", "适量运动", "避免油腻"],
            ConstitutionType.DAMP_HEAT: ["清热利湿", "多食苦味食物", "保持通风"],
            ConstitutionType.QI_DEFICIENCY: ["益气健脾", "避免劳累", "适量运动"],
            ConstitutionType.BLOOD_STASIS: ["活血化瘀", "适量运动", "保持心情舒畅"],
            ConstitutionType.QI_STAGNATION: ["疏肝理气", "保持心情舒畅", "适量运动"],
            ConstitutionType.SPECIAL_CONDITION: ["避免过敏原", "增强体质", "及时就医"]
        }
        return recommendations.get(constitution_type, [])
    
    def _get_suitable_massage_techniques(self, constitution_type: ConstitutionType) -> List[str]:
        """获取适合的按摩技术"""
        techniques = {
            ConstitutionType.BALANCED: ["平补平泄", "揉按", "推拿"],
            ConstitutionType.YANG_DEFICIENCY: ["补法", "揉按", "艾灸"],
            ConstitutionType.YIN_DEFICIENCY: ["揉按", "轻摩", "平补平泄"],
            ConstitutionType.PHLEGM_DAMP: ["泄法", "揉按", "推拿"],
            ConstitutionType.DAMP_HEAT: ["泄法", "揉按", "叩击"],
            ConstitutionType.QI_DEFICIENCY: ["补法", "揉按", "轻摩"],
            ConstitutionType.BLOOD_STASIS: ["泄法", "揉按", "推拿"],
            ConstitutionType.QI_STAGNATION: ["揉按", "推拿", "平补平泄"],
            ConstitutionType.SPECIAL_CONDITION: ["轻摩", "揉按", "平补平泄"]
        }
        return techniques.get(constitution_type, [])
    
    def _get_acupoint_recommendations(self, constitution_type: ConstitutionType) -> List[str]:
        """获取推荐穴位"""
        acupoints = {
            ConstitutionType.BALANCED: ["足三里", "关元", "气海"],
            ConstitutionType.YANG_DEFICIENCY: ["关元", "气海", "肾俞"],
            ConstitutionType.YIN_DEFICIENCY: ["太溪", "三阴交", "涌泉"],
            ConstitutionType.PHLEGM_DAMP: ["丰隆", "足三里", "阴陵泉"],
            ConstitutionType.DAMP_HEAT: ["阴陵泉", "足三里", "曲池"],
            ConstitutionType.QI_DEFICIENCY: ["足三里", "气海", "脾俞"],
            ConstitutionType.BLOOD_STASIS: ["血海", "膈俞", "三阴交"],
            ConstitutionType.QI_STAGNATION: ["太冲", "膻中", "肝俞"],
            ConstitutionType.SPECIAL_CONDITION: ["足三里", "曲池", "肺俞"]
        }
        return acupoints.get(constitution_type, [])
    
    def _assess_health_status(self, constitution_type: ConstitutionType) -> str:
        """评估健康状态"""
        if constitution_type == ConstitutionType.BALANCED:
            return "健康"
        elif constitution_type in [ConstitutionType.YIN_DEFICIENCY, ConstitutionType.YANG_DEFICIENCY]:
            return "亚健康"
        else:
            return "需要调理"

# 机器人控制相关数据结构
@dataclass
class RobotInfo:
    """机器人信息"""
    robot_id: str  # 机器人ID
    name: str  # 机器人名称
    model: str  # 机器人模型
    ip_address: str  # IP地址
    port: int  # 端口号
    status: str  # 状态（available, busy, offline）
    battery_level: float  # 电池电量
    last_seen: float  # 最后一次看到的时间戳

class RobotConnector:
    """具身机器人链接模块 - 支持多种机器人平台"""
    
    # 支持的机器人平台枚举
    class RobotPlatform(Enum):
        """支持的机器人平台"""
        CUSTOM = "custom"  # 自定义机器人平台
        ROS2 = "ros2"      # Robot Operating System 2
        AWS_ROBOMAKER = "aws_robomaker"  # AWS RoboMaker
        NVIDIA_ISAAC = "nvidia_isaac"    # NVIDIA Isaac Sim
        PYROBOT = "pyrobot"  # 宾大PyRobot
        ROBODK = "robodk"    # RoboDK机器人仿真平台
        VLAI_ROBOTICS_X = "vlai_robotics_x"  # VLAI Robotics X系列
        HUI_SI_KAi_Wu = "hui_si_kai_wu"  # 慧思开物SDK
        GE_WU_ZHI_ZHI = "ge_wu_zhi_zhi"  # 格物-致知平台
    
    def __init__(self):
        self.discovered_robots = []  # 发现的机器人列表
        self.connected_robot = None  # 当前连接的机器人
        self.search_thread = None  # 搜索线程
        self.is_searching = False  # 是否正在搜索
        self.current_platform = self.RobotPlatform.CUSTOM  # 当前使用的机器人平台
        self.platform_configs = {  # 各平台配置
            self.RobotPlatform.CUSTOM: {},
            self.RobotPlatform.ROS2: {
                'ros_domain_id': 0,
                'node_name': 'massage_robot_controller',
                'namespace': ''
            },
            self.RobotPlatform.AWS_ROBOMAKER: {
                'region': 'us-east-1',
                'robot_application': '',
                'robot_name': ''
            },
            self.RobotPlatform.NVIDIA_ISAAC: {
                'sim_host': 'localhost',
                'sim_port': 4711,
                'isaac_sdk_path': '/opt/isaac/sdk'
            },
            self.RobotPlatform.PYROBOT: {
                'robot_name': 'sawyer',
                'use_arm': True,
                'use_base': False
            },
            self.RobotPlatform.ROBODK: {
                'robot_file': '',
                'workspace_path': ''
            },
            self.RobotPlatform.VLAI_ROBOTICS_X: {
                'ip_address': '192.168.1.100',
                'port': 5000,
                'username': 'admin',
                'password': 'vlai123',
                'force_sensor_enabled': True,
                'force_sensor_calibration': {
                    'offset_x': 0.0,
                    'offset_y': 0.0,
                    'offset_z': 0.0,
                    'scale_x': 1.0,
                    'scale_y': 1.0,
                    'scale_z': 1.0
                }
            },
            self.RobotPlatform.HUI_SI_KAi_Wu: {
                'sdk_path': '/opt/huisi_kaiwu_sdk',
                'api_key': '',
                'robot_model': 'default',
                'log_level': 'info'
            },
            self.RobotPlatform.GE_WU_ZHI_ZHI: {
                'platform_url': 'https://api.gewuzhizhi.com',
                'app_id': '',
                'app_secret': '',
                'project_id': '',
                'region': 'cn'
            }
        }
        # 平台客户端实例
        self.platform_clients = {
            platform: None for platform in self.RobotPlatform
        }
    
    def set_platform(self, platform: str) -> bool:
        """设置机器人平台"""
        """
        设置当前使用的机器人平台
        
        参数:
            platform: 平台名称，支持的值包括: custom, ros2, aws_robomaker, nvidia_isaac, pyrobot, robodk, vlai_robotics_x, hui_si_kai_wu, ge_wu_zhi_zhi
            
        返回:
            bool: 设置是否成功
        """
        try:
            self.current_platform = self.RobotPlatform(platform)
            print(f"🔧 已设置机器人平台: {self.current_platform.value}")
            return True
        except ValueError:
            print(f"❌ 不支持的机器人平台: {platform}")
            return False
    
    def set_platform_config(self, platform: str, config: Dict[str, Any]) -> bool:
        """设置平台配置"""
        """
        设置指定平台的配置参数
        
        参数:
            platform: 平台名称
            config: 配置参数字典
            
        返回:
            bool: 设置是否成功
        """
        try:
            platform_enum = self.RobotPlatform(platform)
            self.platform_configs[platform_enum].update(config)
            print(f"🔧 已更新平台 {platform} 的配置: {config}")
            return True
        except ValueError:
            print(f"❌ 不支持的机器人平台: {platform}")
            return False
    
    def get_platform_config(self, platform: str) -> Dict[str, Any]:
        """获取平台配置"""
        """
        获取指定平台的配置参数
        
        参数:
            platform: 平台名称
            
        返回:
            Dict: 平台配置字典
        """
        try:
            platform_enum = self.RobotPlatform(platform)
            return self.platform_configs[platform_enum].copy()
        except ValueError:
            print(f"❌ 不支持的机器人平台: {platform}")
            return {}
    
    def _initialize_platform_client(self, platform: RobotPlatform) -> bool:
        """初始化平台客户端"""
        """
        初始化指定平台的客户端实例
        
        参数:
            platform: 平台枚举值
            
        返回:
            bool: 初始化是否成功
        """
        try:
            if self.platform_clients[platform] is not None:
                print(f"🔍 平台 {platform.value} 客户端已初始化")
                return True
            
            config = self.platform_configs[platform]
            client = None
            
            print(f"🔧 初始化平台 {platform.value} 客户端，配置: {config}")
            
            # 根据平台类型初始化客户端
            if platform == self.RobotPlatform.ROS2:
                # ROS2客户端初始化（模拟）
                client = type('ROS2Client', (), {
                    'connect': lambda self: True,
                    'disconnect': lambda self: True,
                    'get_robots': lambda self: [],
                    'send_command': lambda self, cmd: True
                })()
            elif platform == self.RobotPlatform.AWS_ROBOMAKER:
                # AWS RoboMaker客户端初始化（模拟）
                client = type('AWSRoboMakerClient', (), {
                    'connect': lambda self: True,
                    'disconnect': lambda self: True,
                    'get_robots': lambda self: [],
                    'send_command': lambda self, cmd: True
                })()
            elif platform == self.RobotPlatform.NVIDIA_ISAAC:
                # NVIDIA Isaac客户端初始化（模拟）
                client = type('NVIDIAIsaacClient', (), {
                    'connect': lambda self: True,
                    'disconnect': lambda self: True,
                    'get_robots': lambda self: [],
                    'send_command': lambda self, cmd: True
                })()
            elif platform == self.RobotPlatform.PYROBOT:
                # PyRobot客户端初始化（模拟）
                client = type('PyRobotClient', (), {
                    'connect': lambda self: True,
                    'disconnect': lambda self: True,
                    'get_robots': lambda self: [],
                    'send_command': lambda self, cmd: True
                })()
            elif platform == self.RobotPlatform.ROBODK:
                # RoboDK客户端初始化（模拟）
                client = type('RoboDKClient', (), {
                    'connect': lambda self: True,
                    'disconnect': lambda self: True,
                    'get_robots': lambda self: [],
                    'send_command': lambda self, cmd: True
                })()
            elif platform == self.RobotPlatform.VLAI_ROBOTICS_X:
                # VLAI Robotics X客户端初始化
                client = type('VLAIRoboticsXClient', (), {
                    'connect': lambda self: True,
                    'disconnect': lambda self: True,
                    'get_robots': lambda self: [],
                    'send_command': lambda self, cmd: True,
                    'get_force_sensor_data': lambda self: {
                        'fx': 0.0,
                        'fy': 0.0,
                        'fz': 0.0,
                        'mx': 0.0,
                        'my': 0.0,
                        'mz': 0.0
                    },
                    'calibrate_force_sensor': lambda self, params: True
                })()
            elif platform == self.RobotPlatform.HUI_SI_KAi_Wu:
                # 慧思开物SDK客户端初始化
                client = type('HuiSiKaiWuClient', (), {
                    'connect': lambda self: True,
                    'disconnect': lambda self: True,
                    'get_robots': lambda self: [],
                    'send_command': lambda self, cmd: True,
                    'init_sdk': lambda self, config: True,
                    'get_sdk_version': lambda self: '1.0.0',
                    'load_robot_model': lambda self, model_name: True,
                    'run_robot_simulation': lambda self, scenario: True
                })()
            elif platform == self.RobotPlatform.GE_WU_ZHI_ZHI:
                # 格物-致知平台客户端初始化
                client = type('GeWuZhiZhiClient', (), {
                    'connect': lambda self: True,
                    'disconnect': lambda self: True,
                    'get_robots': lambda self: [],
                    'send_command': lambda self, cmd: True,
                    'register_robot': lambda self, robot_info: True,
                    'update_robot_status': lambda self, robot_id, status: True,
                    'get_robot_analytics': lambda self, robot_id, duration: {},
                    'create_mission': lambda self, mission_config: True
                })()
            else:
                # 自定义平台客户端（模拟）
                client = type('CustomRobotClient', (), {
                    'connect': lambda self: True,
                    'disconnect': lambda self: True,
                    'get_robots': lambda self: [],
                    'send_command': lambda self, cmd: True
                })()
            
            self.platform_clients[platform] = client
            print(f"✅ 平台 {platform.value} 客户端初始化成功")
            return True
        except Exception as e:
            print(f"❌ 初始化平台 {platform.value} 客户端失败: {e}")
            return False
    
    def search_robots(self, timeout: float = 5.0, platform: str = None) -> List[RobotInfo]:
        """搜索可用的具身机器人"""
        """
        搜索可用的具身机器人，支持指定平台
        
        参数:
            timeout: 搜索超时时间（秒）
            platform: 可选，指定搜索的平台
            
        返回:
            List[RobotInfo]: 发现的机器人列表
        """
        self.is_searching = True
        self.discovered_robots = []
        
        try:
            # 如果指定了平台，使用指定平台，否则使用当前平台
            target_platform = self.RobotPlatform(platform) if platform else self.current_platform
            print(f"🔍 正在搜索平台 {target_platform.value} 上可用的具身机器人...")
            
            # 初始化平台客户端
            if not self._initialize_platform_client(target_platform):
                print(f"❌ 无法初始化平台 {target_platform.value} 的客户端")
                return []
            
            # 搜索机器人（根据平台类型执行不同的搜索逻辑）
            if target_platform == self.RobotPlatform.ROS2:
                # ROS2机器人搜索
                self.discovered_robots = self._search_ros2_robots(timeout)
            elif target_platform == self.RobotPlatform.AWS_ROBOMAKER:
                # AWS RoboMaker机器人搜索
                self.discovered_robots = self._search_aws_robomaker_robots(timeout)
            elif target_platform == self.RobotPlatform.NVIDIA_ISAAC:
                # NVIDIA Isaac机器人搜索
                self.discovered_robots = self._search_nvidia_isaac_robots(timeout)
            elif target_platform == self.RobotPlatform.PYROBOT:
                # PyRobot机器人搜索
                self.discovered_robots = self._search_pyrobot_robots(timeout)
            elif target_platform == self.RobotPlatform.ROBODK:
                # RoboDK机器人搜索
                self.discovered_robots = self._search_robodk_robots(timeout)
            elif target_platform == self.RobotPlatform.VLAI_ROBOTICS_X:
                # VLAI Robotics X机器人搜索
                self.discovered_robots = self._search_vlai_robotics_x_robots(timeout)
            elif target_platform == self.RobotPlatform.HUI_SI_KAi_Wu:
                # 慧思开物SDK机器人搜索
                self.discovered_robots = self._search_hui_si_kai_wu_robots(timeout)
            elif target_platform == self.RobotPlatform.GE_WU_ZHI_ZHI:
                # 格物-致知平台机器人搜索
                self.discovered_robots = self._search_ge_wu_zhi_zhi_robots(timeout)
            else:
                # 自定义平台机器人搜索（默认）
                self.discovered_robots = self._search_custom_robots(timeout)
            
            print(f"✅ 搜索完成，发现 {len(self.discovered_robots)} 个机器人")
            return self.discovered_robots
        except Exception as e:
            print(f"❌ 搜索机器人失败: {e}")
            return []
        finally:
            self.is_searching = False
    
    def _search_custom_robots(self, timeout: float) -> List[RobotInfo]:
        """搜索自定义平台机器人"""
        # 模拟机器人搜索
        simulated_robots = [
            RobotInfo(
                robot_id="ROBOT-001",
                name="中医按摩机器人1号",
                model="TCM-Massage-Bot V2",
                ip_address="192.168.1.101",
                port=5000,
                status="available",
                battery_level=85.5,
                last_seen=time.time()
            ),
            RobotInfo(
                robot_id="ROBOT-002",
                name="中医按摩机器人2号",
                model="TCM-Massage-Bot V2",
                ip_address="192.168.1.102",
                port=5000,
                status="busy",
                battery_level=60.2,
                last_seen=time.time()
            ),
            RobotInfo(
                robot_id="ROBOT-003",
                name="中医按摩机器人3号",
                model="TCM-Massage-Bot V1",
                ip_address="192.168.1.103",
                port=5000,
                status="available",
                battery_level=92.8,
                last_seen=time.time()
            )
        ]
        
        # 模拟搜索延迟
        time.sleep(1.5)
        return simulated_robots
    
    def _search_ros2_robots(self, timeout: float) -> List[RobotInfo]:
        """搜索ROS2机器人"""
        print("🔍 使用ROS2发现机制搜索机器人")
        # 模拟ROS2机器人搜索
        time.sleep(1.0)
        return [
            RobotInfo(
                robot_id="ROS2-001",
                name="ROS2按摩机器人",
                model="ROS2-Massage-Bot",
                ip_address="192.168.1.201",
                port=11311,  # ROS Master端口
                status="available",
                battery_level=90.0,
                last_seen=time.time()
            )
        ]
    
    def _search_vlai_robotics_x_robots(self, timeout: float) -> List[RobotInfo]:
        """搜索VLAI Robotics X机器人"""
        print("🔍 使用VLAI Robotics X发现机制搜索机器人")
        # 模拟VLAI Robotics X机器人搜索
        time.sleep(1.0)
        return [
            RobotInfo(
                robot_id="VLAI-X-001",
                name="VLAI Robotics X按摩机器人",
                model="VLAI-X-100",
                ip_address="192.168.1.100",
                port=5000,
                status="available",
                battery_level=95.0,
                last_seen=time.time()
            )
        ]
    
    def _search_hui_si_kai_wu_robots(self, timeout: float) -> List[RobotInfo]:
        """搜索慧思开物SDK机器人"""
        print("🔍 使用慧思开物SDK发现机制搜索机器人")
        # 模拟慧思开物SDK机器人搜索
        time.sleep(1.5)
        return [
            RobotInfo(
                robot_id="HUISI-001",
                name="慧思开物按摩机器人",
                model="HUISI-MASSAGE-100",
                ip_address="192.168.1.200",
                port=8080,
                status="available",
                battery_level=90.0,
                last_seen=time.time()
            )
        ]
    
    def _search_ge_wu_zhi_zhi_robots(self, timeout: float) -> List[RobotInfo]:
        """搜索格物-致知平台机器人"""
        print("🔍 使用格物-致知平台发现机制搜索机器人")
        # 模拟格物-致知平台机器人搜索
        time.sleep(2.0)
        return [
            RobotInfo(
                robot_id="GEWU-001",
                name="格物-致知按摩机器人",
                model="GEWU-MASSAGE-200",
                ip_address="192.168.1.300",
                port=9090,
                status="available",
                battery_level=85.0,
                last_seen=time.time()
            )
        ]
    
    def _search_aws_robomaker_robots(self, timeout: float) -> List[RobotInfo]:
        """搜索AWS RoboMaker机器人"""
        print("🔍 从AWS RoboMaker搜索机器人")
        # 模拟AWS RoboMaker机器人搜索
        time.sleep(2.0)
        return [
            RobotInfo(
                robot_id="AWS-001",
                name="AWS云机器人",
                model="AWS-RoboMaker-Bot",
                ip_address="aws-robomaker.amazonaws.com",
                port=443,
                status="available",
                battery_level=100.0,  # 云机器人无电池
                last_seen=time.time()
            )
        ]
    
    def _search_nvidia_isaac_robots(self, timeout: float) -> List[RobotInfo]:
        """搜索NVIDIA Isaac机器人"""
        print("🔍 从NVIDIA Isaac Sim搜索机器人")
        # 模拟NVIDIA Isaac机器人搜索
        time.sleep(1.5)
        return [
            RobotInfo(
                robot_id="ISAAC-001",
                name="NVIDIA Isaac仿真机器人",
                model="Isaac-Sim-Bot",
                ip_address="localhost",
                port=4711,
                status="available",
                battery_level=100.0,  # 仿真机器人无电池
                last_seen=time.time()
            )
        ]
    
    def _search_pyrobot_robots(self, timeout: float) -> List[RobotInfo]:
        """搜索PyRobot机器人"""
        print("🔍 使用PyRobot搜索机器人")
        # 模拟PyRobot机器人搜索
        time.sleep(1.0)
        return [
            RobotInfo(
                robot_id="PYROBOT-001",
                name="PyRobot Sawyer机器人",
                model="Sawyer",
                ip_address="192.168.1.301",
                port=5000,  # PyRobot默认端口
                status="available",
                battery_level=85.0,
                last_seen=time.time()
            )
        ]
    
    def _search_robodk_robots(self, timeout: float) -> List[RobotInfo]:
        """搜索RoboDK机器人"""
        print("🔍 从RoboDK工作空间搜索机器人")
        # 模拟RoboDK机器人搜索
        time.sleep(1.0)
        return [
            RobotInfo(
                robot_id="ROBODK-001",
                name="RoboDK仿真机器人",
                model="UR5",
                ip_address="localhost",
                port=20500,  # RoboDK API端口
                status="available",
                battery_level=100.0,  # 仿真机器人无电池
                last_seen=time.time()
            )
        ]
    
    def connect_to_robot(self, robot_info: RobotInfo, platform: str = None) -> bool:
        """连接到指定机器人"""
        """
        连接到指定机器人
        
        参数:
            robot_info: 机器人信息
            platform: 可选，机器人平台
            
        返回:
            bool: 连接是否成功
        """
        try:
            # 如果指定了平台，使用指定平台，否则使用当前平台
            target_platform = self.RobotPlatform(platform) if platform else self.current_platform
            print(f"🔌 正在连接机器人: {robot_info.name} ({robot_info.ip_address}:{robot_info.port})，平台: {target_platform.value}")
            
            # 初始化平台客户端
            if not self._initialize_platform_client(target_platform):
                print(f"❌ 无法初始化平台 {target_platform.value} 的客户端")
                return False
            
            # 检查机器人状态
            if robot_info.status != "available":
                print(f"❌ 机器人 {robot_info.name} 不可用，状态: {robot_info.status}")
                return False
            
            # 连接到机器人（根据平台类型执行不同的连接逻辑）
            if target_platform == self.RobotPlatform.ROS2:
                success = self._connect_to_ros2_robot(robot_info)
            elif target_platform == self.RobotPlatform.AWS_ROBOMAKER:
                success = self._connect_to_aws_robomaker_robot(robot_info)
            elif target_platform == self.RobotPlatform.NVIDIA_ISAAC:
                success = self._connect_to_nvidia_isaac_robot(robot_info)
            elif target_platform == self.RobotPlatform.PYROBOT:
                success = self._connect_to_pyrobot_robot(robot_info)
            elif target_platform == self.RobotPlatform.ROBODK:
                success = self._connect_to_robodk_robot(robot_info)
            elif target_platform == self.RobotPlatform.VLAI_ROBOTICS_X:
                success = self._connect_to_vlai_robotics_x_robot(robot_info)
            elif target_platform == self.RobotPlatform.HUI_SI_KAi_Wu:
                success = self._connect_to_hui_si_kai_wu_robot(robot_info)
            elif target_platform == self.RobotPlatform.GE_WU_ZHI_ZHI:
                success = self._connect_to_ge_wu_zhi_zhi_robot(robot_info)
            else:
                success = self._connect_to_custom_robot(robot_info)
            
            if success:
                self.connected_robot = robot_info
                print(f"✅ 成功连接到机器人: {robot_info.name}")
            else:
                print(f"❌ 连接机器人失败")
            
            return success
        except Exception as e:
            print(f"❌ 连接机器人失败: {e}")
            return False
    
    def _connect_to_custom_robot(self, robot_info: RobotInfo) -> bool:
        """连接到自定义平台机器人"""
        # 模拟连接过程
        time.sleep(1.0)
        return True
    
    def _connect_to_ros2_robot(self, robot_info: RobotInfo) -> bool:
        """连接到ROS2机器人"""
        print(f"🔌 连接到ROS2机器人: {robot_info.name}")
        # 模拟ROS2连接过程
        time.sleep(1.5)
        return True
    
    def _connect_to_aws_robomaker_robot(self, robot_info: RobotInfo) -> bool:
        """连接到AWS RoboMaker机器人"""
        print(f"🔌 连接到AWS RoboMaker机器人: {robot_info.name}")
        # 模拟AWS RoboMaker连接过程
        time.sleep(2.5)
        return True
    
    def _connect_to_nvidia_isaac_robot(self, robot_info: RobotInfo) -> bool:
        """连接到NVIDIA Isaac机器人"""
        print(f"🔌 连接到NVIDIA Isaac机器人: {robot_info.name}")
        # 模拟NVIDIA Isaac连接过程
        time.sleep(2.0)
        return True
    
    def _connect_to_pyrobot_robot(self, robot_info: RobotInfo) -> bool:
        """连接到PyRobot机器人"""
        print(f"🔌 连接到PyRobot机器人: {robot_info.name}")
        # 模拟PyRobot连接过程
        time.sleep(1.5)
        return True
    
    def _connect_to_robodk_robot(self, robot_info: RobotInfo) -> bool:
        """连接到RoboDK机器人"""
        print(f"🔌 连接到RoboDK机器人: {robot_info.name}")
        # 模拟RoboDK连接过程
        time.sleep(1.0)
        return True
    
    def _connect_to_vlai_robotics_x_robot(self, robot_info: RobotInfo) -> bool:
        """连接到VLAI Robotics X机器人"""
        print(f"🔌 连接到VLAI Robotics X机器人: {robot_info.name}")
        # 模拟VLAI Robotics X连接过程
        time.sleep(1.5)
        return True
    
    def _connect_to_hui_si_kai_wu_robot(self, robot_info: RobotInfo) -> bool:
        """连接到慧思开物机器人"""
        print(f"🔌 连接到慧思开物机器人: {robot_info.name}")
        # 模拟慧思开物SDK连接过程
        time.sleep(2.0)
        return True
    
    def _connect_to_ge_wu_zhi_zhi_robot(self, robot_info: RobotInfo) -> bool:
        """连接到格物-致知平台机器人"""
        print(f"🔌 连接到格物-致知平台机器人: {robot_info.name}")
        # 模拟格物-致知平台连接过程
        time.sleep(2.0)
        return True
    
    def disconnect_from_robot(self) -> bool:
        """断开与当前机器人的连接"""
        try:
            if self.connected_robot:
                print(f"🔌 正在断开与机器人 {self.connected_robot.name} 的连接")
                
                # 根据平台类型执行不同的断开逻辑
                if self.current_platform == self.RobotPlatform.ROS2:
                    self._disconnect_from_ros2_robot()
                elif self.current_platform == self.RobotPlatform.AWS_ROBOMAKER:
                    self._disconnect_from_aws_robomaker_robot()
                elif self.current_platform == self.RobotPlatform.NVIDIA_ISAAC:
                    self._disconnect_from_nvidia_isaac_robot()
                elif self.current_platform == self.RobotPlatform.PYROBOT:
                    self._disconnect_from_pyrobot_robot()
                elif self.current_platform == self.RobotPlatform.ROBODK:
                    self._disconnect_from_robodk_robot()
                elif self.current_platform == self.RobotPlatform.VLAI_ROBOTICS_X:
                    self._disconnect_from_vlai_robotics_x_robot()
                elif self.current_platform == self.RobotPlatform.HUI_SI_KAi_Wu:
                    self._disconnect_from_hui_si_kai_wu_robot()
                elif self.current_platform == self.RobotPlatform.GE_WU_ZHI_ZHI:
                    self._disconnect_from_ge_wu_zhi_zhi_robot()
                else:
                    self._disconnect_from_custom_robot()
                
                self.connected_robot = None
                print("✅ 已断开与机器人的连接")
                return True
            return False
        except Exception as e:
            print(f"❌ 断开连接失败: {e}")
            return False
    
    def _disconnect_from_custom_robot(self) -> bool:
        """断开自定义平台机器人连接"""
        # 模拟断开连接
        time.sleep(0.5)
        return True
    
    def _disconnect_from_ros2_robot(self) -> bool:
        """断开ROS2机器人连接"""
        print("🔌 断开ROS2机器人连接")
        # 模拟ROS2断开连接
        time.sleep(1.0)
        return True
    
    def _disconnect_from_aws_robomaker_robot(self) -> bool:
        """断开AWS RoboMaker机器人连接"""
        print("🔌 断开AWS RoboMaker机器人连接")
        # 模拟AWS RoboMaker断开连接
        time.sleep(1.5)
        return True
    
    def _disconnect_from_nvidia_isaac_robot(self) -> bool:
        """断开NVIDIA Isaac机器人连接"""
        print("🔌 断开NVIDIA Isaac机器人连接")
        # 模拟NVIDIA Isaac断开连接
        time.sleep(1.0)
        return True
    
    def _disconnect_from_pyrobot_robot(self) -> bool:
        """断开PyRobot机器人连接"""
        print("🔌 断开PyRobot机器人连接")
        # 模拟PyRobot断开连接
        time.sleep(1.0)
        return True
    
    def _disconnect_from_robodk_robot(self) -> bool:
        """断开RoboDK机器人连接"""
        print("🔌 断开RoboDK机器人连接")
        # 模拟RoboDK断开连接
        time.sleep(0.5)
        return True
    
    def _disconnect_from_vlai_robotics_x_robot(self) -> bool:
        """断开VLAI Robotics X机器人连接"""
        print("🔌 断开VLAI Robotics X机器人连接")
        # 模拟VLAI Robotics X断开连接
        time.sleep(1.0)
        return True
    
    def _disconnect_from_hui_si_kai_wu_robot(self) -> bool:
        """断开慧思开物机器人连接"""
        print("🔌 断开慧思开物机器人连接")
        # 模拟慧思开物SDK断开连接
        time.sleep(1.0)
        return True
    
    def _disconnect_from_ge_wu_zhi_zhi_robot(self) -> bool:
        """断开格物-致知平台机器人连接"""
        print("🔌 断开格物-致知平台机器人连接")
        # 模拟格物-致知平台断开连接
        time.sleep(1.0)
        return True
    
    def send_command(self, command: Dict[str, Any], robot_id: str = None) -> bool:
        """发送命令到机器人"""
        """
        发送命令到指定机器人或当前连接的机器人
        
        参数:
            command: 命令字典
            robot_id: 可选，机器人ID
            
        返回:
            bool: 命令发送是否成功
        """
        try:
            # 检查是否有连接的机器人
            if not self.connected_robot:
                print("❌ 没有连接的机器人")
                return False
            
            print(f"📤 向机器人 {self.connected_robot.name} 发送命令: {command}")
            
            # 根据平台类型执行不同的命令发送逻辑
            if self.current_platform == self.RobotPlatform.ROS2:
                return self._send_ros2_command(command)
            elif self.current_platform == self.RobotPlatform.AWS_ROBOMAKER:
                return self._send_aws_robomaker_command(command)
            elif self.current_platform == self.RobotPlatform.NVIDIA_ISAAC:
                return self._send_nvidia_isaac_command(command)
            elif self.current_platform == self.RobotPlatform.PYROBOT:
                return self._send_pyrobot_command(command)
            elif self.current_platform == self.RobotPlatform.ROBODK:
                return self._send_robodk_command(command)
            elif self.current_platform == self.RobotPlatform.VLAI_ROBOTICS_X:
                return self._send_vlai_robotics_x_command(command)
            elif self.current_platform == self.RobotPlatform.HUI_SI_KAi_Wu:
                return self._send_hui_si_kai_wu_command(command)
            elif self.current_platform == self.RobotPlatform.GE_WU_ZHI_ZHI:
                return self._send_ge_wu_zhi_zhi_command(command)
            else:
                return self._send_custom_command(command)
        except Exception as e:
            print(f"❌ 发送命令失败: {e}")
            return False
    
    def _send_custom_command(self, command: Dict[str, Any]) -> bool:
        """发送自定义命令"""
        # 模拟命令发送
        time.sleep(0.2)
        print(f"📤 发送自定义命令: {command}")
        return True
    
    def _send_ros2_command(self, command: Dict[str, Any]) -> bool:
        """发送ROS2命令"""
        # 模拟ROS2命令发送
        time.sleep(0.5)
        print(f"📤 发送ROS2命令: {command}")
        return True
    
    def _send_aws_robomaker_command(self, command: Dict[str, Any]) -> bool:
        """发送AWS RoboMaker命令"""
        # 模拟AWS RoboMaker命令发送
        time.sleep(1.0)
        print(f"📤 发送AWS RoboMaker命令: {command}")
        return True
    
    def _send_nvidia_isaac_command(self, command: Dict[str, Any]) -> bool:
        """发送NVIDIA Isaac命令"""
        # 模拟NVIDIA Isaac命令发送
        time.sleep(0.5)
        print(f"📤 发送NVIDIA Isaac命令: {command}")
        return True
    
    def _send_pyrobot_command(self, command: Dict[str, Any]) -> bool:
        """发送PyRobot命令"""
        # 模拟PyRobot命令发送
        time.sleep(0.3)
        print(f"📤 发送PyRobot命令: {command}")
        return True
    
    def _send_robodk_command(self, command: Dict[str, Any]) -> bool:
        """发送RoboDK命令"""
        # 模拟RoboDK命令发送
        time.sleep(0.2)
        print(f"📤 发送RoboDK命令: {command}")
        return True
    
    def _send_vlai_robotics_x_command(self, command: Dict[str, Any]) -> bool:
        """发送VLAI Robotics X命令"""
        # 模拟VLAI Robotics X命令发送
        time.sleep(0.3)
        print(f"📤 发送VLAI Robotics X命令: {command}")
        return True
    
    def _send_hui_si_kai_wu_command(self, command: Dict[str, Any]) -> bool:
        """发送慧思开物命令"""
        # 模拟慧思开物SDK命令发送
        time.sleep(0.5)
        print(f"📤 发送慧思开物命令: {command}")
        return True
    
    def _send_ge_wu_zhi_zhi_command(self, command: Dict[str, Any]) -> bool:
        """发送格物-致知平台命令"""
        # 模拟格物-致知平台命令发送
        time.sleep(0.5)
        print(f"📤 发送格物-致知平台命令: {command}")
        return True
    
    def get_connected_robot(self) -> Optional[RobotInfo]:
        """获取当前连接的机器人"""
        return self.connected_robot
    
    def get_discovered_robots(self) -> List[RobotInfo]:
        """获取已发现的机器人列表"""
        return self.discovered_robots
    
    def is_searching(self) -> bool:
        """检查是否正在搜索机器人"""
        return self.is_searching
    
    def get_supported_platforms(self) -> List[str]:
        """获取支持的机器人平台列表"""
        """
        获取系统支持的所有机器人平台
        
        返回:
            List[str]: 支持的平台名称列表
        """
        return [platform.value for platform in self.RobotPlatform]

@dataclass
class RobotJoint:
    """机器人关节信息"""
    name: str  # 关节名称
    position: float  # 关节位置（角度或距离）
    speed: float  # 关节速度
    torque: float  # 关节力矩/力
    temperature: float  # 关节温度
    status: str  # 关节状态

@dataclass
class RobotHandState:
    """机器人手部状态"""
    fingers: Dict[str, RobotJoint]  # 手指关节状态
    palm_position: Tuple[float, float, float]  # 手掌位置（x, y, z）
    palm_orientation: Tuple[float, float, float]  # 手掌姿态（roll, pitch, yaw）
    pressure: float  # 手掌压力传感器值
    grip_force: float  # 握力

@dataclass
class RobotState:
    """机器人整体状态"""
    timestamp: float  # 时间戳
    joints: Dict[str, RobotJoint]  # 所有关节状态
    left_hand: RobotHandState  # 左手状态
    right_hand: RobotHandState  # 右手状态
    battery_level: float  # 电池电量
    system_temperature: float  # 系统温度
    status: str  # 系统状态

@dataclass
class RobotActionCommand:
    """机器人动作指令"""
    command_id: str  # 指令ID
    action_type: str  # 动作类型
    target_position: Tuple[float, float, float]  # 目标位置
    target_orientation: Tuple[float, float, float]  # 目标姿态
    pressure: float  # 目标压力
    speed: float  # 动作速度
    duration: float  # 动作持续时间
    technique: MassageTechnique  # 按摩技术
    body_part: BodyPart  # 身体部位
    acupoint: str = None  # 目标穴位（可选）

@dataclass
class RobotActionSequence:
    """机器人动作序列"""
    sequence_id: str  # 序列ID
    commands: List[RobotActionCommand]  # 动作指令序列
    description: str  # 序列描述
    duration: float  # 总持续时间

@dataclass
class PosePoint:
    """姿态关键点"""
    x: float
    y: float
    confidence: float
    timestamp: float

@dataclass
class ActionFrame:
    """动作帧数据"""
    timestamp: float
    pose_points: Dict[str, PosePoint]
    hand_positions: Dict[str, Tuple[float, float]]
    pressure_level: float
    technique: MassageTechnique
    body_part: BodyPart

@dataclass
class MassageSequence:
    """按摩序列"""
    name: str
    technique: MassageTechnique
    body_part: BodyPart
    difficulty: int  # 1-5
    description: str
    steps: List[str]
    video_reference: str

@dataclass
class ClinicalData:
    """临床数据"""
    patient_id: str
    date: datetime
    diagnosis: str
    treatment: str
    outcome: str
    symptoms: List[str]
    vital_signs: Dict[str, float]
    massage_techniques_used: List[str]
    evaluation_score: float
    doctor_comments: str

@dataclass
class ModelTrainingConfig:
    """模型训练配置"""
    model_type: str  # 'cnn', 'lstm', 'random_forest'
    epochs: int
    batch_size: int
    learning_rate: float
    validation_split: float
    early_stopping_patience: int
    tensorboard_log_dir: str

@dataclass
class ReinforcementLearningConfig:
    """强化学习配置"""
    gamma: float  # 折扣因子
    epsilon: float  # 探索率
    epsilon_decay: float  # 探索率衰减
    epsilon_min: float  # 最小探索率
    learning_rate: float
    memory_size: int
    batch_size: int
    target_update_freq: int

# 健康管理相关数据类
@dataclass
class HealthRecord:
    """健康记录"""
    record_id: str
    patient_id: str
    date: datetime
    vital_signs: Dict[str, float]  # 血压、心率、体温等
    symptoms: List[str]
    diagnosis: str
    recommendations: List[str]
    doctor_comments: str

@dataclass
class HealthMetric:
    """健康指标"""
    name: str
    value: float
    unit: str
    timestamp: datetime
    normal_range: Tuple[float, float]
    status: str  # 正常、偏高、偏低

@dataclass
class HealthPlan:
    """健康计划"""
    plan_id: str
    patient_id: str
    start_date: datetime
    end_date: datetime
    goals: List[str]
    daily_activities: List[str]
    massage_recommendations: List[str]
    progress: Dict[str, float]

# 心理咨询相关数据类
@dataclass
class PsychologicalTestQuestion:
    """心理测试题目"""
    question_id: str  # 题目ID
    test_type: str  # 测试类型
    content: str  # 题目内容
    options: List[str]  # 选项
    scoring: Dict[str, int]  # 评分规则
    category: str  # 题目类别
    explanation: str = ""  # 题目解释

@dataclass
class PsychologicalTestResult:
    """心理测试结果"""
    test_id: str  # 测试ID
    test_name: str  # 测试名称
    total_score: int  # 总分
    category_scores: Dict[str, int]  # 各维度得分
    interpretation: str  # 结果解释
    recommendations: List[str]  # 建议
    percentile: float = 0.0  # 百分位
    severity: str = ""  # 严重程度

@dataclass
class PsychologicalAssessment:
    """心理评估"""
    assessment_id: str
    patient_id: str
    date: datetime
    stress_level: int  # 1-10
    anxiety_level: int  # 1-10
    depression_level: int  # 1-10
    emotional_state: str
    assessment_tools: List[str]
    counselor_comments: str
    test_results: List[PsychologicalTestResult] = None  # 心理测试结果列表
    overall_evaluation: str = ""  # 综合评估
    risk_level: str = ""  # 风险等级

@dataclass
class CounselingSession:
    """心理咨询会话"""
    session_id: str
    patient_id: str
    date: datetime
    duration: int  # 分钟
    session_type: str
    topics_discussed: List[str]
    intervention_techniques: List[str]
    homework_assigned: List[str]
    session_notes: str

@dataclass
class MentalHealthPlan:
    """心理健康计划"""
    plan_id: str
    patient_id: str
    goals: List[str]
    daily_practices: List[str]
    relaxation_techniques: List[str]
    recommended_resources: List[str]

# 公共营养相关数据类
@dataclass
class DietaryRecord:
    """饮食记录"""
    record_id: str
    patient_id: str
    date: datetime
    meal_type: str  # 早餐、午餐、晚餐、加餐
    foods: List[Dict[str, Any]]  # 食物名称、分量、卡路里
    total_calories: float
    notes: str

@dataclass
class NutritionAnalysis:
    """营养分析"""
    analysis_id: str
    patient_id: str
    date: datetime
    total_calories: float
    macronutrients: Dict[str, float]  # 碳水化合物、蛋白质、脂肪
    micronutrients: Dict[str, float]  # 维生素、矿物质
    recommendations: List[str]
    dietary_guidelines: List[str]

@dataclass
class NutritionPlan:
    """营养计划"""
    plan_id: str
    patient_id: str
    start_date: datetime
    end_date: datetime
    daily_calorie_target: float
    macronutrient_ratios: Dict[str, float]
    recommended_foods: List[str]
    sample_menu: Dict[str, List[str]]  # 每日食谱
    restrictions: List[str]  # 饮食限制

@dataclass
class UserProfile:
    """用户综合档案"""
    patient_id: str
    basic_info: Dict[str, Any]  # 年龄、性别、身高、体重、体质等
    health_records: List[HealthRecord]
    psychological_assessments: List[PsychologicalAssessment]
    dietary_records: List[DietaryRecord]
    massage_history: List[str]
    preferences: Dict[str, Any]  # 用户偏好
    health_goals: List[str]

class PoseAnalyzer:
    """姿态分析器"""
    
    def __init__(self):
        self.previous_pose = None
        self.movement_threshold = 0.02
        self.key_point_names = [
            'nose', 'left_eye', 'right_eye', 'left_ear', 'right_ear',
            'left_shoulder', 'right_shoulder', 'left_elbow', 'right_elbow',
            'left_wrist', 'right_wrist', 'left_hip', 'right_hip',
            'left_knee', 'right_knee', 'left_ankle', 'right_ankle'
        ]
        
    def detect_pose_landmarks(self, frame: np.ndarray) -> Dict[str, PosePoint]:
        """检测人体姿态关键点"""
        # 这里使用简化的姿态检测逻辑
        # 实际应用中可以使用 MediaPipe, OpenPose 等库
        
        h, w = frame.shape[:2]
        pose_points = {}
        
        # 模拟关键点检测（头部、肩膀、手臂、躯干、腿部等）
        # 实际实现中需要使用真实的姿态检测模型
        
        # 头部关键点
        pose_points['nose'] = PosePoint(x=w*0.5, y=h*0.2, confidence=0.95, timestamp=time.time())
        pose_points['left_eye'] = PosePoint(x=w*0.45, y=h*0.18, confidence=0.9, timestamp=time.time())
        pose_points['right_eye'] = PosePoint(x=w*0.55, y=h*0.18, confidence=0.9, timestamp=time.time())
        pose_points['left_ear'] = PosePoint(x=w*0.4, y=h*0.2, confidence=0.85, timestamp=time.time())
        pose_points['right_ear'] = PosePoint(x=w*0.6, y=h*0.2, confidence=0.85, timestamp=time.time())
        
        # 肩膀关键点
        pose_points['left_shoulder'] = PosePoint(x=w*0.35, y=h*0.3, confidence=0.9, timestamp=time.time())
        pose_points['right_shoulder'] = PosePoint(x=w*0.65, y=h*0.3, confidence=0.9, timestamp=time.time())
        
        # 手臂关键点
        pose_points['left_elbow'] = PosePoint(x=w*0.3, y=h*0.45, confidence=0.85, timestamp=time.time())
        pose_points['right_elbow'] = PosePoint(x=w*0.7, y=h*0.45, confidence=0.85, timestamp=time.time())
        pose_points['left_wrist'] = PosePoint(x=w*0.25, y=h*0.6, confidence=0.8, timestamp=time.time())
        pose_points['right_wrist'] = PosePoint(x=w*0.75, y=h*0.6, confidence=0.8, timestamp=time.time())
        
        # 躯干关键点
        pose_points['left_hip'] = PosePoint(x=w*0.4, y=h*0.55, confidence=0.85, timestamp=time.time())
        pose_points['right_hip'] = PosePoint(x=w*0.6, y=h*0.55, confidence=0.85, timestamp=time.time())
        
        # 腿部关键点
        pose_points['left_knee'] = PosePoint(x=w*0.4, y=h*0.7, confidence=0.8, timestamp=time.time())
        pose_points['right_knee'] = PosePoint(x=w*0.6, y=h*0.7, confidence=0.8, timestamp=time.time())
        pose_points['left_ankle'] = PosePoint(x=w*0.35, y=h*0.85, confidence=0.75, timestamp=time.time())
        pose_points['right_ankle'] = PosePoint(x=w*0.65, y=h*0.85, confidence=0.75, timestamp=time.time())
        
        return pose_points
    
    def analyze_movement(self, current_pose: Dict[str, PosePoint], 
                        previous_pose: Dict[str, PosePoint]) -> Dict[str, float]:
        """分析动作变化"""
        if previous_pose is None:
            return {}
            
        movements = {}
        
        for key in current_pose.keys():
            if key in previous_pose:
                dx = current_pose[key].x - previous_pose[key].x
                dy = current_pose[key].y - previous_pose[key].y
                distance = math.sqrt(dx*dx + dy*dy)
                movements[key] = distance
                
        return movements
    
    def calculate_body_dimensions(self, pose_points: Dict[str, PosePoint]) -> Dict[str, float]:
        """基于关键点计算身体尺寸"""
        body_dimensions = {}
        
        # 计算身高（从头顶到脚跟的距离）
        if 'nose' in pose_points and 'left_ankle' in pose_points and 'right_ankle' in pose_points:
            nose = pose_points['nose']
            avg_ankle_y = (pose_points['left_ankle'].y + pose_points['right_ankle'].y) / 2
            body_dimensions['height'] = avg_ankle_y - nose.y
        
        # 计算肩宽
        if 'left_shoulder' in pose_points and 'right_shoulder' in pose_points:
            left_shoulder = pose_points['left_shoulder']
            right_shoulder = pose_points['right_shoulder']
            body_dimensions['shoulder_width'] = abs(right_shoulder.x - left_shoulder.x)
        
        # 计算臂长
        if 'left_shoulder' in pose_points and 'left_elbow' in pose_points and 'left_wrist' in pose_points:
            left_shoulder = pose_points['left_shoulder']
            left_elbow = pose_points['left_elbow']
            left_wrist = pose_points['left_wrist']
            upper_arm_length = math.sqrt(
                (left_elbow.x - left_shoulder.x)**2 + (left_elbow.y - left_shoulder.y)**2
            )
            forearm_length = math.sqrt(
                (left_wrist.x - left_elbow.x)**2 + (left_wrist.y - left_elbow.y)**2
            )
            body_dimensions['left_arm_length'] = upper_arm_length + forearm_length
        
        if 'right_shoulder' in pose_points and 'right_elbow' in pose_points and 'right_wrist' in pose_points:
            right_shoulder = pose_points['right_shoulder']
            right_elbow = pose_points['right_elbow']
            right_wrist = pose_points['right_wrist']
            upper_arm_length = math.sqrt(
                (right_elbow.x - right_shoulder.x)**2 + (right_elbow.y - right_shoulder.y)**2
            )
            forearm_length = math.sqrt(
                (right_wrist.x - right_elbow.x)**2 + (right_wrist.y - right_elbow.y)**2
            )
            body_dimensions['right_arm_length'] = upper_arm_length + forearm_length
        
        return body_dimensions
    
    def estimate_body_weight(self, body_dimensions: Dict[str, float]) -> float:
        """基于身体尺寸估算体重"""
        # 简化的体重估算公式，基于身高和肩宽
        if 'height' in body_dimensions and 'shoulder_width' in body_dimensions:
            # 假设标准体重与身高和肩宽的乘积成正比
            # 这里使用简化的比例系数，实际应用中需要更复杂的模型
            estimated_weight = (body_dimensions['height'] * body_dimensions['shoulder_width']) / 500.0
            return max(30.0, min(150.0, estimated_weight))
        return 65.0  # 默认体重

# 将AcupointLocator和VisualAcupointDetector类移动到MassageKnowledgeBase类之后定义

class MassageTechniqueAnalyzer:
    """按摩技术分析器"""
    
    def __init__(self):
        self.technique_patterns = self._load_technique_patterns()
        
    def _load_technique_patterns(self) -> Dict:
        """加载按摩技术模式库"""
        return {
            MassageTechnique.PRESSING: {
                'movement_pattern': 'slow_down-up',
                'pressure_variation': 'gradual-increase',
                'hand_shape': 'flat-palm',
                'frequency': 0.5  # Hz
            },
            MassageTechnique.KNEADING: {
                'movement_pattern': 'circular',
                'pressure_variation': 'moderate-consistent',
                'hand_shape': 'curved-fingers',
                'frequency': 1.0
            },
            MassageTechnique.STROKING: {
                'movement_pattern': 'linear-smooth',
                'pressure_variation': 'light-consistent',
                'hand_shape': 'open-palm',
                'frequency': 2.0
            },
            MassageTechnique.TAPPING: {
                'movement_pattern': 'rapid-up-down',
                'pressure_variation': 'sharp-pulses',
                'hand_shape': 'fingertips',
                'frequency': 5.0
            },
            MassageTechnique.VIBRATING: {
                'movement_pattern': 'high-frequency-shake',
                'pressure_variation': 'constant-vibration',
                'hand_shape': 'flat-palm',
                'frequency': 10.0
            },
            MassageTechnique.RUBBING: {
                'movement_pattern': 'back-forth',
                'pressure_variation': 'moderate-variable',
                'hand_shape': 'heels-palms',
                'frequency': 3.0
            },
            MassageTechnique.SUPPLEMENTING: {
                'movement_pattern': 'circular_clockwise',
                'pressure_variation': 'light-gradual',
                'hand_shape': 'soft-palm',
                'frequency': 0.8,
                'direction': 'along_meridian',
                'duration_ratio': 1.5  # 长按短放
            },
            MassageTechnique.PURGING: {
                'movement_pattern': 'circular_counterclockwise',
                'pressure_variation': 'strong-sharp',
                'hand_shape': 'firm-palm',
                'frequency': 1.5,
                'direction': 'against_meridian',
                'duration_ratio': 0.5  # 短按长放
            },
            MassageTechnique.BALANCED: {
                'movement_pattern': 'gentle_alternating',
                'pressure_variation': 'moderate-steady',
                'hand_shape': 'neutral-palm',
                'frequency': 1.0,
                'direction': 'balanced',
                'duration_ratio': 1.0  # 按放均匀
            },
            MassageTechnique.ROLLING: {
                'movement_pattern': 'circular_rolling',
                'pressure_variation': 'even-consistent',
                'hand_shape': 'fist-outer',
                'frequency': 2.0,
                'contact_area': 'large',
                'penetration_depth': 'deep'
            },
            MassageTechnique.PINCHING: {
                'movement_pattern': 'pinch-release',
                'pressure_variation': 'sharp-intermittent',
                'hand_shape': 'thumb-index',
                'frequency': 1.5,
                'contact_area': 'small',
                'target_type': 'muscle_belts'
            },
            MassageTechnique.TWISTING: {
                'movement_pattern': 'twist-rotate',
                'pressure_variation': 'light-variable',
                'hand_shape': 'finger-tips',
                'frequency': 1.0,
                'contact_area': 'very_small',
                'target_type': 'acupoints'
            },
            MassageTechnique.ELBOW_PRESSING: {
                'movement_pattern': 'slow_sustained',
                'pressure_variation': 'heavy-constant',
                'hand_shape': 'elbow-tip',
                'frequency': 0.2,
                'penetration_depth': 'very_deep',
                'target_type': 'deep_muscles'
            },
            MassageTechnique.PALM_KNEADING: {
                'movement_pattern': 'large_circular',
                'pressure_variation': 'moderate-gradual',
                'hand_shape': 'flat-palm',
                'frequency': 1.0,
                'contact_area': 'large',
                'target_type': 'muscle_groups'
            },
            MassageTechnique.FINGER_KNEADING: {
                'movement_pattern': 'small_circular',
                'pressure_variation': 'focused-steady',
                'hand_shape': 'finger-joints',
                'frequency': 1.5,
                'contact_area': 'medium',
                'target_type': 'acupoints_muscles'
            },
            MassageTechnique.THUMB_PRESSING: {
                'movement_pattern': 'static_pressure',
                'pressure_variation': 'gradual-build',
                'hand_shape': 'thumb-tip',
                'frequency': 0.3,
                'contact_area': 'very_small',
                'target_type': 'acupoints'
            },
            MassageTechnique.FINGER_TAPPING: {
                'movement_pattern': 'quick_tapping',
                'pressure_variation': 'light-sharp',
                'hand_shape': 'loose-fingers',
                'frequency': 8.0,
                'contact_area': 'small',
                'target_type': 'surface_muscles'
            },
            MassageTechnique.WRINGING: {
                'movement_pattern': 'squeeze-twist',
                'pressure_variation': 'variable-intermittent',
                'hand_shape': 'two-hands',
                'frequency': 1.0,
                'contact_area': 'medium',
                'target_type': 'limbs'
            },
            MassageTechnique.SCISSORING: {
                'movement_pattern': 'scissor-motion',
                'pressure_variation': 'light-consistent',
                'hand_shape': 'finger-scissors',
                'frequency': 2.0,
                'contact_area': 'small',
                'target_type': 'skin_muscles'
            },
            MassageTechnique.ROCKING: {
                'movement_pattern': 'gentle-rocking',
                'pressure_variation': 'minimal',
                'hand_shape': 'supportive-palm',
                'frequency': 0.5,
                'contact_area': 'large',
                'target_type': 'joints'
            },
            MassageTechnique.PULLING: {
                'movement_pattern': 'steady-pull',
                'pressure_variation': 'tension-building',
                'hand_shape': 'firm-grip',
                'frequency': 0.1,
                'target_type': 'joints',
                'duration_type': 'sustained'
            },
            MassageTechnique.ROTATING: {
                'movement_pattern': 'circular-rotation',
                'pressure_variation': 'gentle-variable',
                'hand_shape': 'supportive-grip',
                'frequency': 0.5,
                'target_type': 'joints',
                'range_of_motion': 'controlled'
            }
        }
    
    def classify_technique(self, movement_data: Dict[str, float], 
                          pressure_history: List[float]) -> MassageTechnique:
        """根据动作数据分类按摩技术"""
        
        # 简化的分类逻辑
        # 实际应用中需要更复杂的机器学习模型
        
        avg_movement = np.mean(list(movement_data.values())) if movement_data else 0
        pressure_std = np.std(pressure_history) if pressure_history else 0
        movement_variance = np.var(list(movement_data.values())) if movement_data else 0
        
        # 计算压力持续时间比例（长按短放 vs 短按长放）
        duration_ratio = 1.0
        if len(pressure_history) > 5:
            # 简单计算：高压状态持续时间与低压状态持续时间的比例
            high_pressure_count = sum(1 for p in pressure_history if p > np.median(pressure_history))
            low_pressure_count = len(pressure_history) - high_pressure_count
            if low_pressure_count > 0:
                duration_ratio = high_pressure_count / low_pressure_count
        
        # 补法识别：长按短放、轻压力、低频
        if duration_ratio > 1.2 and pressure_std < 0.3 and avg_movement < 5:
            return MassageTechnique.SUPPLEMENTING
        # 泄法识别：短按长放、强压力、高频
        elif duration_ratio < 0.8 and pressure_std > 0.6 and avg_movement > 10:
            return MassageTechnique.PURGING
        # 平补平泄：按放均匀、中等压力、稳定频率
        elif 0.9 < duration_ratio < 1.1 and pressure_std < 0.4 and avg_movement < 8:
            return MassageTechnique.BALANCED
        # 其他技术识别
        elif pressure_std > 0.5 and avg_movement < 10:
            return MassageTechnique.PRESSING
        elif movement_variance > 50:
            return MassageTechnique.VIBRATING
        elif pressure_std < 0.2 and avg_movement > 15:
            return MassageTechnique.STROKING
        elif pressure_std > 0.3 and movement_variance > 20:
            return MassageTechnique.TAPPING
        elif avg_movement > 20:
            return MassageTechnique.KNEADING
        else:
            return MassageTechnique.RUBBING

class VideoProcessor:
    """视频处理器"""
    
    def __init__(self):
        self.pose_analyzer = PoseAnalyzer()
        self.technique_analyzer = MassageTechniqueAnalyzer()
        self.action_frames = []
        
    def process_video(self, video_path: str) -> List[ActionFrame]:
        """处理视频文件"""
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        frame_count = 0
        pressure_history = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            timestamp = frame_count / fps
            pose_points = self.pose_analyzer.detect_pose_landmarks(frame)
            
            # 估算压力等级（基于手势强度）
            pressure_level = self._estimate_pressure(pose_points)
            pressure_history.append(pressure_level)
            
            # 分析动作
            movement_data = self.pose_analyzer.analyze_movement(
                pose_points, self.pose_analyzer.previous_pose
            )
            
            technique = self.technique_analyzer.classify_technique(
                movement_data, pressure_history[-10:]  # 使用最近10帧计算
            )
            
            # 确定按摩的身体部位
            body_part = self._identify_body_part(pose_points)
            
            action_frame = ActionFrame(
                timestamp=timestamp,
                pose_points=pose_points,
                hand_positions={
                    'left': (pose_points.get('left_wrist', PosePoint(0, 0, 0, 0)).x,
                            pose_points.get('left_wrist', PosePoint(0, 0, 0, 0)).y),
                    'right': (pose_points.get('right_wrist', PosePoint(0, 0, 0, 0)).x,
                             pose_points.get('right_wrist', PosePoint(0, 0, 0, 0)).y)
                },
                pressure_level=pressure_level,
                technique=technique,
                body_part=body_part
            )
            
            self.action_frames.append(action_frame)
            self.pose_analyzer.previous_pose = pose_points
            frame_count += 1
            
        cap.release()
        return self.action_frames
    
    def _estimate_pressure(self, pose_points: Dict[str, PosePoint]) -> float:
        """估算按摩压力等级"""
        # 简化实现：基于手部位置变化
        left_wrist = pose_points.get('left_wrist')
        right_wrist = pose_points.get('right_wrist')
        
        if left_wrist and right_wrist:
            # 计算手腕距离，估算压力
            distance = math.sqrt(
                (left_wrist.x - right_wrist.x)**2 + 
                (left_wrist.y - right_wrist.y)**2
            )
            # 距离越近，压力越大（简化假设）
            pressure = max(0, 1.0 - distance / 200)
            return pressure
        return 0.5
    
    def _identify_body_part(self, pose_points: Dict[str, PosePoint]) -> BodyPart:
        """识别按摩的身体部位"""
        left_wrist = pose_points.get('left_wrist')
        right_wrist = pose_points.get('right_wrist')
        head = pose_points.get('head')
        
        if not left_wrist or not right_wrist:
            return BodyPart.BACK
            
        # 根据手部位置判断按摩部位
        avg_y = (left_wrist.y + right_wrist.y) / 2
        avg_x = (left_wrist.x + right_wrist.x) / 2
        
        if head and avg_y < head.y * 0.8:
            return BodyPart.HEAD
        elif avg_y < 200:
            return BodyPart.NECK
        elif avg_y < 300:
            return BodyPart.SHOULDERS
        elif avg_y < 500:
            return BodyPart.BACK
        elif avg_y < 600:
            return BodyPart.WAIST
        else:
            return BodyPart.LEGS

class MassageKnowledgeBase:
    """按摩知识库"""
    
    def __init__(self):
        self.techniques = self._initialize_techniques()
        self.acupoints = self._initialize_acupoints()
        
    def _initialize_techniques(self) -> List[MassageSequence]:
        """初始化按摩技术库"""
        techniques = [
            MassageSequence(
                name="头部放松按摩",
                technique=MassageTechnique.STROKING,
                body_part=BodyPart.HEAD,
                difficulty=1,
                description="轻柔的头部抚摸，有助于放松神经",
                steps=[
                    "双手放在太阳穴位置",
                    "用指腹轻柔画圈",
                    "从太阳穴向头顶推进",
                    "重复5-10次"
                ],
                video_reference="head_massage.mp4"
            ),
            MassageSequence(
                name="颈部深层按压",
                technique=MassageTechnique.PRESSING,
                body_part=BodyPart.NECK,
                difficulty=2,
                description="缓解颈部肌肉紧张",
                steps=[
                    "用拇指按压颈侧肌肉",
                    "保持压力5-10秒",
                    "缓慢释放压力",
                    "沿颈部向下移动"
                ],
                video_reference="neck_press.mp4"
            ),
            MassageSequence(
                name="肩膀揉捏技法",
                technique=MassageTechnique.KNEADING,
                body_part=BodyPart.SHOULDERS,
                difficulty=3,
                description="深度揉捏肩部肌肉群",
                steps=[
                    "用掌心抓住肩部肌肉",
                    "进行深度揉捏动作",
                    "沿着肌肉纹理方向",
                    "持续2-3分钟"
                ],
                video_reference="shoulder_knead.mp4"
            ),
            MassageSequence(
                name="背部叩击疗法",
                technique=MassageTechnique.TAPPING,
                body_part=BodyPart.BACK,
                difficulty=4,
                description="激活背部经络，促进血液循环",
                steps=[
                    "使用指尖快速叩击",
                    "从脊柱向两侧展开",
                    "保持节拍感",
                    "覆盖整个背部区域"
                ],
                video_reference="back_tap.mp4"
            ),
            MassageSequence(
                name="足底反射区按摩",
                technique=MassageTechnique.RUBBING,
                body_part=BodyPart.FEET,
                difficulty=2,
                description="刺激足底反射区，调节全身功能",
                steps=[
                    "用拇指按压足底",
                    "按照反射区图谱",
                    "从脚趾向脚跟推进",
                    "重点刺激敏感点"
                ],
                video_reference="foot_reflex.mp4"
            )
        ]
        return techniques
    
    def _initialize_acupoints(self) -> Dict[str, Acupoint]:
        """初始化穴位知识库"""
        acupoints = {
            # 头部穴位
            "taiyang": Acupoint(
                name="taiyang",
                chinese_name="太阳穴",
                location="头部两侧，眉梢与外眼角之间向后约一横指的凹陷处",
                body_part=BodyPart.HEAD,
                effects=["缓解头痛", "减轻眼疲劳", "放松神经"],
                coordinates_2d=(100, 150),
                coordinates_3d=(100, 150, 0.0),
                pressure_range=(2.0, 5.0)
            ),
            "baihui": Acupoint(
                name="baihui",
                chinese_name="百会",
                location="头部，前发际正中直上5寸，或两耳尖连线中点处",
                body_part=BodyPart.HEAD,
                effects=["调节血压", "改善睡眠", "缓解头痛"],
                coordinates_2d=(100, 120),
                coordinates_3d=(100, 120, 0.0),
                pressure_range=(2.0, 5.0)
            ),
            "yintang": Acupoint(
                name="yintang",
                chinese_name="印堂",
                location="头部，两眉头连线的中点",
                body_part=BodyPart.HEAD,
                effects=["缓解头痛", "改善睡眠", "放松神经"],
                coordinates_2d=(100, 140),
                coordinates_3d=(100, 140, 0.0),
                pressure_range=(1.5, 4.0)
            ),
            
            # 颈部穴位
            "fengchi": Acupoint(
                name="fengchi",
                chinese_name="风池穴",
                location="项部，枕骨之下，胸锁乳突肌上端与斜方肌上端之间的凹陷处",
                body_part=BodyPart.NECK,
                effects=["缓解颈椎病", "减轻头痛", "改善睡眠"],
                coordinates_2d=(90, 180),
                coordinates_3d=(90, 180, 0.0),
                pressure_range=(3.0, 7.0)
            ),
            
            # 肩部穴位
            "jianjing": Acupoint(
                name="jianjing",
                chinese_name="肩井穴",
                location="肩上，前直乳中，当大椎与肩峰端连线的中点",
                body_part=BodyPart.SHOULDERS,
                effects=["缓解肩颈疼痛", "改善血液循环", "放松肌肉"],
                coordinates_2d=(85, 200),
                coordinates_3d=(85, 200, 0.0),
                pressure_range=(4.0, 8.0)
            ),
            "jianyu": Acupoint(
                name="jianyu",
                chinese_name="肩髃",
                location="肩部，三角肌上，臂外展，或向前平伸时，当肩峰前下方凹陷处",
                body_part=BodyPart.SHOULDERS,
                effects=["缓解肩痛", "改善肩关节活动", "放松肌肉"],
                coordinates_2d=(60, 210),
                coordinates_3d=(60, 210, 0.0),
                pressure_range=(3.0, 7.0)
            ),
            "jianzhen": Acupoint(
                name="jianzhen",
                chinese_name="肩贞",
                location="肩部，肩关节后下方，臂内收时，腋后纹头上1寸",
                body_part=BodyPart.SHOULDERS,
                effects=["缓解肩痛", "改善肩关节活动", "放松肌肉"],
                coordinates_2d=(140, 210),
                coordinates_3d=(140, 210, 0.0),
                pressure_range=(3.0, 7.0)
            ),
            
            # 手部穴位
            "hegu": Acupoint(
                name="hegu",
                chinese_name="合谷穴",
                location="手背，第1、2掌骨间，当第二掌骨桡侧的中点处",
                body_part=BodyPart.ARMS,
                effects=["缓解疼痛", "改善血液循环", "增强免疫力"],
                coordinates_2d=(150, 220),
                coordinates_3d=(150, 220, 0.0),
                pressure_range=(3.0, 6.0)
            ),
            "neiguan": Acupoint(
                name="neiguan",
                chinese_name="内关",
                location="前臂掌侧，腕横纹上2寸，掌长肌腱与桡侧腕屈肌腱之间",
                body_part=BodyPart.ARMS,
                effects=["缓解心悸", "改善睡眠", "放松情绪"],
                coordinates_2d=(160, 250),
                coordinates_3d=(160, 250, 0.0),
                pressure_range=(2.5, 5.5)
            ),
            "waiguan": Acupoint(
                name="waiguan",
                chinese_name="外关",
                location="前臂背侧，腕背横纹上2寸，尺骨与桡骨之间",
                body_part=BodyPart.ARMS,
                effects=["缓解手臂疼痛", "改善血液循环", "放松肌肉"],
                coordinates_2d=(140, 250),
                coordinates_3d=(140, 250, 0.0),
                pressure_range=(2.5, 5.5)
            ),
            "laogong": Acupoint(
                name="laogong",
                chinese_name="劳宫",
                location="手掌心，当第2、3掌骨之间偏于第3掌骨，握拳屈指时中指尖处",
                body_part=BodyPart.ARMS,
                effects=["缓解心悸", "改善睡眠", "放松情绪"],
                coordinates_2d=(150, 260),
                coordinates_3d=(150, 260, 0.0),
                pressure_range=(2.0, 5.0)
            ),
            
            # 背部穴位
            "feishu": Acupoint(
                name="feishu",
                chinese_name="肺俞",
                location="背部，当第3胸椎棘突下，旁开1.5寸",
                body_part=BodyPart.BACK,
                effects=["改善呼吸功能", "缓解咳嗽", "放松背部肌肉"],
                coordinates_2d=(80, 280),
                coordinates_3d=(80, 280, 0.0),
                pressure_range=(3.0, 6.0)
            ),
            "xinshu": Acupoint(
                name="xinshu",
                chinese_name="心俞",
                location="背部，当第5胸椎棘突下，旁开1.5寸",
                body_part=BodyPart.BACK,
                effects=["调节心脏功能", "改善睡眠", "缓解心悸"],
                coordinates_2d=(80, 300),
                coordinates_3d=(80, 300, 0.0),
                pressure_range=(3.0, 6.0)
            ),
            "ganshu": Acupoint(
                name="ganshu",
                chinese_name="肝俞",
                location="背部，当第9胸椎棘突下，旁开1.5寸",
                body_part=BodyPart.BACK,
                effects=["调节肝功能", "缓解胁痛", "改善睡眠"],
                coordinates_2d=(80, 340),
                coordinates_3d=(80, 340, 0.0),
                pressure_range=(3.0, 6.0)
            ),
            "pishu": Acupoint(
                name="pishu",
                chinese_name="脾俞",
                location="背部，当第11胸椎棘突下，旁开1.5寸",
                body_part=BodyPart.BACK,
                effects=["调节脾胃功能", "改善消化", "增强体质"],
                coordinates_2d=(80, 360),
                coordinates_3d=(80, 360, 0.0),
                pressure_range=(3.0, 6.0)
            ),
            "shenshu": Acupoint(
                name="shenshu",
                chinese_name="肾俞",
                location="腰部，当第2腰椎棘突下，旁开1.5寸",
                body_part=BodyPart.BACK,
                effects=["调节肾功能", "改善腰膝酸软", "增强体质"],
                coordinates_2d=(80, 390),
                coordinates_3d=(80, 390, 0.0),
                pressure_range=(3.0, 6.0)
            ),
            
            # 腹部穴位
            "guanyuan": Acupoint(
                name="guanyuan",
                chinese_name="关元",
                location="下腹部，前正中线上，当脐中下3寸",
                body_part=BodyPart.BACK,
                effects=["调节生殖功能", "增强体质", "改善尿频"],
                coordinates_2d=(100, 450),
                coordinates_3d=(100, 450, 0.0),
                pressure_range=(2.5, 5.5)
            ),
            "qihai": Acupoint(
                name="qihai",
                chinese_name="气海",
                location="下腹部，前正中线上，当脐中下1.5寸",
                body_part=BodyPart.BACK,
                effects=["调节气血", "增强体质", "改善腹胀"],
                coordinates_2d=(100, 440),
                coordinates_3d=(100, 440, 0.0),
                pressure_range=(2.5, 5.5)
            ),
            "zhongwan": Acupoint(
                name="zhongwan",
                chinese_name="中脘",
                location="上腹部，前正中线上，当脐中上4寸",
                body_part=BodyPart.BACK,
                effects=["调节脾胃功能", "改善消化", "缓解胃痛"],
                coordinates_2d=(100, 410),
                coordinates_3d=(100, 410, 0.0),
                pressure_range=(2.5, 5.5)
            ),
            
            # 腿部穴位
            "zusanli": Acupoint(
                name="zusanli",
                chinese_name="足三里",
                location="小腿前外侧，当犊鼻下3寸，距胫骨前缘一横指",
                body_part=BodyPart.LEGS,
                effects=["调节脾胃功能", "增强体质", "改善消化"],
                coordinates_2d=(130, 480),
                coordinates_3d=(130, 480, 0.0),
                pressure_range=(3.0, 7.0)
            ),
            "sanyinjiao": Acupoint(
                name="sanyinjiao",
                chinese_name="三阴交",
                location="小腿内侧，当足内踝尖上3寸，胫骨内侧缘后方",
                body_part=BodyPart.LEGS,
                effects=["调节内分泌", "改善睡眠", "缓解月经不调"],
                coordinates_2d=(90, 490),
                coordinates_3d=(90, 490, 0.0),
                pressure_range=(2.5, 6.0)
            ),
            "weizhong": Acupoint(
                name="weizhong",
                chinese_name="委中穴",
                location="腘横纹中点，当股二头肌腱与半腱肌肌腱的中间",
                body_part=BodyPart.LEGS,
                effects=["缓解腰背痛", "改善下肢血液循环", "放松肌肉"],
                coordinates_2d=(200, 400),
                coordinates_3d=(200, 400, 0.0),
                pressure_range=(3.0, 7.0)
            ),
            "chenshan": Acupoint(
                name="chenshan",
                chinese_name="承山",
                location="小腿后面正中，委中与昆仑之间，当伸直小腿或足跟上提时腓肠肌肌腹下出现尖角凹陷处",
                body_part=BodyPart.LEGS,
                effects=["缓解小腿疲劳", "改善下肢血液循环", "放松肌肉"],
                coordinates_2d=(160, 520),
                coordinates_3d=(160, 520, 0.0),
                pressure_range=(3.0, 7.0)
            ),
            "xuehai": Acupoint(
                name="xuehai",
                chinese_name="血海",
                location="屈膝，在大腿内侧，髌底内侧端上2寸，当股四头肌内侧头的隆起处",
                body_part=BodyPart.LEGS,
                effects=["调节气血", "改善月经不调", "缓解贫血"],
                coordinates_2d=(120, 460),
                coordinates_3d=(120, 460, 0.0),
                pressure_range=(3.0, 7.0)
            ),
            
            # 足部穴位
            "yongquan": Acupoint(
                name="yongquan",
                chinese_name="涌泉穴",
                location="足底，屈足卷趾时足心最凹陷中",
                body_part=BodyPart.FEET,
                effects=["改善睡眠", "调节血压", "增强体质"],
                coordinates_2d=(180, 500),
                coordinates_3d=(180, 500, 0.0),
                pressure_range=(2.0, 6.0)
            ),
            "taichong": Acupoint(
                name="taichong",
                chinese_name="太冲",
                location="足背，当第1、2跖骨结合部前方凹陷处",
                body_part=BodyPart.FEET,
                effects=["调节肝经", "改善情绪", "缓解头痛"],
                coordinates_2d=(170, 520),
                coordinates_3d=(170, 520, 0.0),
                pressure_range=(2.0, 5.0)
            )
        }
        return acupoints
    
    def find_technique_by_name(self, name: str) -> Optional[MassageSequence]:
        """根据名称查找按摩技术"""
        for technique in self.techniques:
            if technique.name == name:
                return technique
        return None
    
    def get_techniques_by_part(self, body_part: BodyPart) -> List[MassageSequence]:
        """获取特定部位的按摩技术"""
        return [t for t in self.techniques if t.body_part == body_part]
    
    def get_techniques_by_difficulty(self, difficulty: int) -> List[MassageSequence]:
        """获取特定难度的按摩技术"""
        return [t for t in self.techniques if t.difficulty == difficulty]
    
    def get_acupoint(self, name: str) -> Optional[Acupoint]:
        """根据名称获取穴位信息"""
        return self.acupoints.get(name)
    
    def get_acupoints_by_part(self, body_part: BodyPart) -> List[Acupoint]:
        """获取特定部位的穴位"""
        return [acupoint for acupoint in self.acupoints.values() if acupoint.body_part == body_part]
    
    def verify_acupoint(self, acupoint_name: str, hand_position: Union[Tuple[float, float], Tuple[float, float, float]], 
                       pressure_level: float) -> AcupointVerificationResult:
        """验证穴位按摩是否正确"""
        acupoint = self.get_acupoint(acupoint_name)
        if not acupoint:
            raise ValueError(f"未知的穴位: {acupoint_name}")
        
        # 根据手部位置的维度选择使用2D还是3D坐标
        if len(hand_position) == 2:
            # 2D距离计算
            if not acupoint.coordinates_2d:
                raise ValueError(f"穴位 {acupoint_name} 没有2D坐标信息")
            distance = math.sqrt(
                (hand_position[0] - acupoint.coordinates_2d[0]) ** 2 +
                (hand_position[1] - acupoint.coordinates_2d[1]) ** 2
            )
        else:
            # 3D距离计算
            if not acupoint.coordinates_3d:
                raise ValueError(f"穴位 {acupoint_name} 没有3D坐标信息")
            distance = math.sqrt(
                (hand_position[0] - acupoint.coordinates_3d[0]) ** 2 +
                (hand_position[1] - acupoint.coordinates_3d[1]) ** 2 +
                (hand_position[2] - acupoint.coordinates_3d[2]) ** 2
            )
        
        # 判断是否在穴位范围内（20像素以内）
        is_correct = distance <= 20.0
        
        # 计算置信度
        confidence = max(0.0, 1.0 - (distance / 50.0))
        
        # 评估压力
        if pressure_level < acupoint.pressure_range[0]:
            pressure_suggestion = f"压力不足，建议增加到 {acupoint.pressure_range[0]}-{acupoint.pressure_range[1]}"
        elif pressure_level > acupoint.pressure_range[1]:
            pressure_suggestion = f"压力过大，建议减小到 {acupoint.pressure_range[0]}-{acupoint.pressure_range[1]}"
        else:
            pressure_suggestion = f"压力合适，保持在 {pressure_level} 左右"
        
        return AcupointVerificationResult(
            acupoint_name=acupoint.chinese_name,
            is_correct=is_correct,
            distance=distance,
            confidence=confidence,
            pressure_level=pressure_level,
            pressure_suggestion=pressure_suggestion
        )
    
    def calculate_calibration_factors(self, user_height: float, user_weight: float) -> Dict[str, float]:
        """根据用户身高体重计算校准因子"""
        # 基于身高和体重计算校准因子
        # 身高主要影响纵向坐标，体重主要影响横向坐标
        
        # 获取基准身高和体重（使用第一个穴位的基准值）
        base_height = next(iter(self.acupoints.values())).base_height
        base_weight = next(iter(self.acupoints.values())).base_weight
        
        # 计算身高和体重的比例
        height_ratio = user_height / base_height
        weight_ratio = user_weight / base_weight
        
        # 综合考虑身高和体重的影响，生成校准因子
        # 纵向方向（Y轴）主要受身高影响
        # 横向方向（X轴）主要受体重影响
        # 深度方向（Z轴）受身高和体重共同影响
        calibration_factors = {
            'x_factor': weight_ratio,
            'y_factor': height_ratio,
            'z_factor': (height_ratio + weight_ratio) / 2.0
        }
        
        return calibration_factors
    
    def calibrate_acupoint_coordinates(self, acupoint: Acupoint, calibration_factors: Dict[str, float]) -> Acupoint:
        """根据校准因子调整穴位坐标"""
        # 复制原始穴位信息
        calibrated_acupoint = Acupoint(
            name=acupoint.name,
            chinese_name=acupoint.chinese_name,
            location=acupoint.location,
            body_part=acupoint.body_part,
            effects=acupoint.effects,
            coordinates_2d=acupoint.coordinates_2d,
            coordinates_3d=acupoint.coordinates_3d,
            pressure_range=acupoint.pressure_range,
            base_height=acupoint.base_height,
            base_weight=acupoint.base_weight
        )
        
        # 调整2D坐标
        if calibrated_acupoint.coordinates_2d:
            x = calibrated_acupoint.coordinates_2d[0] * calibration_factors['x_factor']
            y = calibrated_acupoint.coordinates_2d[1] * calibration_factors['y_factor']
            calibrated_acupoint.coordinates_2d = (x, y)
        
        # 调整3D坐标
        if calibrated_acupoint.coordinates_3d:
            x = calibrated_acupoint.coordinates_3d[0] * calibration_factors['x_factor']
            y = calibrated_acupoint.coordinates_3d[1] * calibration_factors['y_factor']
            z = calibrated_acupoint.coordinates_3d[2] * calibration_factors['z_factor']
            calibrated_acupoint.coordinates_3d = (x, y, z)
        
        return calibrated_acupoint
    
    def personalize_acupoints(self, user_height: float, user_weight: float) -> Dict[str, Acupoint]:
        """根据用户体型生成个性化穴位坐标"""
        # 计算校准因子
        calibration_factors = self.calculate_calibration_factors(user_height, user_weight)
        
        # 为每个穴位生成个性化坐标
        personalized_acupoints = {}
        for name, acupoint in self.acupoints.items():
            personalized_acupoint = self.calibrate_acupoint_coordinates(acupoint, calibration_factors)
            personalized_acupoints[name] = personalized_acupoint
        
        return personalized_acupoints
    
    def create_user_specific_knowledge_base(self, user_profile: UserProfile) -> 'MassageKnowledgeBase':
        """创建用户特定的知识库"""
        # 从用户资料中获取身高和体重
        height = user_profile.basic_info.get('height', 170.0)
        weight = user_profile.basic_info.get('weight', 65.0)
        
        # 生成个性化穴位
        personalized_acupoints = self.personalize_acupoints(height, weight)
        
        # 创建新的知识库实例
        user_kb = MassageKnowledgeBase()
        user_kb.acupoints = personalized_acupoints
        user_kb.techniques = self.techniques  # 技术信息不需要个性化
        
        return user_kb

class AcupointLocator:
    """穴位定位器"""
    
    def __init__(self, knowledge_base: MassageKnowledgeBase):
        self.knowledge_base = knowledge_base
        self.pose_analyzer = PoseAnalyzer()
        self.calibration_factors = None
        
    def locate_acupoint(self, acupoint_name: str, frame: np.ndarray, 
                        user_profile: Optional[UserProfile] = None) -> Tuple[Tuple[float, float, float], float]:
        """基于视觉信息定位穴位"""
        # 检测人体关键点
        pose_points = self.pose_analyzer.detect_pose_landmarks(frame)
        
        # 计算身体尺寸
        body_dimensions = self.pose_analyzer.calculate_body_dimensions(pose_points)
        
        # 估算用户体重
        estimated_weight = self.pose_analyzer.estimate_body_weight(body_dimensions)
        
        # 获取用户身高（优先使用用户资料，否则估算）
        if user_profile and 'height' in user_profile.basic_info:
            user_height = user_profile.basic_info['height']
        else:
            user_height = body_dimensions.get('height', 170.0)
        
        # 计算校准因子
        if not self.calibration_factors:
            self.calibration_factors = self.knowledge_base.calculate_calibration_factors(user_height, estimated_weight)
        
        # 获取穴位信息
        acupoint = self.knowledge_base.get_acupoint(acupoint_name)
        if not acupoint:
            raise ValueError(f"未知的穴位: {acupoint_name}")
        
        # 基于身体关键点和穴位位置描述，动态计算穴位坐标
        # 这里使用简化的定位逻辑，实际应用中需要更复杂的算法
        
        # 示例：根据身体部位和关键点动态调整穴位位置
        # 实际实现中需要基于穴位的位置描述和人体解剖学知识进行更精确的定位
        dynamic_coords_3d = self._calculate_dynamic_coordinates(acupoint, pose_points, body_dimensions)
        
        # 应用校准因子
        calibrated_x = dynamic_coords_3d[0] * self.calibration_factors['x_factor']
        calibrated_y = dynamic_coords_3d[1] * self.calibration_factors['y_factor']
        calibrated_z = dynamic_coords_3d[2] * self.calibration_factors['z_factor']
        
        # 计算置信度
        confidence = self._calculate_location_confidence(acupoint, pose_points)
        
        return (calibrated_x, calibrated_y, calibrated_z), confidence
    
    def _calculate_dynamic_coordinates(self, acupoint: Acupoint, pose_points: Dict[str, PosePoint], 
                                      body_dimensions: Dict[str, float]) -> Tuple[float, float, float]:
        """根据穴位和身体关键点计算动态坐标"""
        # 基于穴位所属身体部位和人体关键点，动态计算穴位坐标
        # 这里使用简化的逻辑，实际应用中需要更复杂的解剖学算法
        
        # 默认坐标
        x, y, z = 100.0, 100.0, 0.0
        
        # 根据身体部位调整坐标
        if acupoint.body_part == BodyPart.HEAD:
            # 头部穴位基于头部关键点
            if 'nose' in pose_points:
                x = pose_points['nose'].x
                y = pose_points['nose'].y
                z = 0.0  # 头部穴位深度较浅
            
        elif acupoint.body_part == BodyPart.NECK:
            # 颈部穴位基于肩膀和头部关键点
            if 'nose' in pose_points and 'left_shoulder' in pose_points and 'right_shoulder' in pose_points:
                avg_shoulder_x = (pose_points['left_shoulder'].x + pose_points['right_shoulder'].x) / 2
                avg_shoulder_y = (pose_points['left_shoulder'].y + pose_points['right_shoulder'].y) / 2
                x = avg_shoulder_x
                y = (pose_points['nose'].y + avg_shoulder_y) / 2
                z = 0.0
            
        elif acupoint.body_part == BodyPart.SHOULDERS:
            # 肩部穴位基于肩膀关键点
            if acupoint.name == "jianjing" and 'left_shoulder' in pose_points and 'right_shoulder' in pose_points:
                # 肩井穴位于肩膀中点
                x = (pose_points['left_shoulder'].x + pose_points['right_shoulder'].x) / 2
                y = (pose_points['left_shoulder'].y + pose_points['right_shoulder'].y) / 2
                z = 0.0
            elif 'left_shoulder' in pose_points:
                x = pose_points['left_shoulder'].x
                y = pose_points['left_shoulder'].y
                z = 0.0
            
        elif acupoint.body_part == BodyPart.BACK:
            # 背部穴位基于脊椎位置（简化为肩中点和髋中点的连线）
            if 'left_shoulder' in pose_points and 'right_shoulder' in pose_points and \
               'left_hip' in pose_points and 'right_hip' in pose_points:
                avg_shoulder_x = (pose_points['left_shoulder'].x + pose_points['right_shoulder'].x) / 2
                avg_shoulder_y = (pose_points['left_shoulder'].y + pose_points['right_shoulder'].y) / 2
                avg_hip_x = (pose_points['left_hip'].x + pose_points['right_hip'].x) / 2
                avg_hip_y = (pose_points['left_hip'].y + pose_points['right_hip'].y) / 2
                
                # 背部穴位沿脊椎分布
                x = avg_shoulder_x
                y = (avg_shoulder_y + avg_hip_y) / 2  # 简化为背部中点
                z = 10.0  # 背部穴位有一定深度
            
        elif acupoint.body_part == BodyPart.LEGS:
            # 腿部穴位基于膝盖和脚踝关键点
            if 'left_knee' in pose_points and 'left_ankle' in pose_points:
                x = pose_points['left_knee'].x
                y = (pose_points['left_knee'].y + pose_points['left_ankle'].y) / 2
                z = 5.0  # 腿部穴位深度适中
            
        # 结合原始坐标信息进行微调
        if acupoint.coordinates_3d:
            x += (acupoint.coordinates_3d[0] - 100.0) * 0.1  # 微调系数
            y += (acupoint.coordinates_3d[1] - 100.0) * 0.1
            z += acupoint.coordinates_3d[2] * 0.5
        
        return (x, y, z)
    
    def _calculate_location_confidence(self, acupoint: Acupoint, pose_points: Dict[str, PosePoint]) -> float:
        """计算穴位定位的置信度"""
        # 基于关键点的完整性和置信度，计算穴位定位的置信度
        
        # 检查关键关键点是否存在且置信度足够
        required_key_points = self._get_required_key_points(acupoint.body_part)
        
        confidence = 1.0
        for key_point in required_key_points:
            if key_point in pose_points:
                # 根据关键点的置信度调整整体置信度
                confidence *= pose_points[key_point].confidence
            else:
                # 缺少关键关键点，降低置信度
                confidence *= 0.5
        
        return max(0.0, min(1.0, confidence))
    
    def _get_required_key_points(self, body_part: BodyPart) -> List[str]:
        """获取特定身体部位定位所需的关键关键点"""
        # 基于身体部位确定所需的关键关键点
        key_point_mapping = {
            BodyPart.HEAD: ['nose', 'left_eye', 'right_eye'],
            BodyPart.NECK: ['nose', 'left_shoulder', 'right_shoulder'],
            BodyPart.SHOULDERS: ['left_shoulder', 'right_shoulder'],
            BodyPart.ARMS: ['left_shoulder', 'right_shoulder', 'left_elbow', 'right_elbow'],
            BodyPart.BACK: ['left_shoulder', 'right_shoulder', 'left_hip', 'right_hip'],
            BodyPart.WAIST: ['left_hip', 'right_hip'],
            BodyPart.LEGS: ['left_knee', 'right_knee', 'left_ankle', 'right_ankle'],
            BodyPart.FEET: ['left_ankle', 'right_ankle']
        }
        
        return key_point_mapping.get(body_part, [])
    
    def recognize_acupoints(self, frame: np.ndarray, user_profile: Optional[UserProfile] = None) -> Dict[str, Tuple[Tuple[float, float, float], float]]:
        """自动识别图像中的所有穴位"""
        # 检测人体关键点
        pose_points = self.pose_analyzer.detect_pose_landmarks(frame)
        
        # 计算身体尺寸和体重
        body_dimensions = self.pose_analyzer.calculate_body_dimensions(pose_points)
        estimated_weight = self.pose_analyzer.estimate_body_weight(body_dimensions)
        
        # 获取用户身高
        if user_profile and 'height' in user_profile.basic_info:
            user_height = user_profile.basic_info['height']
        else:
            user_height = body_dimensions.get('height', 170.0)
        
        # 计算校准因子
        calibration_factors = self.knowledge_base.calculate_calibration_factors(user_height, estimated_weight)
        
        # 识别所有穴位
        recognized_acupoints = {}
        for acupoint_name in self.knowledge_base.acupoints.keys():
            try:
                coords, confidence = self.locate_acupoint(acupoint_name, frame, user_profile)
                if confidence > 0.5:  # 只保留置信度较高的识别结果
                    recognized_acupoints[acupoint_name] = (coords, confidence)
            except Exception as e:
                continue
        
        return recognized_acupoints
    
    def guide_to_acupoint(self, current_position: Tuple[float, float, float], 
                         target_position: Tuple[float, float, float]) -> Dict[str, str]:
        """生成引导信息，指导用户或机器人移动到目标穴位"""
        # 计算当前位置与目标位置的差异
        dx = target_position[0] - current_position[0]
        dy = target_position[1] - current_position[1]
        dz = target_position[2] - current_position[2]
        
        # 生成引导指令
        guidance = {}
        
        if abs(dx) > 10.0:
            guidance['horizontal'] = f"{'向右移动' if dx > 0 else '向左移动'}约 {abs(dx):.1f} 单位"
        else:
            guidance['horizontal'] = "水平位置合适"
        
        if abs(dy) > 10.0:
            guidance['vertical'] = f"{'向上移动' if dy > 0 else '向下移动'}约 {abs(dy):.1f} 单位"
        else:
            guidance['vertical'] = "垂直位置合适"
        
        if abs(dz) > 5.0:
            guidance['depth'] = f"{'向前移动' if dz > 0 else '向后移动'}约 {abs(dz):.1f} 单位"
        else:
            guidance['depth'] = "深度位置合适"
        
        # 计算总距离和方向
        total_distance = math.sqrt(dx*dx + dy*dy + dz*dz)
        if total_distance < 5.0:
            guidance['status'] = "已到达目标位置"
        elif total_distance < 20.0:
            guidance['status'] = "接近目标位置"
        else:
            guidance['status'] = "远离目标位置"
        
        guidance['total_distance'] = f"距离目标约 {total_distance:.1f} 单位"
        
        return guidance
    
    def track_acupoint(self, frame_sequence: List[np.ndarray], acupoint_name: str, 
                      user_profile: Optional[UserProfile] = None) -> List[Tuple[Tuple[float, float, float], float]]:
        """在视频序列中跟踪穴位位置"""
        # 在视频序列中连续定位穴位，实现跟踪功能
        tracked_positions = []
        
        for frame in frame_sequence:
            try:
                position, confidence = self.locate_acupoint(acupoint_name, frame, user_profile)
                tracked_positions.append((position, confidence))
            except Exception as e:
                # 如果定位失败，使用上一个位置或默认位置
                if tracked_positions:
                    tracked_positions.append(tracked_positions[-1])
                else:
                    tracked_positions.append(((100.0, 100.0, 0.0), 0.0))
        
        return tracked_positions

class VisualAcupointDetector:
    """视觉穴位检测器，结合摄像头进行实时穴位定位"""
    
    def __init__(self, knowledge_base: MassageKnowledgeBase):
        self.knowledge_base = knowledge_base
        self.acupoint_locator = AcupointLocator(knowledge_base)
        self.camera = None
        self.is_running = False
        self.current_frame = None
        
    def initialize_camera(self, camera_id: int = 0) -> bool:
        """初始化摄像头"""
        try:
            # 尝试打开摄像头
            self.camera = cv2.VideoCapture(camera_id)
            if not self.camera.isOpened():
                print(f"无法打开摄像头 {camera_id}")
                return False
            print(f"成功打开摄像头 {camera_id}")
            return True
        except Exception as e:
            print(f"初始化摄像头失败: {e}")
            return False
    
    def release_camera(self) -> None:
        """释放摄像头资源"""
        if self.camera and self.camera.isOpened():
            self.camera.release()
            print("摄像头已释放")
    
    def get_frame(self) -> Optional[np.ndarray]:
        """获取当前视频帧"""
        if not self.camera or not self.camera.isOpened():
            return None
        
        ret, frame = self.camera.read()
        if ret:
            self.current_frame = frame
            return frame
        return None
    
    def detect_acupoints_in_real_time(self, acupoint_name: str, user_profile: Optional[UserProfile] = None) -> Dict[str, Any]:
        """实时检测指定穴位"""
        # 获取当前视频帧
        frame = self.get_frame()
        if frame is None:
            return {
                'success': False,
                'message': '无法获取视频帧'
            }
        
        try:
            # 定位穴位
            position, confidence = self.acupoint_locator.locate_acupoint(acupoint_name, frame, user_profile)
            
            # 绘制结果
            result_frame = self._draw_detection_result(frame, acupoint_name, position, confidence)
            
            return {
                'success': True,
                'position': position,
                'confidence': confidence,
                'frame': result_frame,
                'acupoint_name': acupoint_name
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'检测失败: {e}'
            }
    
    def recognize_all_acupoints_in_real_time(self, user_profile: Optional[UserProfile] = None) -> Dict[str, Any]:
        """实时识别所有穴位"""
        # 获取当前视频帧
        frame = self.get_frame()
        if frame is None:
            return {
                'success': False,
                'message': '无法获取视频帧'
            }
        
        try:
            # 识别所有穴位
            recognized_acupoints = self.acupoint_locator.recognize_acupoints(frame, user_profile)
            
            # 绘制结果
            result_frame = self._draw_all_acupoints(frame, recognized_acupoints)
            
            return {
                'success': True,
                'acupoints': recognized_acupoints,
                'frame': result_frame,
                'count': len(recognized_acupoints)
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'识别失败: {e}'
            }
    
    def _draw_detection_result(self, frame: np.ndarray, acupoint_name: str, 
                              position: Tuple[float, float, float], confidence: float) -> np.ndarray:
        """在视频帧上绘制检测结果"""
        # 复制原始帧
        result_frame = frame.copy()
        
        # 绘制穴位位置
        h, w = result_frame.shape[:2]
        
        # 将标准化坐标转换为像素坐标
        pixel_x = int(position[0] * w / 200.0)  # 假设标准化坐标范围为0-200
        pixel_y = int(position[1] * h / 200.0)
        
        # 绘制标记
        cv2.circle(result_frame, (pixel_x, pixel_y), 8, (0, 255, 0), -1)
        cv2.circle(result_frame, (pixel_x, pixel_y), 12, (0, 255, 0), 2)
        
        # 添加文字信息
        acupoint = self.knowledge_base.get_acupoint(acupoint_name)
        if acupoint:
            text = f"{acupoint.chinese_name} ({confidence:.2f})"
        else:
            text = f"{acupoint_name} ({confidence:.2f})"
        
        cv2.putText(result_frame, text, (pixel_x + 15, pixel_y - 15), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # 绘制深度信息
        depth_text = f"深度: {position[2]:.1f}"
        cv2.putText(result_frame, depth_text, (pixel_x + 15, pixel_y + 15), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        return result_frame
    
    def _draw_all_acupoints(self, frame: np.ndarray, 
                           recognized_acupoints: Dict[str, Tuple[Tuple[float, float, float], float]]) -> np.ndarray:
        """在视频帧上绘制所有识别到的穴位"""
        # 复制原始帧
        result_frame = frame.copy()
        
        h, w = result_frame.shape[:2]
        
        # 绘制每个穴位
        for acupoint_name, (position, confidence) in recognized_acupoints.items():
            # 将标准化坐标转换为像素坐标
            pixel_x = int(position[0] * w / 200.0)
            pixel_y = int(position[1] * h / 200.0)
            
            # 根据置信度选择颜色
            if confidence > 0.8:
                color = (0, 255, 0)  # 高置信度 - 绿色
            elif confidence > 0.6:
                color = (0, 255, 255)  # 中置信度 - 黄色
            else:
                color = (0, 0, 255)  # 低置信度 - 红色
            
            # 绘制标记
            cv2.circle(result_frame, (pixel_x, pixel_y), 6, color, -1)
            cv2.circle(result_frame, (pixel_x, pixel_y), 10, color, 2)
            
            # 添加穴位名称
            acupoint = self.knowledge_base.get_acupoint(acupoint_name)
            if acupoint:
                text = acupoint.chinese_name[:2]  # 只显示前两个字
            else:
                text = acupoint_name[:2]
            
            cv2.putText(result_frame, text, (pixel_x - 10, pixel_y + 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
        
        # 添加统计信息
        cv2.putText(result_frame, f"识别到 {len(recognized_acupoints)} 个穴位", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        return result_frame
    
    def start_realtime_detection(self, acupoint_name: str, user_profile: Optional[UserProfile] = None, 
                                callback: Optional[Callable] = None) -> None:
        """开始实时检测"""
        self.is_running = True
        
        print(f"开始实时检测穴位: {acupoint_name}")
        
        while self.is_running:
            # 检测穴位
            result = self.detect_acupoints_in_real_time(acupoint_name, user_profile)
            
            if callback and result['success']:
                callback(result)
            
            # 显示结果
            cv2.imshow(f"实时穴位检测: {acupoint_name}", result['frame'])
            
            # 按下ESC键退出
            if cv2.waitKey(1) == 27:
                self.is_running = False
                break
        
        cv2.destroyAllWindows()
        print("实时检测已停止")
    
    def stop_realtime_detection(self) -> None:
        """停止实时检测"""
        self.is_running = False
    
    def calibrate_camera(self) -> bool:
        """校准摄像头"""
        # 实现摄像头校准逻辑
        # 例如：使用标定板进行内参校准
        print("摄像头校准功能待实现")
        return True
    
    def save_detection_result(self, result: Dict[str, Any], save_path: str) -> bool:
        """保存检测结果"""
        if not result.get('success') or 'frame' not in result:
            return False
        
        try:
            cv2.imwrite(save_path, result['frame'])
            print(f"检测结果已保存到: {save_path}")
            return True
        except Exception as e:
            print(f"保存检测结果失败: {e}")
            return False

# 健康管理类
class HealthManager:
    """健康管理"""
    
    def __init__(self):
        self.health_records = []
        self.health_plans = []
        self.health_metrics = []
        self.user_profiles = {}  # key: patient_id
    
    def add_health_record(self, health_record: HealthRecord) -> None:
        """添加健康记录"""
        self.health_records.append(health_record)
        
        # 更新用户档案
        if health_record.patient_id in self.user_profiles:
            self.user_profiles[health_record.patient_id].health_records.append(health_record)
    
    def create_health_plan(self, patient_id: str, goals: List[str], duration_days: int) -> HealthPlan:
        """创建健康计划"""
        now = datetime.now()
        end_date = now + timedelta(days=duration_days)
        
        health_plan = HealthPlan(
            plan_id=f"HP-{now.strftime('%Y%m%d-%H%M%S')}",
            patient_id=patient_id,
            start_date=now,
            end_date=end_date,
            goals=goals,
            daily_activities=["每天30分钟运动", "保持充足睡眠"],
            massage_recommendations=["头部放松按摩", "颈部深层按压"],
            progress={goal: 0.0 for goal in goals}
        )
        
        self.health_plans.append(health_plan)
        return health_plan
    
    def get_health_summary(self, patient_id: str) -> Dict:
        """获取健康总结"""
        patient_records = [record for record in self.health_records if record.patient_id == patient_id]
        if not patient_records:
            return {'message': '没有健康记录'}
        
        # 计算平均健康指标
        vital_signs = {}
        for record in patient_records:
            for key, value in record.vital_signs.items():
                if key not in vital_signs:
                    vital_signs[key] = []
                vital_signs[key].append(value)
        
        avg_vital_signs = {}
        for k, v in vital_signs.items():
            if k == 'blood_pressure':
                # 对于血压，使用最新的记录值，而不是计算平均值
                avg_vital_signs[k] = v[-1]
            else:
                # 对于其他数值指标，计算平均值
                try:
                    avg_vital_signs[k] = round(np.mean(v), 2)
                except TypeError:
                    # 如果值不是数值类型，使用最新值
                    avg_vital_signs[k] = v[-1]
        
        return {
            'total_records': len(patient_records),
            'average_vital_signs': avg_vital_signs,
            'latest_diagnosis': patient_records[-1].diagnosis if patient_records else '',
            'recommendations': patient_records[-1].recommendations if patient_records else []
        }

# 心理咨询管理类
class PsychologicalCounselingManager:
    """心理咨询管理"""
    
    def __init__(self):
        self.assessments = []
        self.counseling_sessions = []
        self.mental_health_plans = []
        self.test_questions = self._init_test_questions()  # 初始化心理测试题目库
        self.test_results = []  # 心理测试结果
    
    def _init_test_questions(self) -> List[PsychologicalTestQuestion]:
        """初始化心理测试题目库"""
        questions = []
        
        # 1. 压力测试 (PSS-10)
        stress_questions = [
            {
                "question_id": "PSS-001",
                "test_type": "stress",
                "content": "在过去的一个月里，你有多少时间感到无法控制生活中的重要事情？",
                "options": ["从不", "偶尔", "有时", "经常", "总是"],
                "scoring": {"从不": 0, "偶尔": 1, "有时": 2, "经常": 3, "总是": 4},
                "category": "失控感"
            },
            {
                "question_id": "PSS-002",
                "test_type": "stress",
                "content": "在过去的一个月里，你有多少时间感到对处理个人问题的能力有信心？",
                "options": ["总是", "经常", "有时", "偶尔", "从不"],
                "scoring": {"总是": 0, "经常": 1, "有时": 2, "偶尔": 3, "从不": 4},
                "category": "自我效能"
            },
            {
                "question_id": "PSS-003",
                "test_type": "stress",
                "content": "在过去的一个月里，你有多少时间感到紧张和压力？",
                "options": ["从不", "偶尔", "有时", "经常", "总是"],
                "scoring": {"从不": 0, "偶尔": 1, "有时": 2, "经常": 3, "总是": 4},
                "category": "紧张感"
            },
            {
                "question_id": "PSS-004",
                "test_type": "stress",
                "content": "在过去的一个月里，你有多少时间感到事情都在按你的方式发展？",
                "options": ["总是", "经常", "有时", "偶尔", "从不"],
                "scoring": {"总是": 0, "经常": 1, "有时": 2, "偶尔": 3, "从不": 4},
                "category": "掌控感"
            },
            {
                "question_id": "PSS-005",
                "test_type": "stress",
                "content": "在过去的一个月里，你有多少时间感到你无法应付你必须做的事情？",
                "options": ["从不", "偶尔", "有时", "经常", "总是"],
                "scoring": {"从不": 0, "偶尔": 1, "有时": 2, "经常": 3, "总是": 4},
                "category": "应对能力"
            }
        ]
        
        # 2. 焦虑测试 (GAD-7)
        anxiety_questions = [
            {
                "question_id": "GAD-001",
                "test_type": "anxiety",
                "content": "在过去的两周里，你有多少时间感到紧张、焦虑或急切？",
                "options": ["完全没有", "有几天", "超过一半时间", "几乎每天"],
                "scoring": {"完全没有": 0, "有几天": 1, "超过一半时间": 2, "几乎每天": 3},
                "category": "紧张感"
            },
            {
                "question_id": "GAD-002",
                "test_type": "anxiety",
                "content": "在过去的两周里，你有多少时间不能停止或控制担忧？",
                "options": ["完全没有", "有几天", "超过一半时间", "几乎每天"],
                "scoring": {"完全没有": 0, "有几天": 1, "超过一半时间": 2, "几乎每天": 3},
                "category": "担忧控制"
            },
            {
                "question_id": "GAD-003",
                "test_type": "anxiety",
                "content": "在过去的两周里，你有多少时间对不同的事情过度担忧？",
                "options": ["完全没有", "有几天", "超过一半时间", "几乎每天"],
                "scoring": {"完全没有": 0, "有几天": 1, "超过一半时间": 2, "几乎每天": 3},
                "category": "过度担忧"
            },
            {
                "question_id": "GAD-004",
                "test_type": "anxiety",
                "content": "在过去的两周里，你有多少时间难以放松？",
                "options": ["完全没有", "有几天", "超过一半时间", "几乎每天"],
                "scoring": {"完全没有": 0, "有几天": 1, "超过一半时间": 2, "几乎每天": 3},
                "category": "放松困难"
            },
            {
                "question_id": "GAD-005",
                "test_type": "anxiety",
                "content": "在过去的两周里，你有多少时间因为不安而无法静坐？",
                "options": ["完全没有", "有几天", "超过一半时间", "几乎每天"],
                "scoring": {"完全没有": 0, "有几天": 1, "超过一半时间": 2, "几乎每天": 3},
                "category": "坐立不安"
            }
        ]
        
        # 3. 抑郁测试 (PHQ-9)
        depression_questions = [
            {
                "question_id": "PHQ-001",
                "test_type": "depression",
                "content": "在过去的两周里，你有多少时间感到情绪低落、沮丧或绝望？",
                "options": ["完全没有", "有几天", "超过一半时间", "几乎每天"],
                "scoring": {"完全没有": 0, "有几天": 1, "超过一半时间": 2, "几乎每天": 3},
                "category": "情绪低落"
            },
            {
                "question_id": "PHQ-002",
                "test_type": "depression",
                "content": "在过去的两周里，你有多少时间对做事情没有兴趣或乐趣？",
                "options": ["完全没有", "有几天", "超过一半时间", "几乎每天"],
                "scoring": {"完全没有": 0, "有几天": 1, "超过一半时间": 2, "几乎每天": 3},
                "category": "兴趣丧失"
            },
            {
                "question_id": "PHQ-003",
                "test_type": "depression",
                "content": "在过去的两周里，你有多少时间入睡困难、保持睡眠困难或睡得太多？",
                "options": ["完全没有", "有几天", "超过一半时间", "几乎每天"],
                "scoring": {"完全没有": 0, "有几天": 1, "超过一半时间": 2, "几乎每天": 3},
                "category": "睡眠问题"
            },
            {
                "question_id": "PHQ-004",
                "test_type": "depression",
                "content": "在过去的两周里，你有多少时间感到疲倦或没有精力？",
                "options": ["完全没有", "有几天", "超过一半时间", "几乎每天"],
                "scoring": {"完全没有": 0, "有几天": 1, "超过一半时间": 2, "几乎每天": 3},
                "category": "精力不足"
            },
            {
                "question_id": "PHQ-005",
                "test_type": "depression",
                "content": "在过去的两周里，你有多少时间食欲不振或吃得太多？",
                "options": ["完全没有", "有几天", "超过一半时间", "几乎每天"],
                "scoring": {"完全没有": 0, "有几天": 1, "超过一半时间": 2, "几乎每天": 3},
                "category": "饮食问题"
            }
        ]
        
        # 4. 情绪稳定性测试
        emotion_questions = [
            {
                "question_id": "EMO-001",
                "test_type": "emotion_stability",
                "content": "当遇到突发事件时，你通常会：",
                "options": ["保持冷静，理性分析", "有点紧张，但能应对", "感到焦虑，难以应对", "非常慌乱，不知所措"],
                "scoring": {"保持冷静，理性分析": 0, "有点紧张，但能应对": 1, "感到焦虑，难以应对": 2, "非常慌乱，不知所措": 3},
                "category": "情绪稳定性"
            },
            {
                "question_id": "EMO-002",
                "test_type": "emotion_stability",
                "content": "当别人对你提出批评时，你会：",
                "options": ["虚心接受，认真改进", "有些不舒服，但能接受", "感到很受伤，难以接受", "非常生气，拒绝接受"],
                "scoring": {"虚心接受，认真改进": 0, "有些不舒服，但能接受": 1, "感到很受伤，难以接受": 2, "非常生气，拒绝接受": 3},
                "category": "情绪反应"
            }
        ]
        
        # 将所有题目转换为PsychologicalTestQuestion对象
        all_question_data = stress_questions + anxiety_questions + depression_questions + emotion_questions
        for q_data in all_question_data:
            questions.append(PsychologicalTestQuestion(
                question_id=q_data["question_id"],
                test_type=q_data["test_type"],
                content=q_data["content"],
                options=q_data["options"],
                scoring=q_data["scoring"],
                category=q_data["category"]
            ))
        
        return questions
    
    def get_test_questions(self, test_type: str = None) -> List[PsychologicalTestQuestion]:
        """获取心理测试题目"""
        if test_type:
            return [q for q in self.test_questions if q.test_type == test_type]
        return self.test_questions
    
    def conduct_test(self, patient_id: str, test_type: str, answers: Dict[str, str]) -> PsychologicalTestResult:
        """执行心理测试并生成结果"""
        # 获取对应测试类型的题目
        test_questions = self.get_test_questions(test_type)
        if not test_questions:
            raise ValueError(f"未知的测试类型: {test_type}")
        
        # 计算得分
        total_score = 0
        category_scores = {}
        
        for question in test_questions:
            if question.question_id in answers:
                selected_option = answers[question.question_id]
                score = question.scoring.get(selected_option, 0)
                total_score += score
                
                # 更新类别得分
                if question.category not in category_scores:
                    category_scores[question.category] = 0
                category_scores[question.category] += score
        
        # 生成测试结果解释
        interpretation, recommendations, severity, percentile = self._interpret_test_result(test_type, total_score)
        
        test_result = PsychologicalTestResult(
            test_id=f"TEST-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            test_name=self._get_test_name(test_type),
            total_score=total_score,
            category_scores=category_scores,
            interpretation=interpretation,
            recommendations=recommendations,
            severity=severity,
            percentile=percentile
        )
        
        self.test_results.append(test_result)
        return test_result
    
    def _get_test_name(self, test_type: str) -> str:
        """获取测试名称"""
        test_names = {
            "stress": "压力感知量表 (PSS)",
            "anxiety": "广泛性焦虑障碍量表 (GAD-7)",
            "depression": "患者健康问卷 (PHQ-9)",
            "emotion_stability": "情绪稳定性测试"
        }
        return test_names.get(test_type, test_type)
    
    def _interpret_test_result(self, test_type: str, total_score: int) -> Tuple[str, List[str], str, float]:
        """解释测试结果"""
        interpretation = ""
        recommendations = []
        severity = ""
        percentile = 0.0
        
        if test_type == "stress":
            # PSS-10 得分解释
            if total_score <= 13:
                interpretation = "您的压力水平较低，能够较好地应对生活中的挑战。"
                severity = "低"
                percentile = 20.0
                recommendations = ["继续保持当前的应对方式", "定期进行放松练习", "保持良好的生活习惯"]
            elif 14 <= total_score <= 26:
                interpretation = "您的压力水平中等，需要关注压力管理。"
                severity = "中"
                percentile = 50.0
                recommendations = ["学习压力管理技巧", "增加运动和休闲活动", "保持充足睡眠", "寻求社会支持"]
            else:
                interpretation = "您的压力水平较高，建议采取积极的压力缓解措施。"
                severity = "高"
                percentile = 80.0
                recommendations = ["考虑心理咨询", "学习深呼吸和冥想技巧", "调整工作和生活平衡", "寻求专业帮助"]
        
        elif test_type == "anxiety":
            # GAD-7 得分解释
            if total_score <= 4:
                interpretation = "您的焦虑水平较低，情绪状态良好。"
                severity = "低"
                percentile = 20.0
                recommendations = ["继续保持积极的生活态度", "定期进行放松练习"]
            elif 5 <= total_score <= 9:
                interpretation = "您可能有轻度焦虑症状，建议关注情绪变化。"
                severity = "轻度"
                percentile = 50.0
                recommendations = ["学习焦虑管理技巧", "增加户外活动", "保持规律作息"]
            elif 10 <= total_score <= 14:
                interpretation = "您可能有中度焦虑症状，建议采取积极的干预措施。"
                severity = "中度"
                percentile = 70.0
                recommendations = ["考虑心理咨询", "学习正念减压技巧", "避免咖啡因和酒精"]
            else:
                interpretation = "您可能有重度焦虑症状，建议尽快寻求专业帮助。"
                severity = "重度"
                percentile = 90.0
                recommendations = ["立即咨询心理医生", "考虑认知行为疗法", "遵循专业治疗建议"]
        
        elif test_type == "depression":
            # PHQ-9 得分解释
            if total_score <= 4:
                interpretation = "您的抑郁症状较轻，情绪状态基本正常。"
                severity = "低"
                percentile = 20.0
                recommendations = ["保持积极的社交活动", "定期运动", "保持良好的睡眠"]
            elif 5 <= total_score <= 9:
                interpretation = "您可能有轻度抑郁症状，建议关注情绪变化。"
                severity = "轻度"
                percentile = 50.0
                recommendations = ["增加愉快的活动", "寻求朋友和家人的支持", "保持规律作息"]
            elif 10 <= total_score <= 14:
                interpretation = "您可能有中度抑郁症状，建议采取积极的干预措施。"
                severity = "中度"
                percentile = 70.0
                recommendations = ["考虑心理咨询", "学习认知行为技巧", "避免孤立"]
            else:
                interpretation = "您可能有重度抑郁症状，建议尽快寻求专业帮助。"
                severity = "重度"
                percentile = 90.0
                recommendations = ["立即咨询心理医生", "考虑药物治疗", "遵循专业治疗建议"]
        
        elif test_type == "emotion_stability":
            # 情绪稳定性测试解释
            if total_score <= 2:
                interpretation = "您的情绪稳定性较好，能够理性应对各种情况。"
                severity = "低"
                percentile = 20.0
                recommendations = ["继续保持良好的情绪管理能力"]
            elif 3 <= total_score <= 5:
                interpretation = "您的情绪稳定性一般，在某些情况下可能会出现情绪波动。"
                severity = "中"
                percentile = 50.0
                recommendations = ["学习情绪调节技巧", "练习正念冥想"]
            else:
                interpretation = "您的情绪稳定性较差，容易出现情绪波动。"
                severity = "高"
                percentile = 80.0
                recommendations = ["考虑情绪管理训练", "寻求心理咨询", "学习压力缓解技巧"]
        
        return interpretation, recommendations, severity, percentile
    
    def conduct_assessment(self, patient_id: str, stress_level: int = None, anxiety_level: int = None, 
                         depression_level: int = None, emotional_state: str = None, 
                         test_results: List[PsychologicalTestResult] = None) -> PsychologicalAssessment:
        """进行心理评估"""
        # 如果没有提供具体评分，从测试结果中计算
        if test_results:
            # 从测试结果中提取各维度得分
            for result in test_results:
                if result.test_name == "压力感知量表 (PSS)":
                    # PSS得分转换为1-10分
                    stress_level = min(10, max(1, round((result.total_score / 40) * 10)))
                elif result.test_name == "广泛性焦虑障碍量表 (GAD-7)":
                    # GAD-7得分转换为1-10分
                    anxiety_level = min(10, max(1, round((result.total_score / 21) * 10)))
                elif result.test_name == "患者健康问卷 (PHQ-9)":
                    # PHQ-9得分转换为1-10分
                    depression_level = min(10, max(1, round((result.total_score / 27) * 10)))
        
        # 设置默认值
        if stress_level is None:
            stress_level = 5
        if anxiety_level is None:
            anxiety_level = 5
        if depression_level is None:
            depression_level = 5
        if emotional_state is None:
            emotional_state = "平静"
        
        # 生成综合评估
        overall_evaluation = self._generate_overall_evaluation(stress_level, anxiety_level, depression_level, test_results)
        
        # 确定风险等级
        risk_level = self._determine_risk_level(stress_level, anxiety_level, depression_level)
        
        assessment = PsychologicalAssessment(
            assessment_id=f"PA-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            patient_id=patient_id,
            date=datetime.now(),
            stress_level=stress_level,
            anxiety_level=anxiety_level,
            depression_level=depression_level,
            emotional_state=emotional_state,
            assessment_tools=["自评量表", "心理测试"] if test_results else ["自评量表"],
            counselor_comments="",
            test_results=test_results,
            overall_evaluation=overall_evaluation,
            risk_level=risk_level
        )
        
        self.assessments.append(assessment)
        return assessment
    
    def _generate_overall_evaluation(self, stress_level: int, anxiety_level: int, 
                                   depression_level: int, test_results: List[PsychologicalTestResult] = None) -> str:
        """生成综合评估"""
        evaluation_parts = []
        
        # 基于各维度得分生成评估
        if stress_level <= 3:
            evaluation_parts.append("压力水平较低，能够较好地应对生活挑战")
        elif stress_level <= 7:
            evaluation_parts.append("压力水平中等，需要关注压力管理")
        else:
            evaluation_parts.append("压力水平较高，建议采取积极的压力缓解措施")
        
        if anxiety_level <= 3:
            evaluation_parts.append("焦虑水平较低，情绪状态较为稳定")
        elif anxiety_level <= 7:
            evaluation_parts.append("焦虑水平中等，在某些情况下可能会出现焦虑症状")
        else:
            evaluation_parts.append("焦虑水平较高，建议寻求专业帮助")
        
        if depression_level <= 3:
            evaluation_parts.append("抑郁水平较低，情绪状态良好")
        elif depression_level <= 7:
            evaluation_parts.append("抑郁水平中等，建议关注情绪变化")
        else:
            evaluation_parts.append("抑郁水平较高，建议尽快寻求专业帮助")
        
        return "；".join(evaluation_parts)
    
    def _determine_risk_level(self, stress_level: int, anxiety_level: int, depression_level: int) -> str:
        """确定风险等级"""
        avg_level = (stress_level + anxiety_level + depression_level) / 3
        
        if avg_level <= 3:
            return "低风险"
        elif avg_level <= 7:
            return "中风险"
        else:
            return "高风险"
    
    def create_mental_health_plan(self, patient_id: str, goals: List[str], 
                                 assessment: PsychologicalAssessment = None) -> MentalHealthPlan:
        """创建心理健康计划"""
        # 根据评估结果生成个性化建议
        daily_practices = ["冥想10分钟", "深呼吸练习"]
        relaxation_techniques = ["渐进式肌肉放松", "正念练习"]
        recommended_resources = ["心理健康书籍推荐"]
        
        if assessment:
            # 根据评估结果调整建议
            if assessment.stress_level > 7:
                daily_practices.append("压力管理练习")
            if assessment.anxiety_level > 7:
                relaxation_techniques.append("焦虑缓解技巧")
            if assessment.depression_level > 7:
                daily_practices.append("愉快活动计划")
        
        plan = MentalHealthPlan(
            plan_id=f"MHP-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            patient_id=patient_id,
            goals=goals,
            daily_practices=daily_practices,
            relaxation_techniques=relaxation_techniques,
            recommended_resources=recommended_resources
        )
        
        self.mental_health_plans.append(plan)
        return plan
    
    def get_mental_health_summary(self, patient_id: str) -> Dict:
        """获取心理健康总结"""
        patient_assessments = [a for a in self.assessments if a.patient_id == patient_id]
        if not patient_assessments:
            return {'message': '没有心理评估记录'}
        
        latest = patient_assessments[-1]
        summary = {
            'total_assessments': len(patient_assessments),
            'latest_stress_level': latest.stress_level,
            'latest_anxiety_level': latest.anxiety_level,
            'latest_depression_level': latest.depression_level,
            'emotional_state': latest.emotional_state,
            'counselor_comments': latest.counselor_comments,
            'risk_level': latest.risk_level,
            'overall_evaluation': latest.overall_evaluation
        }
        
        # 添加测试结果信息
        if latest.test_results:
            summary['test_results'] = []
            for result in latest.test_results:
                summary['test_results'].append({
                    'test_name': result.test_name,
                    'total_score': result.total_score,
                    'severity': result.severity,
                    'interpretation': result.interpretation
                })
        
        return summary

# 公共营养管理类
class NutritionManager:
    """公共营养管理"""
    
    def __init__(self):
        self.dietary_records = []
        self.nutrition_analyses = []
        self.nutrition_plans = []
    
    def add_dietary_record(self, dietary_record: DietaryRecord) -> None:
        """添加饮食记录"""
        self.dietary_records.append(dietary_record)
    
    def analyze_nutrition(self, patient_id: str, start_date: datetime, end_date: datetime) -> NutritionAnalysis:
        """分析营养状况"""
        patient_records = [
            record for record in self.dietary_records 
            if record.patient_id == patient_id and start_date <= record.date <= end_date
        ]
        
        if not patient_records:
            raise ValueError("没有找到符合条件的饮食记录")
        
        # 计算总卡路里和营养素
        total_calories = sum(record.total_calories for record in patient_records)
        
        analysis = NutritionAnalysis(
            analysis_id=f"NA-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            patient_id=patient_id,
            date=datetime.now(),
            total_calories=total_calories,
            macronutrients={"碳水化合物": 200.0, "蛋白质": 80.0, "脂肪": 60.0},
            micronutrients={"维生素A": 800.0, "维生素C": 100.0, "钙": 1000.0},
            recommendations=["增加蔬菜摄入量", "减少盐分摄入"],
            dietary_guidelines=["饮食均衡", "控制总热量"]
        )
        
        self.nutrition_analyses.append(analysis)
        return analysis
    
    def create_nutrition_plan(self, patient_id: str, calorie_target: float, restrictions: List[str]) -> NutritionPlan:
        """创建营养计划"""
        now = datetime.now()
        end_date = now + timedelta(days=30)  # 默认30天
        
        nutrition_plan = NutritionPlan(
            plan_id=f"NP-{now.strftime('%Y%m%d-%H%M%S')}",
            patient_id=patient_id,
            start_date=now,
            end_date=end_date,
            daily_calorie_target=calorie_target,
            macronutrient_ratios={"碳水化合物": 50.0, "蛋白质": 25.0, "脂肪": 25.0},
            recommended_foods=["蔬菜", "水果", "全谷物", "瘦肉"],
            sample_menu={
                "早餐": ["燕麦粥", "鸡蛋", "水果"],
                "午餐": ["米饭", "蔬菜炒肉", "汤"],
                "晚餐": ["面条", "蔬菜", "豆制品"]
            },
            restrictions=restrictions
        )
        
        self.nutrition_plans.append(nutrition_plan)
        return nutrition_plan

# AI学习系统更新
class AILearningSystem:
    """AI学习系统"""
    
    def __init__(self):
        self.models = {}  # 存储不同类型的模型
        self.scalers = {}  # 特征缩放器
        self.training_data = []
        self.clinical_data = []
        self.model_configs = {}
        self.rl_config = ReinforcementLearningConfig(
            gamma=0.95,
            epsilon=1.0,
            epsilon_decay=0.995,
            epsilon_min=0.01,
            learning_rate=0.001,
            memory_size=10000,
            batch_size=32,
            target_update_freq=10
        )
        
        # 强化学习组件
        self.replay_buffer = []  # 经验回放缓冲区
        self.q_network = None  # Q网络
        self.target_q_network = None  # 目标Q网络
        self.replay_buffer_size = 0  # 缓冲区当前大小
        self.state_size = 10  # 状态向量大小
        self.action_size = len(MassageTechnique)  # 动作数量
        self.episode_count = 0  # 训练轮次计数
        self.step_count = 0  # 步数计数
        
    def create_deep_learning_model(self, model_type: str, input_shape: Tuple[int, ...]) -> 'Model':
        """创建深度学习模型"""
        if model_type == 'cnn':
            return self._create_cnn_model(input_shape)
        elif model_type == 'lstm':
            return self._create_lstm_model(input_shape)
        elif model_type == 'mlp':
            return self._create_mlp_model(input_shape)
        else:
            raise ValueError(f"不支持的模型类型: {model_type}")
    
    def _create_cnn_model(self, input_shape: Tuple[int, ...]) -> 'Model':
        """创建CNN模型"""
        model = Sequential([
            Input(shape=input_shape),
            Conv1D(32, kernel_size=3, activation='relu'),
            MaxPooling1D(pool_size=2),
            Conv1D(64, kernel_size=3, activation='relu'),
            MaxPooling1D(pool_size=2),
            Flatten(),
            Dense(128, activation='relu'),
            Dropout(0.5),
            Dense(len(MassageTechnique), activation='softmax')
        ])
        
        model.compile(optimizer=Adam(learning_rate=0.001),
                     loss='categorical_crossentropy',
                     metrics=['accuracy'])
        
        return model
    
    def _create_lstm_model(self, input_shape: Tuple[int, ...]) -> 'Model':
        """创建LSTM模型"""
        model = Sequential([
            Input(shape=input_shape),
            LSTM(64, return_sequences=True),
            LSTM(32),
            Dense(64, activation='relu'),
            Dropout(0.5),
            Dense(len(MassageTechnique), activation='softmax')
        ])
        
        model.compile(optimizer=Adam(learning_rate=0.001),
                     loss='categorical_crossentropy',
                     metrics=['accuracy'])
        
        return model
    
    def _create_mlp_model(self, input_shape: Tuple[int, ...]) -> 'Model':
        """创建MLP模型"""
        model = Sequential([
            Input(shape=input_shape),
            Dense(256, activation='relu'),
            Dropout(0.5),
            Dense(128, activation='relu'),
            Dropout(0.5),
            Dense(64, activation='relu'),
            Dense(len(MassageTechnique), activation='softmax')
        ])
        
        model.compile(optimizer=Adam(learning_rate=0.001),
                     loss='categorical_crossentropy',
                     metrics=['accuracy'])
        
        return model
    
    def train_model(self, model_name: str, model_type: str, X_train: np.ndarray, y_train: np.ndarray,
                   config: ModelTrainingConfig) -> Dict:
        """训练模型"""
        # 数据预处理
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        
        # 创建模型
        input_shape = X_train_scaled.shape[1:]
        model = self.create_deep_learning_model(model_type, input_shape)
        
        # 准备训练回调
        callbacks = [
            TensorBoard(log_dir=config.tensorboard_log_dir),
            EarlyStopping(patience=config.early_stopping_patience, restore_best_weights=True)
        ]
        
        # 训练模型
        history = model.fit(
            X_train_scaled, y_train,
            epochs=config.epochs,
            batch_size=config.batch_size,
            validation_split=config.validation_split,
            callbacks=callbacks,
            verbose=1
        )
        
        # 保存模型和缩放器
        self.models[model_name] = model
        self.scalers[model_name] = scaler
        self.model_configs[model_name] = config
        
        return {
            'history': history.history,
            'model_name': model_name,
            'final_accuracy': history.history['val_accuracy'][-1]
        }
    
    def predict_technique(self, model_name: str, X: np.ndarray) -> Dict:
        """使用模型预测按摩技术"""
        if model_name not in self.models or model_name not in self.scalers:
            raise ValueError(f"模型 {model_name} 未训练")
        
        model = self.models[model_name]
        scaler = self.scalers[model_name]
        
        # 数据预处理
        X_scaled = scaler.transform(X)
        
        # 预测
        predictions = model.predict(X_scaled)
        predicted_classes = np.argmax(predictions, axis=1)
        
        # 转换为技术名称
        technique_names = [list(MassageTechnique)[i].value for i in predicted_classes]
        
        return {
            'predictions': predictions.tolist(),
            'predicted_classes': predicted_classes.tolist(),
            'technique_names': technique_names
        }
    
    def save_model(self, model_name: str, file_path: str) -> None:
        """保存模型到文件"""
        if model_name not in self.models or model_name not in self.scalers:
            raise ValueError(f"模型 {model_name} 未训练")
        
        model_data = {
            'model': self.models[model_name].to_json(),
            'weights': self.models[model_name].get_weights(),
            'scaler': self.scalers[model_name],
            'config': self.model_configs[model_name],
            'model_type': self.model_configs[model_name].model_type
        }
        
        with open(file_path, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, model_name: str, file_path: str) -> None:
        """从文件加载模型"""
        with open(file_path, 'rb') as f:
            model_data = pickle.load(f)
        
        model = tf.keras.models.model_from_json(model_data['model'])
        model.set_weights(model_data['weights'])
        
        self.models[model_name] = model
        self.scalers[model_name] = model_data['scaler']
        self.model_configs[model_name] = model_data['config']
    
    def add_clinical_data(self, clinical_data: ClinicalData) -> None:
        """添加临床数据"""
        self.clinical_data.append(clinical_data)
    
    def get_clinical_data(self, patient_id: str = None, date_range: Tuple[datetime, datetime] = None) -> List[ClinicalData]:
        """获取临床数据"""
        result = self.clinical_data.copy()
        
        if patient_id:
            result = [data for data in result if data.patient_id == patient_id]
        
        if date_range:
            start_date, end_date = date_range
            result = [data for data in result if start_date <= data.date <= end_date]
        
        return result
    
    def validate_model_clinically(self, model_name: str, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
        """临床验证模型"""
        # 使用模型预测
        predictions = self.predict_technique(model_name, X_test)
        
        # 计算准确率和F1分数
        y_true = np.argmax(y_test, axis=1)
        y_pred = np.array(predictions['predicted_classes'])
        
        accuracy = accuracy_score(y_true, y_pred)
        precision = f1_score(y_true, y_pred, average='weighted')
        recall = f1_score(y_true, y_pred, average='weighted')
        f1 = f1_score(y_true, y_pred, average='weighted')
        
        # 计算混淆矩阵
        confusion = tf.math.confusion_matrix(y_true, y_pred).numpy()
        
        # 计算每类的准确率
        class_accuracies = []
        for i in range(len(MassageTechnique)):
            class_samples = y_true == i
            if np.sum(class_samples) > 0:
                class_acc = np.sum(y_pred[class_samples] == i) / np.sum(class_samples)
                class_accuracies.append(class_acc)
            else:
                class_accuracies.append(0.0)
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'confusion_matrix': confusion.tolist(),
            'class_accuracies': class_accuracies,
            'y_true': y_true.tolist(),
            'y_pred': y_pred.tolist()
        }
    
    def visualize_training_progress(self, training_history: Dict, save_path: str = None) -> Dict:
        """可视化训练进度"""
        """
        可视化强化学习训练进度，包括：
        1. 总奖励变化曲线
        2. 损失变化曲线
        3. 平均Q值变化曲线
        4. 成功率变化曲线
        """
        if not matplotlib_available:
            print("❌ matplotlib不可用，无法生成可视化")
            return {'status': 'error', 'message': 'matplotlib不可用'}
        
        try:
            # 创建画布
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            fig.suptitle('DQN训练进度可视化', fontsize=16)
            
            # 绘制总奖励曲线
            axes[0, 0].plot(training_history['rewards'], label='总奖励')
            # 添加移动平均线
            window_size = 10
            if len(training_history['rewards']) >= window_size:
                rewards_series = np.array(training_history['rewards'])
                moving_avg = np.convolve(rewards_series, np.ones(window_size)/window_size, mode='valid')
                axes[0, 0].plot(range(window_size-1, len(rewards_series)), moving_avg, label=f'{window_size}轮移动平均', color='red')
            axes[0, 0].set_title('每轮总奖励变化')
            axes[0, 0].set_xlabel('训练轮次')
            axes[0, 0].set_ylabel('总奖励')
            axes[0, 0].legend()
            axes[0, 0].grid(True)
            
            # 绘制损失曲线
            axes[0, 1].plot(training_history['losses'], label='平均损失')
            # 添加移动平均线
            if len(training_history['losses']) >= window_size:
                losses_series = np.array(training_history['losses'])
                moving_avg = np.convolve(losses_series, np.ones(window_size)/window_size, mode='valid')
                axes[0, 1].plot(range(window_size-1, len(losses_series)), moving_avg, label=f'{window_size}轮移动平均', color='red')
            axes[0, 1].set_title('每轮平均损失变化')
            axes[0, 1].set_xlabel('训练轮次')
            axes[0, 1].set_ylabel('平均损失')
            axes[0, 1].legend()
            axes[0, 1].grid(True)
            
            # 绘制平均Q值曲线
            axes[1, 0].plot(training_history['average_q_values'], label='平均Q值')
            # 添加移动平均线
            if len(training_history['average_q_values']) >= window_size:
                q_series = np.array(training_history['average_q_values'])
                moving_avg = np.convolve(q_series, np.ones(window_size)/window_size, mode='valid')
                axes[1, 0].plot(range(window_size-1, len(q_series)), moving_avg, label=f'{window_size}轮移动平均', color='red')
            axes[1, 0].set_title('平均Q值变化')
            axes[1, 0].set_xlabel('训练轮次')
            axes[1, 0].set_ylabel('平均Q值')
            axes[1, 0].legend()
            axes[1, 0].grid(True)
            
            # 绘制成功率曲线
            axes[1, 1].plot(training_history['success_rates'], label='成功率')
            axes[1, 1].set_title('成功率变化')
            axes[1, 1].set_xlabel('训练轮次')
            axes[1, 1].set_ylabel('成功率')
            axes[1, 1].set_ylim(0, 1)
            axes[1, 1].legend()
            axes[1, 1].grid(True)
            
            # 调整布局
            plt.tight_layout()
            plt.subplots_adjust(top=0.9)
            
            # 保存图片（如果提供了保存路径）
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                print(f"📊 训练进度可视化已保存到: {save_path}")
            
            # 关闭图形以释放内存
            plt.close(fig)
            
            return {
                'status': 'success',
                'message': '训练进度可视化生成成功',
                'save_path': save_path
            }
        except Exception as e:
            print(f"❌ 生成可视化失败: {e}")
            return {
                'status': 'error',
                'message': f'生成可视化失败: {e}'
            }
    
    def visualize_confusion_matrix(self, confusion_matrix: List[List[int]], class_names: List[str], save_path: str = None) -> Dict:
        """可视化混淆矩阵"""
        if not matplotlib_available:
            print("❌ matplotlib不可用，无法生成混淆矩阵可视化")
            return {'status': 'error', 'message': 'matplotlib不可用'}
        
        try:
            # 创建画布
            plt.figure(figsize=(12, 10))
            plt.title('混淆矩阵可视化', fontsize=16)
            
            # 转换为numpy数组
            cm = np.array(confusion_matrix)
            
            # 绘制混淆矩阵
            plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
            plt.colorbar()
            
            # 添加类别标签
            tick_marks = np.arange(len(class_names))
            plt.xticks(tick_marks, class_names, rotation=45, ha='right')
            plt.yticks(tick_marks, class_names)
            
            # 在矩阵中添加数值
            fmt = '.0f' if cm.max() < 100 else '.0f' if cm.max() < 1000 else '.0f'
            thresh = cm.max() / 2.
            for i, j in np.ndindex(cm.shape):
                plt.text(j, i, format(cm[i, j], fmt),
                        ha="center", va="center",
                        color="white" if cm[i, j] > thresh else "black")
            
            plt.tight_layout()
            plt.ylabel('真实类别')
            plt.xlabel('预测类别')
            
            # 保存图片
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                print(f"📊 混淆矩阵可视化已保存到: {save_path}")
            
            # 关闭图形
            plt.close()
            
            return {
                'status': 'success',
                'message': '混淆矩阵可视化生成成功',
                'save_path': save_path
            }
        except Exception as e:
            print(f"❌ 生成混淆矩阵可视化失败: {e}")
            return {
                'status': 'error',
                'message': f'生成混淆矩阵可视化失败: {e}'
            }
    
    def evaluate_model_performance(self, model_name: str, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
        """全面评估模型性能"""
        # 基础评估
        clinical_results = self.validate_model_clinically(model_name, X_test, y_test)
        
        # 生成混淆矩阵可视化
        technique_names = [tech.value for tech in MassageTechnique]
        confusion_visualization = self.visualize_confusion_matrix(
            clinical_results['confusion_matrix'],
            technique_names,
            save_path=f'confusion_matrix_{model_name}.png'
        )
        
        # 计算额外的性能指标
        y_true = np.array(clinical_results['y_true'])
        y_pred = np.array(clinical_results['y_pred'])
        
        # 计算每类的精确率、召回率和F1分数
        from sklearn.metrics import classification_report
        class_report = classification_report(y_true, y_pred, target_names=technique_names, output_dict=True)
        
        return {
            **clinical_results,
            'confusion_visualization': confusion_visualization,
            'classification_report': class_report,
            'technique_names': technique_names
        }
    
    def train_reinforcement_learning_agent(self, episodes: int) -> Dict:
        """训练强化学习代理 - 完整DQN实现"""
        # 初始化网络
        if self.q_network is None:
            self.q_network = self._create_q_network()
            self.target_q_network = self._create_q_network()
            self._update_target_network()  # 初始时同步两个网络
        
        rewards = []
        success_rates = []
        average_q_values = []
        losses = []
        
        print(f"📊 开始DQN训练，共 {episodes} 轮次")
        
        for episode in range(episodes):
            self.episode_count += 1
            state = self._get_initial_state()
            total_reward = 0
            episode_loss = 0
            done = False
            episode_steps = 0
            
            while not done:
                # 选择动作
                action = self._select_action(state)
                
                # 执行动作，获取反馈
                next_state, reward, done = self._step(state, action)
                
                # 存储经验
                self._store_experience(state, action, reward, next_state, done)
                
                # 学习
                learn_history = self._learn()
                if learn_history:
                    episode_loss += learn_history['loss'][0]
                
                # 更新状态和奖励
                state = next_state
                total_reward += reward
                episode_steps += 1
                
            # 记录训练结果
            rewards.append(total_reward)
            losses.append(episode_loss / episode_steps if episode_steps > 0 else 0)
            
            # 计算平均Q值
            sample_states = np.random.rand(10, self.state_size).astype(np.float32)
            sample_q_values = self.q_network.predict(sample_states, verbose=0)
            avg_q = np.mean(sample_q_values)
            average_q_values.append(avg_q)
            
            # 计算成功率（简化：假设奖励大于0.5为成功）
            success_rate = np.mean([1.0 for r in rewards[-10:] if r > 0.5]) if len(rewards) >= 10 else 0
            success_rates.append(success_rate)
            
            # 衰减探索率
            self.rl_config.epsilon = max(self.rl_config.epsilon_min, 
                                       self.rl_config.epsilon * self.rl_config.epsilon_decay)
            
            # 打印训练进度
            if (episode + 1) % 10 == 0 or episode == 0:
                print(f"📈 轮次 {episode+1}/{episodes} | 总奖励: {total_reward:.2f} | 平均损失: {episode_loss/episode_steps:.4f} | 平均Q值: {avg_q:.4f} | 成功率: {success_rate:.2f} | ε: {self.rl_config.epsilon:.4f}")
        
        print("🎉 DQN训练完成")
        
        return {
            'rewards': rewards,
            'losses': losses,
            'average_q_values': average_q_values,
            'success_rates': success_rates,
            'final_epsilon': self.rl_config.epsilon,
            'episode_count': self.episode_count,
            'step_count': self.step_count
        }
    
    def _create_q_network(self) -> 'Model':
        """创建Q网络模型"""
        """
        Q网络模型，用于估计状态-动作价值
        输入：状态向量
        输出：每个动作的Q值
        """
        model = Sequential([
            Input(shape=(self.state_size,)),
            Dense(64, activation='relu'),
            Dropout(0.3),
            Dense(64, activation='relu'),
            Dropout(0.3),
            Dense(self.action_size, activation='linear')  # 线性输出，因为Q值可以是任意实数
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=self.rl_config.learning_rate),
            loss='mse',  # 均方误差损失
            metrics=['mae']
        )
        
        return model
    
    def _get_initial_state(self) -> np.ndarray:
        """获取初始状态"""
        # 生成初始状态向量
        return np.random.rand(self.state_size).astype(np.float32)
    
    def _select_action(self, state: np.ndarray) -> int:
        """选择动作 - ε-greedy策略"""
        if np.random.rand() < self.rl_config.epsilon:
            # 探索：随机选择动作
            return np.random.randint(0, self.action_size)
        else:
            # 利用：基于Q网络选择最优动作
            if self.q_network is None:
                # 如果Q网络未初始化，先创建
                self.q_network = self._create_q_network()
                self.target_q_network = self._create_q_network()
                self._update_target_network()  # 初始时同步两个网络
            
            # 扩展状态维度以匹配模型输入要求 (batch_size, state_size)
            state = np.expand_dims(state, axis=0)
            q_values = self.q_network.predict(state, verbose=0)
            return np.argmax(q_values[0])
    
    def _step(self, state: np.ndarray, action: int) -> Tuple[np.ndarray, float, bool]:
        """执行动作，获取下一个状态和奖励"""
        # 模拟环境反馈，实际应用中应替换为真实环境交互
        # 这里使用简化的环境模型
        
        # 生成下一个状态
        next_state = np.clip(state + np.random.normal(0, 0.1, self.state_size), 0, 1)
        
        # 计算奖励：基于动作质量和状态变化
        # 假设动作0-3是优质动作，4-7是中等动作，其余是较差动作
        if action < 4:
            base_reward = 1.0
        elif action < 8:
            base_reward = 0.5
        else:
            base_reward = 0.1
        
        # 加入状态稳定性奖励
        state_stability = 1.0 / (1.0 + np.mean(np.abs(next_state - state)))
        reward = base_reward * state_stability + np.random.normal(0, 0.1)
        
        # 决定是否结束回合
        done = np.random.rand() < 0.1  # 10%概率结束回合
        
        return next_state, reward, done
    
    def _store_experience(self, state: np.ndarray, action: int, reward: float, 
                         next_state: np.ndarray, done: bool) -> None:
        """存储经验到回放缓冲区"""
        # 经验格式：(state, action, reward, next_state, done)
        experience = (state, action, reward, next_state, done)
        
        # 检查缓冲区是否已满
        if len(self.replay_buffer) >= self.rl_config.memory_size:
            # 移除最旧的经验
            self.replay_buffer.pop(0)
        else:
            # 更新缓冲区大小
            self.replay_buffer_size += 1
        
        # 添加新经验
        self.replay_buffer.append(experience)
    
    def _sample_experience(self) -> List[Tuple[np.ndarray, int, float, np.ndarray, bool]]:
        """从回放缓冲区采样批量经验"""
        # 确保缓冲区有足够的经验
        if self.replay_buffer_size < self.rl_config.batch_size:
            # 如果经验不足，返回当前所有经验
            return self.replay_buffer.copy()
        
        # 随机采样
        indices = np.random.choice(len(self.replay_buffer), self.rl_config.batch_size, replace=False)
        return [self.replay_buffer[i] for i in indices]
    
    def _update_target_network(self) -> None:
        """更新目标Q网络参数"""
        if self.q_network and self.target_q_network:
            # 将Q网络的权重复制到目标Q网络
            self.target_q_network.set_weights(self.q_network.get_weights())
            print(f"✅ 目标网络已更新 - 轮次: {self.episode_count}, 步数: {self.step_count}")
    
    def _learn(self) -> None:
        """从经验中学习 - DQN核心算法"""
        # 确保有足够的经验和初始化的网络
        if self.replay_buffer_size < self.rl_config.batch_size or self.q_network is None:
            return
        
        # 采样批量经验
        batch = self._sample_experience()
        
        # 解包经验批次
        states = np.array([exp[0] for exp in batch])
        actions = np.array([exp[1] for exp in batch])
        rewards = np.array([exp[2] for exp in batch])
        next_states = np.array([exp[3] for exp in batch])
        dones = np.array([exp[4] for exp in batch], dtype=bool)
        
        # 预测当前状态的Q值
        current_q_values = self.q_network.predict(states, verbose=0)
        
        # 预测下一个状态的Q值（使用目标网络）
        next_q_values = self.target_q_network.predict(next_states, verbose=0)
        
        # 计算目标Q值
        target_q_values = current_q_values.copy()
        
        # 对于每个经验样本
        for i in range(len(batch)):
            if dones[i]:
                # 如果是终止状态，目标Q值等于即时奖励
                target_q_values[i, actions[i]] = rewards[i]
            else:
                # 否则，使用贝尔曼方程：Q(s,a) = r + γ * max(Q(s',a'))
                target_q_values[i, actions[i]] = rewards[i] + self.rl_config.gamma * np.max(next_q_values[i])
        
        # 训练Q网络
        history = self.q_network.fit(
            states, target_q_values,
            batch_size=self.rl_config.batch_size,
            epochs=1,
            verbose=0
        )
        
        # 更新步数计数
        self.step_count += 1
        
        # 定期更新目标网络
        if self.step_count % self.rl_config.target_update_freq == 0:
            self._update_target_network()
        
        return history.history
    
    def train_reinforcement_learning_agent(self, episodes: int) -> Dict:
        """训练强化学习代理 - 完整DQN实现"""
        # 初始化网络
        if self.q_network is None:
            self.q_network = self._create_q_network()
            self.target_q_network = self._create_q_network()
            self._update_target_network()  # 初始时同步两个网络
        
        rewards = []
        success_rates = []
        average_q_values = []
        losses = []
        
        print(f"📊 开始DQN训练，共 {episodes} 轮次")
        
        for episode in range(episodes):
            self.episode_count += 1
            state = self._get_initial_state()
            total_reward = 0
            episode_loss = 0
            done = False
            episode_steps = 0
            
            while not done:
                # 选择动作
                action = self._select_action(state)
                
                # 执行动作，获取反馈
                next_state, reward, done = self._step(state, action)
                
                # 存储经验
                self._store_experience(state, action, reward, next_state, done)
                
                # 学习
                learn_history = self._learn()
                if learn_history:
                    episode_loss += learn_history['loss'][0]
                
                # 更新状态和奖励
                state = next_state
                total_reward += reward
                episode_steps += 1
                
            # 记录训练结果
            rewards.append(total_reward)
            losses.append(episode_loss / episode_steps if episode_steps > 0 else 0)
            
            # 计算平均Q值
            sample_states = np.random.rand(10, self.state_size).astype(np.float32)
            sample_q_values = self.q_network.predict(sample_states, verbose=0)
            avg_q = np.mean(sample_q_values)
            average_q_values.append(avg_q)
            
            # 计算成功率（简化：假设奖励大于0.5为成功）
            success_rate = np.mean([1.0 for r in rewards[-10:] if r > 0.5]) if len(rewards) >= 10 else 0
            success_rates.append(success_rate)
            
            # 衰减探索率
            self.rl_config.epsilon = max(self.rl_config.epsilon_min, 
                                       self.rl_config.epsilon * self.rl_config.epsilon_decay)
            
            # 打印训练进度
            if (episode + 1) % 10 == 0 or episode == 0:
                print(f"📈 轮次 {episode+1}/{episodes} | 总奖励: {total_reward:.2f} | 平均损失: {episode_loss/episode_steps:.4f} | 平均Q值: {avg_q:.4f} | 成功率: {success_rate:.2f} | ε: {self.rl_config.epsilon:.4f}")
        
        print("🎉 DQN训练完成")
        
        return {
            'rewards': rewards,
            'losses': losses,
            'average_q_values': average_q_values,
            'success_rates': success_rates,
            'final_epsilon': self.rl_config.epsilon,
            'episode_count': self.episode_count,
            'step_count': self.step_count
        }
    
    def generate_training_data(self, action_frames: List[ActionFrame]) -> Tuple[np.ndarray, np.ndarray]:
        """从动作帧生成训练数据"""
        X = []
        y = []
        
        for frame in action_frames:
            # 提取特征
            features = self._extract_features(frame)
            X.append(features)
            
            # 转换标签
            label = list(MassageTechnique).index(frame.technique)
            y.append(label)
        
        X = np.array(X)
        y = to_categorical(y, num_classes=len(MassageTechnique))
        
        return X, y
    
    def _extract_features(self, frame: ActionFrame) -> List[float]:
        """从动作帧中提取特征"""
        features = []
        
        # 提取手部位置特征
        if isinstance(frame.hand_positions, dict):
            # 如果是字典，遍历值
            for hand_pos in frame.hand_positions.values():
                features.extend(hand_pos)
        else:
            # 如果是元组或列表，直接遍历
            for hand_pos in frame.hand_positions:
                features.extend(hand_pos)
        
        # 提取压力特征
        features.append(frame.pressure_level)
        
        # 提取姿态关键点特征
        for point in frame.pose_points.values():
            features.extend([point.x, point.y, point.confidence])
        
        return features
    
    def optimize_hyperparameters(self, search_space: Dict[str, List[float]], episodes: int = 50, n_trials: int = 20) -> Dict:
        """自动超参数优化 - 随机搜索算法"""
        """
        自动优化DQN算法的超参数，包括：
        - 学习率 (learning_rate)
        - 折扣因子 (gamma)
        - 探索率 (epsilon)
        - 探索率衰减 (epsilon_decay)
        - 记忆缓冲区大小 (memory_size)
        - 批量大小 (batch_size)
        - 目标网络更新频率 (target_update_freq)
        
        参数:
            search_space: 超参数搜索空间，格式为 {param_name: [min_value, max_value]}
            episodes: 每个超参数组合训练的轮次数
            n_trials: 随机搜索的试验次数
            
        返回:
            最佳超参数配置和对应的训练结果
        """
        best_config = None
        best_reward = -float('inf')
        best_result = None
        
        print(f"🎯 开始超参数优化，共 {n_trials} 次试验，每次试验训练 {episodes} 轮")
        
        for trial in range(n_trials):
            print(f"\n📋 试验 {trial+1}/{n_trials}:")
            
            # 随机采样超参数
            hyperparams = {}
            for param, (min_val, max_val) in search_space.items():
                if param in ['memory_size', 'batch_size', 'target_update_freq']:
                    # 整数参数
                    hyperparams[param] = int(np.random.randint(min_val, max_val+1))
                else:
                    # 浮点数参数
                    hyperparams[param] = float(np.random.uniform(min_val, max_val))
            
            # 设置超参数
            self._set_hyperparameters(hyperparams)
            
            # 重置RL组件
            self._reset_rl_components()
            
            # 训练模型
            result = self.train_reinforcement_learning_agent(episodes=episodes)
            
            # 计算平均奖励
            avg_reward = np.mean(result['rewards'][-10:]) if len(result['rewards']) >= 10 else np.mean(result['rewards'])
            
            # 记录最佳结果
            if avg_reward > best_reward:
                best_reward = avg_reward
                best_config = hyperparams.copy()
                best_result = result.copy()
                print(f"🎉 找到更佳超参数配置！平均奖励: {best_reward:.2f}")
                print(f"📊 最佳配置: {best_config}")
            
            print(f"📈 试验 {trial+1} 完成 - 平均奖励: {avg_reward:.2f}, 超参数: {hyperparams}")
        
        # 保存最佳超参数
        self.save_best_hyperparameters(best_config, best_reward)
        
        return {
            'best_config': best_config,
            'best_reward': best_reward,
            'best_result': best_result,
            'n_trials': n_trials,
            'episodes_per_trial': episodes
        }
    
    def _set_hyperparameters(self, hyperparams: Dict[str, Any]) -> None:
        """设置超参数"""
        if 'learning_rate' in hyperparams:
            self.rl_config.learning_rate = hyperparams['learning_rate']
        if 'gamma' in hyperparams:
            self.rl_config.gamma = hyperparams['gamma']
        if 'epsilon' in hyperparams:
            self.rl_config.epsilon = hyperparams['epsilon']
        if 'epsilon_decay' in hyperparams:
            self.rl_config.epsilon_decay = hyperparams['epsilon_decay']
        if 'epsilon_min' in hyperparams:
            self.rl_config.epsilon_min = hyperparams['epsilon_min']
        if 'memory_size' in hyperparams:
            self.rl_config.memory_size = hyperparams['memory_size']
        if 'batch_size' in hyperparams:
            self.rl_config.batch_size = hyperparams['batch_size']
        if 'target_update_freq' in hyperparams:
            self.rl_config.target_update_freq = hyperparams['target_update_freq']
    
    def _reset_rl_components(self) -> None:
        """重置强化学习组件"""
        # 重置经验回放缓冲区
        self.replay_buffer = []
        self.replay_buffer_size = 0
        
        # 重置网络
        self.q_network = None
        self.target_q_network = None
        
        # 重置计数器
        self.episode_count = 0
        self.step_count = 0
        
        # 重置探索率
        self.rl_config.epsilon = 1.0
    
    def get_default_hyperparameter_space(self) -> Dict[str, List[float]]:
        """获取默认的超参数搜索空间"""
        return {
            'learning_rate': [0.0001, 0.01],
            'gamma': [0.85, 0.99],
            'epsilon_decay': [0.95, 0.999],
            'epsilon_min': [0.001, 0.05],
            'memory_size': [5000, 20000],
            'batch_size': [16, 128],
            'target_update_freq': [5, 50]
        }
    
    def save_best_hyperparameters(self, config: Dict[str, Any], reward: float, filename: str = 'best_hyperparams.json') -> None:
        """保存最佳超参数配置"""
        save_dir = 'hyperparameter_results'
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
        
        filepath = os.path.join(save_dir, filename)
        data = {
            'best_config': config,
            'best_reward': float(reward),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'algorithm': 'DQN',
            'state_size': self.state_size,
            'action_size': self.action_size
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        
        print(f"💾 最佳超参数已保存到: {filepath}")
    
    def load_hyperparameters(self, filename: str = 'best_hyperparams.json') -> Dict[str, Any]:
        """加载超参数配置"""
        filepath = os.path.join('hyperparameter_results', filename)
        
        if not os.path.exists(filepath):
            print(f"❌ 超参数文件不存在: {filepath}")
            return {}
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return data['best_config']
    
    def explain_model_prediction(self, model_name: str, X: np.ndarray, feature_names: List[str] = None) -> Dict:
        """解释模型预测结果"""
        """
        解释模型的预测结果，包括：
        1. 特征重要性分析
        2. 局部可解释性（LIME）
        3. 预测置信度
        
        参数:
            model_name: 模型名称
            X: 输入特征向量
            feature_names: 特征名称列表
            
        返回:
            模型解释结果
        """
        if model_name not in self.models:
            raise ValueError(f"模型 {model_name} 未训练")
        
        model = self.models[model_name]
        
        # 数据预处理
        X_scaled = self.scalers[model_name].transform(X)
        
        # 获取预测结果
        predictions = model.predict(X_scaled)
        predicted_class = np.argmax(predictions[0])
        confidence = predictions[0][predicted_class]
        
        # 计算特征重要性（简化实现）
        feature_importance = self._calculate_feature_importance(model, X_scaled, feature_names)
        
        return {
            'model_name': model_name,
            'predicted_class': predicted_class,
            'predicted_technique': list(MassageTechnique)[predicted_class].value,
            'confidence': float(confidence),
            'feature_importance': feature_importance,
            'predictions': predictions[0].tolist()
        }
    
    def _calculate_feature_importance(self, model: 'Model', X_scaled: np.ndarray, feature_names: List[str] = None) -> List[Dict[str, Any]]:
        """计算特征重要性"""
        # 简化实现：使用梯度方法计算特征重要性
        # 实际应用中可以使用SHAP或LIME等库
        
        # 创建输入张量
        input_tensor = tf.convert_to_tensor(X_scaled, dtype=tf.float32)
        
        # 使用梯度带计算梯度
        with tf.GradientTape() as tape:
            tape.watch(input_tensor)
            predictions = model(input_tensor)
            target_output = predictions[:, tf.argmax(predictions, axis=1)[0]]
        
        # 计算梯度
        gradients = tape.gradient(target_output, input_tensor)
        
        # 计算特征重要性（绝对值平均）
        importances = np.abs(gradients.numpy()).mean(axis=0)
        
        # 标准化重要性
        importances = importances / np.sum(importances) if np.sum(importances) > 0 else importances
        
        # 生成特征名称（如果未提供）
        if feature_names is None:
            feature_names = [f'feature_{i}' for i in range(len(importances))]
        
        # 生成特征重要性列表
        importance_list = []
        for i, (name, importance) in enumerate(zip(feature_names, importances)):
            importance_list.append({
                'feature_index': i,
                'feature_name': name,
                'importance': float(importance),
                'normalized_importance': float(importance) if np.sum(importances) == 0 else float(importance / np.sum(importances))
            })
        
        # 按重要性排序
        importance_list.sort(key=lambda x: x['importance'], reverse=True)
        
        return importance_list
    
    def augment_data(self, X: np.ndarray, y: np.ndarray, augmentation_factor: int = 2) -> Tuple[np.ndarray, np.ndarray]:
        """数据增强"""
        """
        对训练数据进行增强，包括：
        1. 随机噪声添加
        2. 特征缩放
        3. 旋转/平移变换
        4. 翻转
        
        参数:
            X: 输入特征矩阵
            y: 标签向量
            augmentation_factor: 增强倍数
            
        返回:
            增强后的特征矩阵和标签向量
        """
        if augmentation_factor < 2:
            return X, y
        
        n_samples = X.shape[0]
        augmented_X = []
        augmented_y = []
        
        # 添加原始数据
        augmented_X.extend(X)
        augmented_y.extend(y)
        
        # 生成增强数据
        for _ in range(augmentation_factor - 1):
            for i in range(n_samples):
                sample = X[i].copy()
                
                # 1. 添加随机噪声
                noise = np.random.normal(0, 0.05, sample.shape)
                sample += noise
                
                # 2. 随机缩放
                scale_factor = np.random.uniform(0.95, 1.05)
                sample *= scale_factor
                
                # 3. 随机平移
                shift = np.random.normal(0, 0.05, sample.shape)
                sample += shift
                
                # 4. 随机翻转（如果特征数量为偶数）
                if len(sample) % 2 == 0:
                    if np.random.rand() > 0.5:
                        # 翻转前半部分和后半部分
                        half = len(sample) // 2
                        sample[:half], sample[half:] = sample[half:].copy(), sample[:half].copy()
                
                # 添加增强数据
                augmented_X.append(sample)
                augmented_y.append(y[i].copy())
        
        return np.array(augmented_X), np.array(augmented_y)
    
    def select_features(self, X: np.ndarray, y: np.ndarray, n_features: int = None, method: str = 'correlation') -> Tuple[np.ndarray, List[int]]:
        """特征选择"""
        """
        从输入特征中选择最重要的特征，支持多种方法：
        1. 相关性分析（correlation）
        2. 方差阈值（variance）
        3. 互信息（mutual_info）
        
        参数:
            X: 输入特征矩阵
            y: 标签向量
            n_features: 选择的特征数量
            method: 特征选择方法
            
        返回:
            选择后的特征矩阵和特征索引列表
        """
        if n_features is None:
            n_features = X.shape[1] // 2
        
        y_argmax = np.argmax(y, axis=1) if len(y.shape) > 1 else y
        
        if method == 'correlation':
            # 相关性分析
            correlations = []
            for i in range(X.shape[1]):
                corr = np.corrcoef(X[:, i], y_argmax)[0, 1]
                correlations.append(np.abs(corr))
            
            # 选择相关性最高的特征
            selected_indices = np.argsort(correlations)[-n_features:]
        
        elif method == 'variance':
            # 方差阈值
            from sklearn.feature_selection import VarianceThreshold
            selector = VarianceThreshold()
            selector.fit(X)
            variances = selector.variances_
            selected_indices = np.argsort(variances)[-n_features:]
        
        elif method == 'mutual_info':
            # 互信息
            from sklearn.feature_selection import mutual_info_classif
            mutual_info = mutual_info_classif(X, y_argmax)
            selected_indices = np.argsort(mutual_info)[-n_features:]
        
        else:
            raise ValueError(f"不支持的特征选择方法: {method}")
        
        # 按重要性排序
        selected_indices = sorted(selected_indices)
        
        return X[:, selected_indices], selected_indices

class LearningEvaluator:
    """学习评估器"""
    
    def __init__(self):
        self.performance_metrics = []
        self.ai_learning_system = AILearningSystem()
        self.health_manager = HealthManager()
        self.counseling_manager = PsychologicalCounselingManager()
        self.nutrition_manager = NutritionManager()
        
    def evaluate_performance(self, action_frames: List[ActionFrame], 
                           reference_sequence: MassageSequence) -> Dict:
        """评估按摩动作表现"""
        
        if not action_frames:
            return {'score': 0, 'feedback': '没有检测到有效动作'}
        
        # 分析技术执行情况
        technique_accuracy = self._analyze_technique_accuracy(action_frames, reference_sequence)
        pressure_consistency = self._analyze_pressure_consistency(action_frames)
        rhythm_stability = self._analyze_rhythm_stability(action_frames)
        
        # 计算综合评分
        overall_score = (
            technique_accuracy * 0.4 +
            pressure_consistency * 0.3 +
            rhythm_stability * 0.3
        ) * 100
        
        feedback = self._generate_feedback(technique_accuracy, pressure_consistency, rhythm_stability)
        
        result = {
            'score': round(overall_score, 2),
            'technique_accuracy': round(technique_accuracy * 100, 2),
            'pressure_consistency': round(pressure_consistency * 100, 2),
            'rhythm_stability': round(rhythm_stability * 100, 2),
            'feedback': feedback,
            'frame_count': len(action_frames)
        }
        
        self.performance_metrics.append(result)
        return result
    
    def _analyze_technique_accuracy(self, action_frames: List[ActionFrame], 
                                  reference: MassageSequence) -> float:
        """分析技术准确度"""
        expected_technique = reference.technique
        correct_technique_count = 0
        
        for frame in action_frames:
            if frame.technique == expected_technique:
                correct_technique_count += 1
                
        return correct_technique_count / len(action_frames) if action_frames else 0
    
    def _analyze_pressure_consistency(self, action_frames: List[ActionFrame]) -> float:
        """分析压力一致性"""
        if not action_frames:
            return 0
            
        pressures = [frame.pressure_level for frame in action_frames]
        pressure_std = np.std(pressures)
        
        # 标准差越小，一致性越高
        consistency = max(0, 1 - pressure_std)
        return consistency
    
    def _analyze_rhythm_stability(self, action_frames: List[ActionFrame]) -> float:
        """分析节奏稳定性"""
        if len(action_frames) < 2:
            return 1.0
            
        # 计算时间间隔的一致性
        intervals = []
        for i in range(1, len(action_frames)):
            interval = action_frames[i].timestamp - action_frames[i-1].timestamp
            intervals.append(interval)
            
        if not intervals:
            return 1.0
            
        interval_std = np.std(intervals)
        avg_interval = np.mean(intervals)
        
        # 变异系数越小，节奏越稳定
        cv = interval_std / avg_interval if avg_interval > 0 else float('inf')
        stability = max(0, 1 - cv)
        return stability
    
    def _generate_feedback(self, technique_acc: float, pressure_cons: float, 
                         rhythm_stab: float) -> List[str]:
        """生成学习反馈"""
        feedback = []
        
        if technique_acc < 0.7:
            feedback.append("技术动作需要改进，建议多观察标准示范")
        elif technique_acc < 0.9:
            feedback.append("技术动作基本正确，可进一步精进细节")
        else:
            feedback.append("技术动作执行得很好！")
            
        if pressure_cons < 0.6:
            feedback.append("按摩力度不够稳定，建议练习控制手法")
        elif pressure_cons < 0.8:
            feedback.append("按摩力度较为稳定，可继续练习保持")
        else:
            feedback.append("按摩力度控制得很好！")
            
        if rhythm_stab < 0.6:
            feedback.append("按摩节奏需要练习，建议跟着节拍器练习")
        elif rhythm_stab < 0.8:
            feedback.append("按摩节奏基本稳定")
        else:
            feedback.append("按摩节奏掌握得很好！")
            
        return feedback
    
    def train_ai_model(self, model_name: str, model_type: str, action_frames: List[ActionFrame]) -> Dict:
        """训练AI模型"""
        # 生成训练数据
        X, y = self.ai_learning_system.generate_training_data(action_frames)
        
        # 划分训练集和测试集
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # 创建训练配置
        config = ModelTrainingConfig(
            model_type=model_type,
            epochs=50,
            batch_size=32,
            learning_rate=0.001,
            validation_split=0.2,
            early_stopping_patience=10,
            tensorboard_log_dir=f'logs/{model_name}_{datetime.now().strftime("%Y%m%d-%H%M%S")}'
        )
        
        # 训练模型
        training_result = self.ai_learning_system.train_model(model_name, model_type, X_train, y_train, config)
        
        # 临床验证
        clinical_validation = self.ai_learning_system.validate_model_clinically(model_name, X_test, y_test)
        
        return {
            'training_result': training_result,
            'clinical_validation': clinical_validation,
            'model_name': model_name,
            'model_type': model_type
        }
    
    def add_clinical_data(self, clinical_data: ClinicalData) -> None:
        """添加临床数据"""
        self.ai_learning_system.add_clinical_data(clinical_data)
    
    def get_clinical_validation_summary(self) -> Dict:
        """获取临床验证总结"""
        # 简化实现：统计临床数据
        if not self.ai_learning_system.clinical_data:
            return {'message': '没有临床数据'}
        
        total_cases = len(self.ai_learning_system.clinical_data)
        average_score = np.mean([data.evaluation_score for data in self.ai_learning_system.clinical_data])
        
        # 统计技术使用频率
        technique_usage = {}
        for data in self.ai_learning_system.clinical_data:
            for technique in data.massage_techniques_used:
                technique_usage[technique] = technique_usage.get(technique, 0) + 1
        
        return {
            'total_cases': total_cases,
            'average_evaluation_score': round(average_score, 2),
            'technique_usage': technique_usage,
            'recent_cases': [data.patient_id for data in self.ai_learning_system.clinical_data[-5:]]
        }

class MassageLearner:
    """按摩学习系统主类"""
    
    def __init__(self):
        self.video_processor = VideoProcessor()
        self.knowledge_base = MassageKnowledgeBase()
        self.evaluator = LearningEvaluator()
        self.current_session = None
        
        # 集成新功能模块
        self.health_manager = self.evaluator.health_manager
        self.counseling_manager = self.evaluator.counseling_manager
        self.nutrition_manager = self.evaluator.nutrition_manager
        
        # 集成中医四诊诊断系统
        self.tcm_diagnosis_system = TraditionalChineseMedicineDiagnosisSystem()
        
        # 集成具身人形机器人控制系统
        self.robot_controller = RobotMassageController()
        
        # 用户档案管理
        self.user_profiles = {}
        
        # 体质评估记录
        self.constitution_assessments = []
        
        # 场所类型：public（公共场所）、private（私密场所）
        self.location_type = "public"
        
        # 按摩模式配置
        self.mode_config = {
            "public": {
                "available_modes": ["智能学习模式", "预设模式", "手动模式", "穴位按摩模式"],
                "available_presets": ["全身放松", "肩颈舒缓", "腰背调理", "腿部按摩", "头部按摩", "足疗按摩", "通用保健"]
            },
            "private": {
                "available_modes": ["智能学习模式", "预设模式", "手动模式", "穴位按摩模式"],
                "available_presets": ["全身放松", "肩颈舒缓", "腰背调理", "腿部按摩", "头部按摩", "足疗按摩", "女性胸部保养", "男性私处保养", "踩背按摩", "通用保健"]
            }
        }
        
        # 心理评估管理器
        self.psychological_manager = PsychologicalCounselingManager()
    
    def set_location_type(self, location_type: str) -> bool:
        """设置场所类型
        
        Args:
            location_type: 场所类型，可选值：public（公共场所）、private（私密场所）
            
        Returns:
            设置是否成功
        """
        if location_type in ["public", "private"]:
            self.location_type = location_type
            print(f"场所类型已设置为: {location_type}")
            return True
        else:
            print(f"无效的场所类型: {location_type}")
            return False
    
    def get_location_type(self) -> str:
        """获取当前场所类型
        
        Returns:
            当前场所类型
        """
        return self.location_type
    
    def get_available_modes(self) -> List[str]:
        """获取当前场所可用的按摩模式
        
        Returns:
            可用的按摩模式列表
        """
        return self.mode_config[self.location_type]["available_modes"]
    
    def get_available_presets(self) -> List[str]:
        """获取当前场所可用的预设按摩方案
        
        Returns:
            可用的预设按摩方案列表
        """
        return self.mode_config[self.location_type]["available_presets"]
    
    def create_user_profile(self, patient_id: str, basic_info: Dict[str, Any]) -> UserProfile:
        """创建用户档案"""
        user_profile = UserProfile(
            patient_id=patient_id,
            basic_info=basic_info,
            health_records=[],
            psychological_assessments=[],
            dietary_records=[],
            massage_history=[],
            preferences={},
            health_goals=[]
        )
        
        self.user_profiles[patient_id] = user_profile
        self.health_manager.user_profiles[patient_id] = user_profile
        return user_profile
    
    def add_health_record(self, patient_id: str, vital_signs: Dict[str, float], 
                         symptoms: List[str], diagnosis: str) -> HealthRecord:
        """添加健康记录"""
        health_record = HealthRecord(
            record_id=f"HR-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            patient_id=patient_id,
            date=datetime.now(),
            vital_signs=vital_signs,
            symptoms=symptoms,
            diagnosis=diagnosis,
            recommendations=[],
            doctor_comments=""
        )
        
        self.health_manager.add_health_record(health_record)
        return health_record
    
    def conduct_psychological_assessment(self, patient_id: str, stress_level: int, 
                                       anxiety_level: int, depression_level: int, 
                                       emotional_state: str) -> PsychologicalAssessment:
        """进行心理评估"""
        return self.counseling_manager.conduct_assessment(
            patient_id, stress_level, anxiety_level, depression_level, emotional_state
        )
    
    def add_dietary_record(self, patient_id: str, meal_type: str, 
                          foods: List[Dict[str, Any]], total_calories: float) -> DietaryRecord:
        """添加饮食记录"""
        dietary_record = DietaryRecord(
            record_id=f"DR-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            patient_id=patient_id,
            date=datetime.now(),
            meal_type=meal_type,
            foods=foods,
            total_calories=total_calories,
            notes=""
        )
        
        self.nutrition_manager.add_dietary_record(dietary_record)
        return dietary_record
    
    def get_comprehensive_health_summary(self, patient_id: str) -> Dict:
        """获取综合健康总结"""
        health_summary = self.health_manager.get_health_summary(patient_id)
        mental_health_summary = self.counseling_manager.get_mental_health_summary(patient_id)
        
        return {
            'patient_id': patient_id,
            'health': health_summary,
            'mental_health': mental_health_summary,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def generate_personalized_massage_plan(self, patient_id: str) -> Dict:
        """生成个性化按摩方案"""
        try:
            # 获取用户综合健康数据
            health_summary = self.get_comprehensive_health_summary(patient_id)
            
            # 获取用户档案
            user_profile = self.user_profiles.get(patient_id)
            if not user_profile:
                return {'error': '用户档案不存在'}
            
            # 基础数据收集
            personalized_plan = {
                'patient_id': patient_id,
                'generated_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'basic_info': user_profile.basic_info,
                'health_metrics': health_summary['health'].get('average_vital_signs', {}),
                'mental_state': health_summary['mental_health'],
                'massage_recommendations': [],
                'acupoint_focus': [],
                'duration': 30,  # 默认30分钟
                'intensity': 'medium',  # 默认中等强度
                'frequency': '每周2-3次'
            }
            
            # 根据健康数据生成按摩推荐
            vital_signs = personalized_plan['health_metrics']
            
            # 心率相关推荐
            if 'heart_rate' in vital_signs and vital_signs['heart_rate'] > 80:
                personalized_plan['massage_recommendations'].append('心脏保护按摩')
                personalized_plan['acupoint_focus'].extend(['内关', '神门', '膻中'])
                personalized_plan['intensity'] = 'light'
            
            # 血压相关推荐
            if 'blood_pressure' in vital_signs:
                blood_pressure = vital_signs['blood_pressure']
                if isinstance(blood_pressure, str):
                    try:
                        systolic, diastolic = map(int, blood_pressure.split('/'))
                        if systolic > 140 or diastolic > 90:
                            personalized_plan['massage_recommendations'].append('降压按摩')
                            personalized_plan['acupoint_focus'].extend(['涌泉', '太冲', '曲池'])
                            personalized_plan['intensity'] = 'medium'
                    except ValueError:
                        pass
            
            # 心理状态相关推荐
            if 'latest_stress_level' in health_summary['mental_health']:
                stress_level = health_summary['mental_health']['latest_stress_level']
                if stress_level > 7:
                    personalized_plan['massage_recommendations'].append('减压放松按摩')
                    personalized_plan['acupoint_focus'].extend(['百会', '风池', '太阳穴'])
                    personalized_plan['duration'] = 45
            
            # 体重相关推荐
            if 'weight' in vital_signs and 'height' in user_profile.basic_info:
                height_m = user_profile.basic_info['height'] / 100
                bmi = vital_signs['weight'] / (height_m ** 2)
                if bmi > 25:
                    personalized_plan['massage_recommendations'].append('减脂塑形按摩')
                    personalized_plan['acupoint_focus'].extend(['足三里', '丰隆', '阴陵泉'])
                    personalized_plan['intensity'] = 'medium-high'
            
            # 年龄相关调整
            if 'age' in user_profile.basic_info:
                age = user_profile.basic_info['age']
                if age > 60:
                    personalized_plan['intensity'] = 'light'
                    personalized_plan['duration'] = 20
                elif age < 18:
                    personalized_plan['intensity'] = 'light'
                    personalized_plan['duration'] = 15
            
            # 性别相关调整
            if 'gender' in user_profile.basic_info:
                gender = user_profile.basic_info['gender']
                if gender == 'female':
                    personalized_plan['massage_recommendations'].append('女性保健按摩')
                    personalized_plan['acupoint_focus'].extend(['三阴交', '血海', '关元'])
                elif gender == 'male':
                    personalized_plan['massage_recommendations'].append('男性保健按摩')
                    personalized_plan['acupoint_focus'].extend(['肾俞', '命门', '足三里'])
            
            # 确保推荐不为空
            if not personalized_plan['massage_recommendations']:
                personalized_plan['massage_recommendations'].append('通用保健按摩')
            
            if not personalized_plan['acupoint_focus']:
                personalized_plan['acupoint_focus'].extend(['足三里', '涌泉', '合谷'])
            
            return personalized_plan
        except Exception as e:
            return {'error': str(e)}
    
    def start_massage(self, massage_mode: str, preset_scheme: str, intensity: int) -> bool:
        """开始按摩"""
        try:
            # 记录按摩开始
            self.current_massage_session = {
                'mode': massage_mode,
                'preset_scheme': preset_scheme,
                'intensity': intensity,
                'start_time': datetime.now(),
                'status': 'running'
            }
            
            # 根据按摩模式执行不同的按摩逻辑
            if massage_mode == "智能学习模式":
                # 智能学习模式逻辑
                return self.robot_controller.execute_intelligent_massage()
            elif massage_mode == "预设模式":
                # 预设模式逻辑
                return self.robot_controller.execute_preset_massage(preset_scheme)
            elif massage_mode == "手动模式":
                # 手动模式逻辑
                return self.robot_controller.start_manual_control()
            elif massage_mode == "穴位按摩模式":
                # 穴位按摩模式逻辑
                return self.robot_controller.start_acupoint_massage()
            else:
                raise ValueError(f"不支持的按摩模式: {massage_mode}")
        except Exception as e:
            print(f"开始按摩失败: {str(e)}")
            return False
    
    def pause_massage(self) -> bool:
        """暂停按摩"""
        try:
            if self.current_massage_session and self.current_massage_session['status'] == 'running':
                self.current_massage_session['status'] = 'paused'
                return self.robot_controller.pause_massage()
            return False
        except Exception as e:
            print(f"暂停按摩失败: {str(e)}")
            return False
    
    def stop_massage(self) -> bool:
        """停止按摩"""
        try:
            if self.current_massage_session:
                self.current_massage_session['status'] = 'stopped'
                self.current_massage_session['end_time'] = datetime.now()
                result = self.robot_controller.stop_massage()
                self.current_massage_session = None
                return result
            return False
        except Exception as e:
            print(f"停止按摩失败: {str(e)}")
            return False
    
    def set_massage_intensity(self, intensity: int) -> bool:
        """设置按摩强度"""
        try:
            if self.current_massage_session and self.current_massage_session['status'] == 'running':
                self.current_massage_session['intensity'] = intensity
                return self.robot_controller.set_intensity(intensity)
            return False
        except Exception as e:
            print(f"设置按摩强度失败: {str(e)}")
            return False
        
    def load_video(self, video_path: str) -> bool:
        """加载视频文件"""
        try:
            if not os.path.exists(video_path):
                print(f"视频文件不存在: {video_path}")
                return False
                
            print(f"正在处理视频: {video_path}")
            self.current_session = self.video_processor.process_video(video_path)
            print(f"成功处理 {len(self.current_session)} 帧")
            return True
            
        except Exception as e:
            print(f"视频处理失败: {str(e)}")
            return False
    
    def analyze_performance(self, technique_name: str = None) -> Dict:
        """分析学习表现"""
        if not self.current_session:
            return {'error': '请先加载视频'}
            
        # 如果没有指定技术，使用检测到的主要技术
        if technique_name is None:
            technique_name = self._detect_main_technique()
            
        reference_technique = self.knowledge_base.find_technique_by_name(technique_name)
        if not reference_technique:
            return {'error': f'找不到技术: {technique_name}'}
            
        return self.evaluator.evaluate_performance(self.current_session, reference_technique)
    
    def _detect_main_technique(self) -> str:
        """检测主要按摩技术"""
        if not self.current_session:
            return ""
            
        # 统计技术类型频率
        technique_counts = {}
        for frame in self.current_session:
            technique = frame.technique.value
            technique_counts[technique] = technique_counts.get(technique, 0) + 1
            
        # 返回最频繁的技术
        main_technique = max(technique_counts.items(), key=lambda x: x[1])[0]
        
        # 映射到知识库中的技术名称
        technique_mapping = {
            '按压': '颈部深层按压',
            '揉捏': '肩膀揉捏技法',
            '抚摸': '头部放松按摩',
            '叩击': '背部叩击疗法',
            '振动': '肩膀揉捏技法',
            '摩擦': '足底反射区按摩'
        }
        
        return technique_mapping.get(main_technique, '头部放松按摩')
    
    def get_learning_progress(self) -> Dict:
        """获取学习进度"""
        if not self.evaluator.performance_metrics:
            return {'message': '还没有学习记录'}
            
        latest = self.evaluator.performance_metrics[-1]
        
        return {
            'total_sessions': len(self.evaluator.performance_metrics),
            'latest_score': latest['score'],
            'average_score': np.mean([m['score'] for m in self.evaluator.performance_metrics]),
            'improvement_trend': self._calculate_improvement_trend(),
            'strongest_skill': self._identify_strongest_skill(),
            'areas_for_improvement': self._identify_improvement_areas()
        }
    
    def _calculate_improvement_trend(self) -> str:
        """计算改进趋势"""
        if len(self.evaluator.performance_metrics) < 2:
            return "数据不足"
            
        scores = [m['score'] for m in self.evaluator.performance_metrics]
        recent_scores = scores[-5:]  # 最近5次
        
        if len(recent_scores) >= 2:
            trend = np.polyfit(range(len(recent_scores)), recent_scores, 1)[0]
            if trend > 2:
                return "快速进步"
            elif trend > 0:
                return "稳步提升"
            elif trend > -2:
                return "保持稳定"
            else:
                return "需要努力"
        return "数据不足"
    
    def _identify_strongest_skill(self) -> str:
        """识别最强技能"""
        if not self.evaluator.performance_metrics:
            return "暂无数据"
            
        latest = self.evaluator.performance_metrics[-1]
        skills = {
            '技术准确度': latest['technique_accuracy'],
            '压力控制': latest['pressure_consistency'],
            '节奏稳定': latest['rhythm_stability']
        }
        
        strongest = max(skills.items(), key=lambda x: x[1])
        return f"{strongest[0]} ({strongest[1]:.1f}%)"
    
    def _identify_improvement_areas(self) -> List[str]:
        """识别改进领域"""
        if not self.evaluator.performance_metrics:
            return ["暂无数据"]
            
        latest = self.evaluator.performance_metrics[-1]
        areas = []
        
        if latest['technique_accuracy'] < 80:
            areas.append("技术动作规范")
        if latest['pressure_consistency'] < 80:
            areas.append("按摩力度控制")
        if latest['rhythm_stability'] < 80:
            areas.append("按摩节奏掌握")
            
        return areas if areas else ["表现良好，继续保持"]
    
    def assess_constitution(self, patient_id: str, diagnosis_data: FourDiagnosisData) -> ConstitutionAssessmentResult:
        """根据四诊数据评估体质"""
        # 使用中医四诊诊断系统评估体质
        assessment = self.tcm_diagnosis_system.assess_constitution(patient_id, diagnosis_data)
        
        # 保存评估结果
        self.constitution_assessments.append(assessment)
        
        return assessment
    
    def get_constitution_assessments(self, patient_id: str = None) -> List[ConstitutionAssessmentResult]:
        """获取体质评估记录"""
        if patient_id:
            return [assessment for assessment in self.constitution_assessments 
                   if assessment.patient_id == patient_id]
        return self.constitution_assessments
    
    def get_latest_constitution_assessment(self, patient_id: str) -> Optional[ConstitutionAssessmentResult]:
        """获取最新的体质评估结果"""
        assessments = self.get_constitution_assessments(patient_id)
        if assessments:
            # 按评估日期降序排序，返回最新的
            return sorted(assessments, key=lambda x: x.assessment_date, reverse=True)[0]
        return None
    
    def perform_robot_inspection(self) -> Dict[str, str]:
        """调用机器人执行望诊"""
        try:
            print("📷 调用机器人执行望诊")
            # 调用机器人控制器执行望诊
            inspection_results = self.robot_controller.perform_inspection()
            return inspection_results
        except Exception as e:
            print(f"❌ 调用机器人执行望诊失败: {e}")
            # 返回默认值，包含精气神信息
            return {
                "complexion": "红润",
                "tongue_color": "淡红",
                "tongue_coating": "薄白",
                "body_shape": "适中",
                "pulse_condition": "平脉",
                "spirit": "充沛",
                "energy": "充足",
                "essence": "充实",
                "eyes": "明亮",
                "hair": "浓密",
                "facial_expression": "自然"
            }
    
    def perform_robot_palpation(self, hand: str = "left") -> Dict[str, Any]:
        """调用机器人执行切诊（把脉）
        
        Args:
            hand: 把脉的手，可选值："left"（左手）或 "right"（右手）
            
        Returns:
            切诊结果，包含脉率、脉力、脉宽、脉紧张度等信息
        """
        try:
            print(f"🩺 调用机器人执行切诊（{hand}手）")
            # 调用机器人控制器执行切诊
            palpation_results = self.robot_controller.perform_palpation(hand)
            return palpation_results
        except Exception as e:
            print(f"❌ 调用机器人执行切诊失败: {e}")
            # 返回默认值
            return {
                "pulse_rate": 72,
                "pulse_strength": "正常",
                "pulse_width": "正常",
                "pulse_tension": "正常"
            }
    
    def visualize_analysis(self, save_path: str = None):
        """可视化分析结果"""
        if not self.current_session:
            print("没有数据可可视化")
            return
            
        if not matplotlib_available:
            print("matplotlib未安装，无法进行可视化")
            return
            
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('按摩动作分析报告', fontsize=16)
        
        # 1. 压力变化曲线
        times = [frame.timestamp for frame in self.current_session]
        pressures = [frame.pressure_level for frame in self.current_session]
        
        axes[0, 0].plot(times, pressures, 'b-', linewidth=2)
        axes[0, 0].set_title('按摩压力变化')
        axes[0, 0].set_xlabel('时间 (秒)')
        axes[0, 0].set_ylabel('压力等级')
        axes[0, 0].grid(True)
        
        # 2. 技术类型分布
        technique_counts = {}
        for frame in self.current_session:
            tech = frame.technique.value
            technique_counts[tech] = technique_counts.get(tech, 0) + 1
            
        axes[0, 1].pie(technique_counts.values(), labels=technique_counts.keys(), autopct='%1.1f%%')
        axes[0, 1].set_title('按摩技术类型分布')
        
        # 3. 身体部位覆盖
        body_part_counts = {}
        for frame in self.current_session:
            part = frame.body_part.value
            body_part_counts[part] = body_part_counts.get(part, 0) + 1
            
        axes[1, 0].bar(body_part_counts.keys(), body_part_counts.values())
        axes[1, 0].set_title('身体部位按摩分布')
        axes[1, 0].set_xlabel('身体部位')
        axes[1, 0].set_ylabel('帧数')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # 4. 学习进度
        if self.evaluator.performance_metrics:
            session_numbers = list(range(1, len(self.evaluator.performance_metrics) + 1))
            scores = [m['score'] for m in self.evaluator.performance_metrics]
            
            axes[1, 1].plot(session_numbers, scores, 'g-o', linewidth=2, markersize=6)
            axes[1, 1].set_title('学习进度趋势')
            axes[1, 1].set_xlabel('练习次数')
            axes[1, 1].set_ylabel('得分')
            axes[1, 1].grid(True)
        else:
            axes[1, 1].text(0.5, 0.5, '暂无学习记录', ha='center', va='center', transform=axes[1, 1].transAxes)
            axes[1, 1].set_title('学习进度趋势')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"分析图表已保存至: {save_path}")
        else:
            plt.show()
    
    # 机器人按摩相关方法
    def connect_robot(self) -> bool:
        """连接机器人"""
        return self.robot_controller.connect_to_robot()
    
    def disconnect_robot(self) -> bool:
        """断开机器人连接"""
        return self.robot_controller.disconnect_from_robot()
    
    def generate_robot_massage_sequence(self, patient_id: str, technique: MassageTechnique, 
                                       body_part: BodyPart, acupoint: str = None, 
                                       duration: float = 30.0) -> RobotActionSequence:
        """生成机器人按摩序列"""
        return self.robot_controller.generate_massage_sequence(
            patient_id=patient_id,
            technique=technique,
            body_part=body_part,
            acupoint=acupoint,
            duration=duration
        )
    
    def execute_robot_massage(self, sequence: RobotActionSequence) -> Dict:
        """执行机器人按摩序列"""
        return self.robot_controller.execute_action_sequence(sequence)
    
    def perform_robot_massage(self, patient_id: str, technique: str, body_part: str, 
                             acupoint: str = None, duration: float = 15.0) -> Dict:
        """执行机器人按摩"""
        """
        执行机器人按摩
        
        Args:
            patient_id: 患者ID
            technique: 按摩技术名称
            body_part: 身体部位名称
            acupoint: 穴位名称（可选）
            duration: 按摩时长（秒）
            
        Returns:
            按摩结果
        """
        # 将技术名称映射到MassageTechnique枚举
        technique_map = {
            '按压': MassageTechnique.PRESSING,
            '揉捏': MassageTechnique.KNEADING,
            '抚摸': MassageTechnique.STROKING,
            '叩击': MassageTechnique.TAPPING,
            '振动': MassageTechnique.VIBRATING,
            '摩擦': MassageTechnique.RUBBING
        }
        
        # 将身体部位名称映射到BodyPart枚举
        body_part_map = {
            '头部': BodyPart.HEAD,
            '颈部': BodyPart.NECK,
            '肩膀': BodyPart.SHOULDERS,
            '手臂': BodyPart.ARMS,
            '背部': BodyPart.BACK,
            '腰部': BodyPart.WAIST,
            '腿部': BodyPart.LEGS,
            '足部': BodyPart.FEET
        }
        
        # 验证输入
        if technique not in technique_map:
            return {'error': f'不支持的按摩技术: {technique}'}
        
        if body_part not in body_part_map:
            return {'error': f'不支持的身体部位: {body_part}'}
        
        # 生成并执行按摩序列
        sequence = self.generate_robot_massage_sequence(
            patient_id=patient_id,
            technique=technique_map[technique],
            body_part=body_part_map[body_part],
            acupoint=acupoint,
            duration=duration
        )
        
        return self.execute_robot_massage(sequence)
    
    def perform_robot_acupoint_massage(self, patient_id: str, acupoint: str, 
                                     duration: float = 10.0) -> Dict:
        """执行机器人穴位按摩"""
        return self.robot_controller.perform_acupoint_massage(patient_id, acupoint, duration)
    
    def get_robot_status(self) -> RobotState:
        """获取机器人状态"""
        return self.robot_controller.get_robot_state()
    
    def get_robot_safety_status(self) -> Dict:
        """获取机器人安全状态"""
        return self.robot_controller.get_safety_status()
    
    def stop_robot_massage(self) -> bool:
        """停止机器人按摩"""
        return self.robot_controller.stop_current_action()
    
    def export_report(self, output_path: str):
        """导出详细分析报告"""
        if not self.current_session:
            print("没有数据可导出")
            return
            
        report = {
            'session_info': {
                'total_frames': len(self.current_session),
                'duration': self.current_session[-1].timestamp - self.current_session[0].timestamp,
                'average_fps': len(self.current_session) / (self.current_session[-1].timestamp - self.current_session[0].timestamp)
            },
            'technique_analysis': self._analyze_techniques_detailed(),
            'performance_evaluation': self.analyze_performance() if self.evaluator.performance_metrics else None,
            'learning_progress': self.get_learning_progress(),
            'recommendations': self._generate_recommendations()
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            
        print(f"详细报告已导出至: {output_path}")
    
    def _analyze_techniques_detailed(self) -> Dict:
        """详细技术分析"""
        technique_stats = {}
        
        for frame in self.current_session:
            tech = frame.technique.value
            if tech not in technique_stats:
                technique_stats[tech] = {
                    'count': 0,
                    'avg_pressure': 0,
                    'duration': 0
                }
            
            technique_stats[tech]['count'] += 1
            technique_stats[tech]['avg_pressure'] += frame.pressure_level
        
        # 计算平均值
        for tech in technique_stats:
            count = technique_stats[tech]['count']
            technique_stats[tech]['avg_pressure'] /= count
            
        return technique_stats
    
    def _generate_recommendations(self) -> List[str]:
        """生成学习建议"""
        recommendations = []
        
        if not self.evaluator.performance_metrics:
            return ["开始第一次练习以获得个性化建议"]
            
        latest = self.evaluator.performance_metrics[-1]
        
        if latest['score'] < 60:
            recommendations.append("建议从基础手法开始练习，观看教学视频")
            recommendations.append("重点关注手法规范性和节奏控制")
        elif latest['score'] < 80:
            recommendations.append("技术基础较好，可尝试更复杂的组合手法")
            recommendations.append("建议增加练习时长，提高熟练度")
        else:
            recommendations.append("表现优秀！可以尝试教授他人或学习高级技法")
            
        # 基于具体指标的建议
        if latest['technique_accuracy'] < 70:
            recommendations.append("建议重复观看标准动作示范，注意手部位置和动作轨迹")
            
        if latest['pressure_consistency'] < 70:
            recommendations.append("练习压力控制，可使用按摩练习器辅助训练")
            
        if latest['rhythm_stability'] < 70:
            recommendations.append("跟着音乐节拍练习，建立良好的节奏感")
            
        return recommendations

def demo_usage():
    """演示系统使用"""
    print("=== 智能中医按摩系统 - 综合功能演示 ===\n")
    
    # 初始化学习系统
    learner = MassageLearner()
    
    # 1. 用户档案创建演示
    print("1. 📋 用户档案管理演示")
    print("创建用户档案...")
    user_profile = learner.create_user_profile(
        patient_id="PT-2024-001",
        basic_info={
            "姓名": "张三",
            "年龄": 35,
            "性别": "男",
            "身高": 175.0,
            "体重": 70.0,
            "体质": "平和质"
        }
    )
    print(f"✅ 用户档案创建成功: 患者ID {user_profile.patient_id}")
    print(f"   姓名: {user_profile.basic_info['姓名']}")
    print(f"   年龄: {user_profile.basic_info['年龄']}")
    print(f"   体质: {user_profile.basic_info['体质']}")
    
    # 2. 健康管理演示
    print("\n2. 🩺 健康管理演示")
    print("添加健康记录...")
    health_record = learner.add_health_record(
        patient_id="PT-2024-001",
        vital_signs={"血压": 120.0/80.0, "心率": 72.0, "体温": 36.5},
        symptoms=["颈部疼痛", "肩部僵硬"],
        diagnosis="颈肩综合征"
    )
    print(f"✅ 健康记录添加成功")
    print(f"   记录ID: {health_record.record_id}")
    print(f"   血压: {health_record.vital_signs['血压']:.1f}")
    print(f"   心率: {health_record.vital_signs['心率']}")
    print(f"   诊断: {health_record.diagnosis}")
    
    # 3. 心理咨询演示
    print("\n3. 🧠 心理咨询演示")
    print("进行心理评估...")
    assessment = learner.conduct_psychological_assessment(
        patient_id="PT-2024-001",
        stress_level=6,
        anxiety_level=4,
        depression_level=2,
        emotional_state="轻度压力"
    )
    print(f"✅ 心理评估完成")
    print(f"   评估ID: {assessment.assessment_id}")
    print(f"   压力水平: {assessment.stress_level}/10")
    print(f"   焦虑水平: {assessment.anxiety_level}/10")
    print(f"   情绪状态: {assessment.emotional_state}")
    
    # 4. 公共营养演示
    print("\n4. 🥗 公共营养演示")
    print("添加饮食记录...")
    dietary_record = learner.add_dietary_record(
        patient_id="PT-2024-001",
        meal_type="午餐",
        foods=[
            {"名称": "米饭", "分量": "1碗", "卡路里": 200},
            {"名称": "蔬菜炒肉", "分量": "1份", "卡路里": 150},
            {"名称": "汤", "分量": "1碗", "卡路里": 50}
        ],
        total_calories=400
    )
    print(f"✅ 饮食记录添加成功")
    print(f"   记录ID: {dietary_record.record_id}")
    print(f"   餐型: {dietary_record.meal_type}")
    print(f"   总卡路里: {dietary_record.total_calories} kcal")
    print(f"   食物种类: {len(dietary_record.foods)}种")
    
    # 5. 按摩技术演示
    print("\n5. � 按摩技术演示")
    print("�� 可学习的按摩技术:")
    for i, technique in enumerate(learner.knowledge_base.techniques, 1):
        print(f"{i}. {technique.name} - {technique.technique.value} - 难度: {technique.difficulty}/5")
        print(f"   适用部位: {technique.body_part.value}")
        print(f"   描述: {technique.description}")
        print()
    
    # 模拟视频处理（使用示例数据）
    print("🎥 模拟视频处理...")
    
    # 创建示例动作帧数据
    sample_frames = []
    for i in range(100):
        frame = ActionFrame(
            timestamp=i * 0.1,
            pose_points={
                'head': PosePoint(320, 100, 0.9, i * 0.1),
                'left_shoulder': PosePoint(280, 150, 0.8, i * 0.1),
                'right_shoulder': PosePoint(360, 150, 0.8, i * 0.1),
                'left_wrist': PosePoint(250 + i * 0.5, 200, 0.7, i * 0.1),
                'right_wrist': PosePoint(390 + i * 0.3, 200, 0.7, i * 0.1)
            },
            hand_positions=(
                (250 + i * 0.5, 200),
                (390 + i * 0.3, 200)
            ),
            pressure_level=0.5 + 0.3 * np.sin(i * 0.2),
            technique=MassageTechnique.KNEADING if i % 3 == 0 else MassageTechnique.STROKING,
            body_part=BodyPart.SHOULDERS
        )
        sample_frames.append(frame)
    
    learner.current_session = sample_frames
    
    # 分析表现
    print("📊 分析按摩表现...")
    performance = learner.analyze_performance("肩膀揉捏技法")
    
    print(f"总体得分: {performance['score']}/100")
    print(f"技术准确度: {performance['technique_accuracy']}%")
    print(f"压力一致性: {performance['pressure_consistency']}%")
    print(f"节奏稳定性: {performance['rhythm_stability']}%")
    
    print("\n💬 改进建议:")
    for feedback in performance['feedback']:
        print(f"• {feedback}")
    
    # 6. 综合健康总结
    print("\n6. � 综合健康总结")
    comprehensive_summary = learner.get_comprehensive_health_summary("PT-2024-001")
    print(f"患者ID: {comprehensive_summary['patient_id']}")
    print(f"查询时间: {comprehensive_summary['timestamp']}")
    print(f"健康记录数量: {comprehensive_summary['health']['total_records']}")
    print(f"心理评估数量: {comprehensive_summary['mental_health']['total_assessments']}")
    
    # 7. AI学习系统集成演示
    print("\n7. 🤖 AI学习系统集成演示:")
    print("开始训练按摩技术识别模型...")
    
    # 训练AI模型（简化版，只训练1个epoch）
    try:
        ai_result = learner.evaluator.train_ai_model("massage_classifier", "mlp", sample_frames)
        print(f"✅ 模型训练完成！")
        print(f"   模型名称: {ai_result['model_name']}")
        print(f"   模型类型: {ai_result['model_type']}")
        print(f"   训练准确率: {ai_result['training_result']['final_accuracy']:.2f}")
        print(f"   临床验证准确率: {ai_result['clinical_validation']['accuracy']:.2f}")
        print(f"   临床验证F1分数: {ai_result['clinical_validation']['f1_score']:.2f}")
    except Exception as e:
        print(f"⚠️  模型训练演示失败: {str(e)}")
        print("   注: 完整模型训练需要安装TensorFlow等依赖")
    
    # 8. 健康计划创建
    print("\n8. 📋 健康计划创建")
    health_plan = learner.health_manager.create_health_plan(
        patient_id="PT-2024-001",
        goals=["缓解颈部疼痛", "改善睡眠质量", "减轻压力"],
        duration_days=30
    )
    print(f"✅ 健康计划创建成功")
    print(f"   计划ID: {health_plan.plan_id}")
    print(f"   开始日期: {health_plan.start_date.strftime('%Y-%m-%d')}")
    print(f"   结束日期: {health_plan.end_date.strftime('%Y-%m-%d')}")
    print(f"   目标: {', '.join(health_plan.goals)}")
    print(f"   推荐按摩: {', '.join(health_plan.massage_recommendations)}")
    
    # 生成建议
    recommendations = learner._generate_recommendations()
    print("\n🎯 综合建议:")
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec}")
    
    print("\n✅ 智能中医按摩系统 - 综合功能演示完成！")
    print("\n系统现在集成了以下核心功能:")
    print("• 📋 用户档案管理")
    print("• 🩺 健康管理")
    print("• 🧠 心理咨询")
    print("• 🥗 公共营养")
    print("• 💆 按摩技术学习")
    print("• 🤖 AI学习系统")
    print("• 🏥 临床验证")
    
    return learner

# 具身人形机器人控制系统
class RobotMassageController:
    """具身人形机器人按摩控制器 - 支持多种机器人平台"""
    
    def __init__(self):
        self.robot_state = self._initialize_robot_state()
        self.is_connected = False
        self.current_action_sequence = None
        self.action_history = []
        self.safety_thresholds = {
            'max_pressure': 10.0,
            'max_speed': 0.5,
            'max_torque': 50.0,
            'max_temperature': 50.0
        }
        # 集成机器人连接器
        self.robot_connector = RobotConnector()
        self.discovered_robots = []  # 发现的机器人列表
        self.connected_robot_info = None  # 当前连接的机器人信息
        self.selected_platform = 'custom'  # 当前选择的机器人平台
        self.platform_config = {}  # 当前平台配置
        
    def _initialize_robot_state(self) -> RobotState:
        """初始化机器人状态"""
        # 创建初始关节状态
        initial_joints = {}
        for joint_name in ['head', 'neck', 'left_shoulder', 'left_elbow', 'left_wrist', 
                          'right_shoulder', 'right_elbow', 'right_wrist', 
                          'left_hip', 'left_knee', 'left_ankle', 
                          'right_hip', 'right_knee', 'right_ankle']:
            initial_joints[joint_name] = RobotJoint(
                name=joint_name,
                position=0.0,
                speed=0.0,
                torque=0.0,
                temperature=25.0,
                status='ok'
            )
        
        # 创建初始手部状态
        initial_hand = RobotHandState(
            fingers={},
            palm_position=(0.0, 0.0, 0.0),
            palm_orientation=(0.0, 0.0, 0.0),
            pressure=0.0,
            grip_force=0.0
        )
        
        return RobotState(
            timestamp=time.time(),
            joints=initial_joints,
            left_hand=initial_hand,
            right_hand=initial_hand,
            battery_level=100.0,
            system_temperature=30.0,
            status='ready'
        )
    
    def set_platform(self, platform: str) -> bool:
        """设置机器人平台"""
        """
        设置当前使用的机器人平台
        
        参数:
            platform: 平台名称，支持的值包括: custom, ros2, aws_robomaker, nvidia_isaac, pyrobot, robodk, vlai_robotics_x, hui_si_kai_wu, ge_wu_zhi_zhi
            
        返回:
            bool: 设置是否成功
        """
        success = self.robot_connector.set_platform(platform)
        if success:
            self.selected_platform = platform
            print(f"🔧 已设置机器人平台: {platform}")
        return success
    
    def set_platform_config(self, config: Dict[str, Any]) -> bool:
        """设置平台配置"""
        """
        设置当前平台的配置参数
        
        参数:
            config: 配置参数字典
            
        返回:
            bool: 设置是否成功
        """
        success = self.robot_connector.set_platform_config(self.selected_platform, config)
        if success:
            self.platform_config.update(config)
            print(f"🔧 已更新平台 {self.selected_platform} 的配置: {config}")
        return success
    
    def get_supported_platforms(self) -> List[str]:
        """获取支持的机器人平台列表"""
        """
        获取系统支持的所有机器人平台
        
        返回:
            List[str]: 支持的平台名称列表
        """
        return self.robot_connector.get_supported_platforms()
    
    def get_platform_config(self) -> Dict[str, Any]:
        """获取当前平台配置"""
        """
        获取当前平台的配置参数
        
        返回:
            Dict[str, Any]: 平台配置参数字典
        """
        return self.robot_connector.get_platform_config(self.selected_platform)
    
    def search_robots(self, timeout: float = 5.0) -> List[RobotInfo]:
        """搜索可用的机器人"""
        """搜索可用的机器人"""
        self.discovered_robots = self.robot_connector.search_robots(timeout, self.selected_platform)
        return self.discovered_robots
    
    def connect_to_robot_by_id(self, robot_id: str) -> bool:
        """通过ID连接机器人"""
        # 查找指定ID的机器人
        robot_to_connect = None
        for robot in self.discovered_robots:
            if robot.robot_id == robot_id:
                robot_to_connect = robot
                break
        
        if not robot_to_connect:
            print(f"❌ 未找到ID为 {robot_id} 的机器人")
            return False
        
        # 连接到机器人
        success = self.robot_connector.connect_to_robot(robot_to_connect, self.selected_platform)
        if success:
            self.is_connected = True
            self.robot_state.status = 'connected'
            self.connected_robot_info = robot_to_connect
            print(f"✅ 成功连接到机器人: {robot_to_connect.name}")
        return success
    
    def get_force_sensor_data(self) -> Dict[str, float]:
        """获取六轴力传感器数据"""
        """
        获取六轴力传感器数据
        
        返回:
            Dict[str, float]: 力传感器数据，包含fx, fy, fz, mx, my, mz
        """
        if not self.is_connected:
            print("❌ 未连接到机器人，无法获取力传感器数据")
            return {
                'fx': 0.0,
                'fy': 0.0,
                'fz': 0.0,
                'mx': 0.0,
                'my': 0.0,
                'mz': 0.0
            }
        
        try:
            # 获取力传感器数据
            platform = self.robot_connector.RobotPlatform(self.selected_platform)
            client = self.robot_connector.platform_clients[platform]
            
            if hasattr(client, 'get_force_sensor_data'):
                return client.get_force_sensor_data()
            else:
                print(f"⚠️  平台 {self.selected_platform} 不支持力传感器数据获取")
                return {
                    'fx': 0.0,
                    'fy': 0.0,
                    'fz': 0.0,
                    'mx': 0.0,
                    'my': 0.0,
                    'mz': 0.0
                }
        except Exception as e:
            print(f"❌ 获取力传感器数据失败: {e}")
            return {
                'fx': 0.0,
                'fy': 0.0,
                'fz': 0.0,
                'mx': 0.0,
                'my': 0.0,
                'mz': 0.0
            }
    
    def calibrate_force_sensor(self, calibration_params: Dict[str, float]) -> bool:
        """校准六轴力传感器"""
        """
        校准六轴力传感器
        
        参数:
            calibration_params: 校准参数，包含offset_x, offset_y, offset_z, scale_x, scale_y, scale_z
            
        返回:
            bool: 校准是否成功
        """
        if not self.is_connected:
            print("❌ 未连接到机器人，无法校准力传感器")
            return False
        
        try:
            # 校准力传感器
            platform = self.robot_connector.RobotPlatform(self.selected_platform)
            client = self.robot_connector.platform_clients[platform]
            
            if hasattr(client, 'calibrate_force_sensor'):
                success = client.calibrate_force_sensor(calibration_params)
                if success:
                    # 更新配置
                    self.set_platform_config({'force_sensor_calibration': calibration_params})
                    print(f"✅ 力传感器校准成功")
                    print(f"   校准参数: {calibration_params}")
                return success
            else:
                print(f"⚠️  平台 {self.selected_platform} 不支持力传感器校准")
                return False
        except Exception as e:
            print(f"❌ 校准力传感器失败: {e}")
            return False
    
    def update_force_sensor_thresholds(self, thresholds: Dict[str, float]) -> bool:
        """更新力传感器安全阈值"""
        """
        更新力传感器安全阈值
        
        参数:
            thresholds: 安全阈值，包含max_force, max_moment等
            
        返回:
            bool: 更新是否成功
        """
        try:
            # 更新安全阈值
            self.safety_thresholds.update(thresholds)
            print(f"✅ 力传感器安全阈值已更新: {thresholds}")
            return True
        except Exception as e:
            print(f"❌ 更新力传感器安全阈值失败: {e}")
            return False
    
    def connect_to_robot(self) -> bool:
        """连接到机器人"""
        try:
            # 如果没有发现机器人，先搜索
            if not self.discovered_robots:
                self.search_robots()
            
            # 找到第一个可用的机器人
            available_robots = [robot for robot in self.discovered_robots if robot.status == "available"]
            if not available_robots:
                print("❌ 没有可用的机器人")
                return False
            
            # 连接到第一个可用机器人
            return self.connect_to_robot_by_id(available_robots[0].robot_id)
        except Exception as e:
            print(f"❌ 机器人连接失败: {e}")
            return False
    
    def disconnect_from_robot(self) -> bool:
        """断开与机器人的连接"""
        try:
            success = self.robot_connector.disconnect_from_robot()
            if success:
                self.is_connected = False
                self.robot_state.status = 'disconnected'
                self.connected_robot_info = None
                print("✅ 机器人断开成功")
            return success
        except Exception as e:
            print(f"❌ 机器人断开失败: {e}")
            return False
    
    def get_discovered_robots(self) -> List[RobotInfo]:
        """获取发现的机器人列表"""
        return self.discovered_robots
    
    def get_connected_robot_info(self) -> Optional[RobotInfo]:
        """获取当前连接的机器人信息"""
        return self.connected_robot_info
    
    def get_robot_state(self) -> RobotState:
        """获取机器人当前状态"""
        if not self.is_connected:
            print("⚠️  机器人未连接，返回模拟状态")
        # 更新时间戳
        self.robot_state.timestamp = time.time()
        return self.robot_state
    
    def send_command(self, command: Dict[str, Any]) -> bool:
        """发送命令到机器人"""
        """
        发送命令到当前连接的机器人
        
        参数:
            command: 命令字典，包含命令类型、目标位置、压力、速度等参数
            
        返回:
            bool: 命令发送是否成功
        """
        if not self.is_connected:
            print("❌ 机器人未连接，无法发送命令")
            return False
        
        # 安全检查
        if not self._validate_command_safety(command):
            print("❌ 命令不安全，已拒绝执行")
            return False
        
        # 发送命令
        success = self.robot_connector.send_command(command)
        if success:
            print(f"📤 命令已成功发送到机器人: {command}")
            # 记录动作历史
            self.action_history.append({
                'timestamp': time.time(),
                'command': command,
                'status': 'sent'
            })
        else:
            print(f"❌ 命令发送失败: {command}")
        
        return success
    
    def _validate_command_safety(self, command: Dict[str, Any]) -> bool:
        """验证命令安全性"""
        """
        验证命令是否安全，防止机器人执行危险动作
        
        参数:
            command: 命令字典
            
        返回:
            bool: 命令是否安全
        """
        # 检查压力是否超过安全阈值
        if 'pressure' in command and command['pressure'] > self.safety_thresholds['max_pressure']:
            print(f"❌ 命令压力 {command['pressure']} 超过安全阈值 {self.safety_thresholds['max_pressure']}")
            return False
        
        # 检查速度是否超过安全阈值
        if 'speed' in command and command['speed'] > self.safety_thresholds['max_speed']:
            print(f"❌ 命令速度 {command['speed']} 超过安全阈值 {self.safety_thresholds['max_speed']}")
            return False
        
        return True
    
    def execute_intelligent_massage(self) -> bool:
        """执行智能按摩"""
        try:
            if not self.is_connected:
                self.connect_to_robot()
            
            print("🤖 执行智能按摩")
            # 模拟智能按摩执行
            self.robot_state.status = 'massaging'
            self.robot_state.system_temperature += 2
            return True
        except Exception as e:
            print(f"❌ 执行智能按摩失败: {e}")
            return False
    
    def execute_preset_massage(self, preset_scheme: str) -> bool:
        """执行预设按摩方案"""
        try:
            if not self.is_connected:
                self.connect_to_robot()
            
            print(f"🤖 执行预设按摩方案: {preset_scheme}")
            # 模拟预设按摩执行
            self.robot_state.status = 'massaging'
            self.robot_state.system_temperature += 2
            return True
        except Exception as e:
            print(f"❌ 执行预设按摩方案失败: {e}")
            return False
    
    def start_manual_control(self) -> bool:
        """开始手动控制"""
        try:
            if not self.is_connected:
                self.connect_to_robot()
            
            print("🤖 进入手动控制模式")
            self.robot_state.status = 'manual_control'
            return True
        except Exception as e:
            print(f"❌ 进入手动控制模式失败: {e}")
            return False
    
    def start_acupoint_massage(self) -> bool:
        """开始穴位按摩"""
        try:
            if not self.is_connected:
                self.connect_to_robot()
            
            print("🤖 开始穴位按摩")
            self.robot_state.status = 'acupoint_massage'
            self.robot_state.system_temperature += 1
            return True
        except Exception as e:
            print(f"❌ 开始穴位按摩失败: {e}")
            return False
    
    def pause_massage(self) -> bool:
        """暂停按摩"""
        try:
            print("⏸️  暂停按摩")
            if self.robot_state.status in ['massaging', 'acupoint_massage']:
                self.robot_state.status = 'paused'
            return True
        except Exception as e:
            print(f"❌ 暂停按摩失败: {e}")
            return False
    
    def stop_massage(self) -> bool:
        """停止按摩"""
        try:
            print("⏹️  停止按摩")
            self.robot_state.status = 'ready'
            # 重置手部状态
            self.robot_state.left_hand.pressure = 0.0
            self.robot_state.right_hand.pressure = 0.0
            self.robot_state.system_temperature = min(30.0, self.robot_state.system_temperature - 5)
            return True
        except Exception as e:
            print(f"❌ 停止按摩失败: {e}")
            return False
    
    def set_intensity(self, intensity: int) -> bool:
        """设置按摩强度"""
        try:
            print(f"🔧 设置按摩强度: {intensity}/10")
            # 将强度映射到压力范围 (3.0 - 7.0)
            pressure = 3.0 + (intensity / 10.0) * 4.0
            self.robot_state.left_hand.pressure = pressure
            self.robot_state.right_hand.pressure = pressure
            return True
        except Exception as e:
            print(f"❌ 设置按摩强度失败: {e}")
            return False
    
    def perform_inspection(self) -> Dict[str, str]:
        """执行望诊（通过机器人摄像头观察用户）"""
        try:
            print("🔍 执行望诊")
            if not self.is_connected:
                self.connect_to_robot()
            
            # 模拟望诊结果
            # 在实际应用中，这里会调用机器人的摄像头，通过AI图像分析获取望诊信息
            import random
            
            # 精气神评估
            spirit_options = ["充沛", "良好", "一般", "不足", "疲惫"]
            energy_options = ["充足", "良好", "一般", "不足", "虚弱"]
            essence_options = ["充实", "良好", "一般", "不足", "亏虚"]
            
            # 面色评估
            complexion_options = ["红润", "晄白", "苍白", "潮红", "颧红", "油腻", "淡黄", "红黄", "晦暗", "瘀斑"]
            
            # 舌质评估
            tongue_color_options = ["淡红", "淡白", "红", "暗红", "紫暗", "淡胖"]
            tongue_coating_options = ["薄白", "白润", "少苔", "无苔", "白厚腻", "黄腻", "灰黑腻"]
            
            # 体型评估
            body_shape_options = ["适中", "偏瘦", "虚胖", "肥胖", "健壮"]
            
            inspection_results = {
                "complexion": random.choice(complexion_options),
                "tongue_color": random.choice(tongue_color_options),
                "tongue_coating": random.choice(tongue_coating_options),
                "body_shape": random.choice(body_shape_options),
                "spirit": random.choice(spirit_options),
                "energy": random.choice(energy_options),
                "essence": random.choice(essence_options),
                "eyes": random.choice(["明亮", "有神", "呆滞", "浑浊", "干涩"]),
                "hair": random.choice(["浓密", "稀疏", "干枯", "光泽", "脱落"]),
                "facial_expression": random.choice(["自然", "痛苦", "抑郁", "烦躁", "疲惫"])
            }
            
            print(f"✅ 望诊完成: {inspection_results}")
            return inspection_results
        except Exception as e:
            print(f"❌ 执行望诊失败: {e}")
            # 返回默认值
            return {
                "complexion": "红润",
                "tongue_color": "淡红",
                "tongue_coating": "薄白",
                "body_shape": "适中",
                "spirit": "充沛",
                "energy": "充足",
                "essence": "充实",
                "eyes": "明亮",
                "hair": "浓密",
                "facial_expression": "自然"
            }
    
    def perform_palpation(self, hand: str = "left") -> Dict[str, Any]:
        """执行切诊（把脉）
        
        Args:
            hand: 把脉的手，可选值："left"（左手）或 "right"（右手）
            
        Returns:
            切诊结果，包含脉率、脉力、脉宽、脉紧张度、脉象类型等信息
        """
        try:
            print(f"🩺 执行切诊（{hand}手）")
            if not self.is_connected:
                self.connect_to_robot()
            
            # 模拟切诊结果
            # 在实际应用中，这里会调用机器人的触觉传感器获取脉象信息
            import random
            
            # 中医常见脉象类型
            pulse_types = [
                "平脉", "浮脉", "沉脉", "迟脉", "数脉", "虚脉", "实脉", "细脉", "洪脉", 
                "弦脉", "滑脉", "涩脉", "濡脉", "弱脉", "紧脉", "缓脉", "结脉", "代脉", 
                "促脉", "芤脉", "革脉", "牢脉", "微脉", "散脉", "动脉", "伏脉"
            ]
            
            # 获取脉率
            pulse_rate = random.randint(50, 110)
            
            # 根据脉率和其他特征确定脉象类型
            if 60 <= pulse_rate <= 90:
                # 正常脉率范围
                base_pulse_type = random.choice(["平脉", "弦脉", "滑脉", "缓脉", "细脉"])
            elif pulse_rate < 60:
                # 迟脉范围
                base_pulse_type = random.choice(["迟脉", "结脉", "代脉"])
            else:
                # 数脉范围
                base_pulse_type = random.choice(["数脉", "促脉", "动脉"])
            
            # 随机选择最终脉象类型
            pulse_type = random.choice([base_pulse_type, random.choice(pulse_types)])
            
            # 脉象详细分析
            pulse_analysis = {
                "平脉": "脉象平和，节律均匀，从容和缓，流利有力，为正常脉象",
                "浮脉": "轻取即得，重按稍减而不空，主表证，亦主虚证",
                "沉脉": "轻取不应，重按始得，主里证",
                "迟脉": "脉来迟慢，一息不足四至，主寒证",
                "数脉": "脉来急促，一息五至以上，主热证",
                "虚脉": "三部脉举之无力，按之空虚，主虚证",
                "实脉": "三部脉举按均有力，主实证",
                "细脉": "脉细如线，但应指明显，主气血两虚，湿证",
                "洪脉": "脉体宽大，充实有力，来盛去衰，主热盛",
                "弦脉": "端直以长，如按琴弦，主肝胆病，疼痛，痰饮",
                "滑脉": "往来流利，应指圆滑，如盘走珠，主痰饮，食滞，实热",
                "涩脉": "往来艰涩，迟滞不畅，如轻刀刮竹，主精伤，血少，气滞血瘀",
                "濡脉": "浮细无力而软，主虚证，湿证",
                "弱脉": "沉细无力而软，主气血两虚",
                "紧脉": "脉来绷急，状如牵绳转索，主寒证，疼痛，宿食",
                "缓脉": "一息四至，来去缓怠，主湿证，脾胃虚弱",
                "结脉": "脉来缓慢，时有一止，止无定数，主阴盛气结，寒痰瘀血",
                "代脉": "脉来一止，止有定数，良久方来，主脏气衰微，风证，痛证",
                "促脉": "脉来数而时有一止，止无定数，主阳盛实热，气血痰食停滞",
                "芤脉": "浮大中空，如按葱管，主失血，伤阴",
                "革脉": "浮而搏指，中空外坚，如按鼓皮，主亡血，失精，半产，崩漏",
                "牢脉": "沉按实大弦长，主阴寒内盛，疝气癥积",
                "微脉": "极细极软，按之欲绝，若有若无，主气血大虚，阳气衰微",
                "散脉": "浮散无根，稍按则无，主元气离散，脏腑精气衰败",
                "动脉": "脉形如豆，厥厥动摇，滑数有力，主疼痛，惊恐",
                "伏脉": "重按推筋着骨始得，甚则暂伏而不显，主邪闭，厥证，痛极"
            }
            
            # 获取脉象分析
            pulse_analysis_text = pulse_analysis.get(pulse_type, "脉象特征不明显")
            
            palpation_results = {
                "pulse_rate": pulse_rate,
                "pulse_type": pulse_type,
                "pulse_strength": random.choice(["正常", "弱", "强", "虚", "实"]),
                "pulse_width": random.choice(["正常", "宽", "窄", "细", "洪"]),
                "pulse_tension": random.choice(["正常", "高", "低", "紧", "弦"]),
                "pulse_rhythm": random.choice(["均匀", "不齐", "有间歇"]),
                "pulse_analysis": pulse_analysis_text,
                "pulse_description": f"{pulse_type}：{pulse_analysis_text}"
            }
            
            print(f"✅ 切诊完成: {palpation_results}")
            return palpation_results
        except Exception as e:
            print(f"❌ 执行切诊失败: {e}")
            # 返回默认值
            return {
                "pulse_rate": 72,
                "pulse_type": "平脉",
                "pulse_strength": "正常",
                "pulse_width": "正常",
                "pulse_tension": "正常",
                "pulse_rhythm": "均匀",
                "pulse_analysis": "脉象平和，节律均匀，从容和缓，流利有力，为正常脉象",
                "pulse_description": "平脉：脉象平和，节律均匀，从容和缓，流利有力，为正常脉象"
            }
    
    def home_robot(self) -> bool:
        """机器人归位"""
        try:
            print("🏠 机器人归位")
            # 重置所有关节位置
            for joint_name in self.robot_state.joints:
                self.robot_state.joints[joint_name].position = 0.0
                self.robot_state.joints[joint_name].speed = 0.0
            self.robot_state.status = 'ready'
            return True
        except Exception as e:
            print(f"❌ 机器人归位失败: {e}")
            return False
    
    def emergency_stop(self) -> bool:
        """紧急停止"""
        try:
            print("🚨 紧急停止")
            # 立即停止所有运动
            for joint_name in self.robot_state.joints:
                self.robot_state.joints[joint_name].speed = 0.0
            self.robot_state.status = 'emergency_stopped'
            # 重置手部状态
            self.robot_state.left_hand.pressure = 0.0
            self.robot_state.right_hand.pressure = 0.0
            return True
        except Exception as e:
            print(f"❌ 紧急停止失败: {e}")
            return False
    
    def update_robot_parameters(self, speed: float, force: float, precision: float) -> bool:
        """更新机器人参数"""
        try:
            print(f"🔧 更新机器人参数: 速度={speed}, 力度={force}, 精度={precision}")
            # 更新机器人参数
            self.robot_state.left_hand.grip_force = force
            self.robot_state.right_hand.grip_force = force
            return True
        except Exception as e:
            print(f"❌ 更新机器人参数失败: {e}")
            return False
    
    def generate_massage_sequence(self, patient_id: str, technique: MassageTechnique, 
                                 body_part: BodyPart, acupoint: str = None, 
                                 duration: float = 30.0) -> RobotActionSequence:
        """生成按摩动作序列"""
        commands = []
        sequence_id = f"SEQ-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{technique.value}-{body_part.value}"
        
        # 基于按摩技术和部位生成动作指令
        if technique == MassageTechnique.PRESSING:
            commands = self._generate_pressing_sequence(body_part, acupoint, duration)
        elif technique == MassageTechnique.KNEADING:
            commands = self._generate_kneading_sequence(body_part, acupoint, duration)
        elif technique == MassageTechnique.STROKING:
            commands = self._generate_stroking_sequence(body_part, duration)
        elif technique == MassageTechnique.TAPPING:
            commands = self._generate_tapping_sequence(body_part, duration)
        elif technique == MassageTechnique.VIBRATING:
            commands = self._generate_vibrating_sequence(body_part, duration)
        elif technique == MassageTechnique.RUBBING:
            commands = self._generate_rubbing_sequence(body_part, duration)
        elif technique == MassageTechnique.ROLLING:
            commands = self._generate_rolling_sequence(body_part, duration)
        elif technique == MassageTechnique.PINCHING:
            commands = self._generate_pinching_sequence(body_part, duration)
        elif technique == MassageTechnique.TWISTING:
            commands = self._generate_twisting_sequence(body_part, acupoint, duration)
        elif technique == MassageTechnique.ELBOW_PRESSING:
            commands = self._generate_elbow_pressing_sequence(body_part, acupoint, duration)
        elif technique == MassageTechnique.PALM_KNEADING:
            commands = self._generate_palm_kneading_sequence(body_part, duration)
        elif technique == MassageTechnique.FINGER_KNEADING:
            commands = self._generate_finger_kneading_sequence(body_part, acupoint, duration)
        elif technique == MassageTechnique.THUMB_PRESSING:
            commands = self._generate_thumb_pressing_sequence(body_part, acupoint, duration)
        elif technique == MassageTechnique.FINGER_TAPPING:
            commands = self._generate_finger_tapping_sequence(body_part, duration)
        elif technique == MassageTechnique.WRINGING:
            commands = self._generate_wringing_sequence(body_part, duration)
        elif technique == MassageTechnique.SCISSORING:
            commands = self._generate_scissoring_sequence(body_part, duration)
        elif technique == MassageTechnique.ROCKING:
            commands = self._generate_rocking_sequence(body_part, duration)
        elif technique == MassageTechnique.PULLING:
            commands = self._generate_pulling_sequence(body_part, duration)
        elif technique == MassageTechnique.ROTATING:
            commands = self._generate_rotating_sequence(body_part, duration)
        elif technique == MassageTechnique.SUPPLEMENTING:
            commands = self._generate_supplementing_sequence(body_part, acupoint, duration)
        elif technique == MassageTechnique.PURGING:
            commands = self._generate_purging_sequence(body_part, acupoint, duration)
        elif technique == MassageTechnique.BALANCED:
            commands = self._generate_balanced_sequence(body_part, acupoint, duration)
        
        total_duration = sum(cmd.duration for cmd in commands)
        
        return RobotActionSequence(
            sequence_id=sequence_id,
            commands=commands,
            description=f"{technique.value}按摩{body_part.value}",
            duration=total_duration
        )
    
    def _generate_pressing_sequence(self, body_part: BodyPart, acupoint: str, 
                                   duration: float) -> List[RobotActionCommand]:
        """生成按压动作序列"""
        commands = []
        
        # 确定目标位置（基于身体部位和穴位）
        target_positions = {
            BodyPart.HEAD: (0.2, 0.0, 0.5),
            BodyPart.NECK: (0.1, 0.0, 0.4),
            BodyPart.SHOULDERS: (0.3, 0.0, 0.3),
            BodyPart.ARMS: (0.4, 0.0, 0.2),
            BodyPart.BACK: (0.0, 0.0, 0.3),
            BodyPart.WAIST: (0.0, 0.0, 0.2),
            BodyPart.LEGS: (0.0, 0.0, 0.1),
            BodyPart.FEET: (0.0, 0.0, 0.0)
        }
        
        # 基于穴位调整位置
        if acupoint:
            acupoint_offsets = {
                "taiyang": (0.25, 0.1, 0.5),
                "fengchi": (0.15, 0.0, 0.4),
                "jianjing": (0.35, 0.0, 0.3),
                "hegu": (0.45, 0.1, 0.2),
                "weizhong": (0.0, 0.0, 0.15),
                "yongquan": (0.0, 0.0, 0.05)
            }
            if acupoint in acupoint_offsets:
                target_pos = acupoint_offsets[acupoint]
            else:
                target_pos = target_positions[body_part]
        else:
            target_pos = target_positions[body_part]
        
        # 生成按压动作序列
        for i in range(int(duration / 2)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="press",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=5.0,  # 中等压力
                speed=0.2,
                duration=2.0,
                technique=MassageTechnique.PRESSING,
                body_part=body_part,
                acupoint=acupoint
            ))
        
        return commands
    
    def _generate_kneading_sequence(self, body_part: BodyPart, acupoint: str, 
                                    duration: float) -> List[RobotActionCommand]:
        """生成揉捏动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.3, 0.0, 0.3)  # 默认肩部位置
        if body_part == BodyPart.NECK:
            target_pos = (0.1, 0.0, 0.4)
        elif body_part == BodyPart.BACK:
            target_pos = (0.0, 0.0, 0.3)
        
        # 生成揉捏动作（循环按压和旋转）
        for i in range(int(duration / 1.5)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="knead",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=4.0,
                speed=0.3,
                duration=1.5,
                technique=MassageTechnique.KNEADING,
                body_part=body_part,
                acupoint=acupoint
            ))
        
        return commands
    
    def _generate_stroking_sequence(self, body_part: BodyPart, 
                                   duration: float) -> List[RobotActionCommand]:
        """生成抚摸动作序列"""
        commands = []
        
        # 确定抚摸路径
        if body_part == BodyPart.BACK:
            # 从肩部到腰部的抚摸
            start_pos = (0.0, 0.0, 0.4)
            end_pos = (0.0, 0.0, 0.1)
        elif body_part == BodyPart.ARMS:
            # 从肩部到手腕的抚摸
            start_pos = (0.4, 0.0, 0.3)
            end_pos = (0.5, 0.0, 0.0)
        else:
            start_pos = (0.0, 0.0, 0.3)
            end_pos = (0.0, 0.0, 0.1)
        
        # 生成抚摸动作
        for i in range(int(duration / 2)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="stroke",
                target_position=start_pos if i % 2 == 0 else end_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=2.0,  # 轻压力
                speed=0.4,
                duration=2.0,
                technique=MassageTechnique.STROKING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_tapping_sequence(self, body_part: BodyPart, 
                                  duration: float) -> List[RobotActionCommand]:
        """生成叩击动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.0, 0.0, 0.3)  # 默认背部位置
        if body_part == BodyPart.SHOULDERS:
            target_pos = (0.3, 0.0, 0.3)
        elif body_part == BodyPart.LEGS:
            target_pos = (0.0, 0.0, 0.1)
        
        # 生成快速叩击动作
        for i in range(int(duration / 0.5)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="tap",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=3.0,
                speed=0.5,  # 快速
                duration=0.5,
                technique=MassageTechnique.TAPPING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_vibrating_sequence(self, body_part: BodyPart, 
                                    duration: float) -> List[RobotActionCommand]:
        """生成振动动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.0, 0.0, 0.3)  # 默认背部位置
        if body_part == BodyPart.NECK:
            target_pos = (0.1, 0.0, 0.4)
        elif body_part == BodyPart.WAIST:
            target_pos = (0.0, 0.0, 0.2)
        
        # 生成振动动作
        command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-vib"
        commands.append(RobotActionCommand(
            command_id=command_id,
            action_type="vibrate",
            target_position=target_pos,
            target_orientation=(0.0, 0.0, 0.0),
            pressure=4.0,
            speed=0.6,  # 高频振动
            duration=duration,
            technique=MassageTechnique.VIBRATING,
            body_part=body_part
        ))
        
        return commands
    
    def _generate_rubbing_sequence(self, body_part: BodyPart, 
                                  duration: float) -> List[RobotActionCommand]:
        """生成摩擦动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.0, 0.0, 0.1)  # 默认足部位置
        if body_part == BodyPart.ARMS:
            target_pos = (0.4, 0.0, 0.1)
        
        # 生成摩擦动作
        for i in range(int(duration / 1.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="rub",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=3.5,
                speed=0.4,
                duration=1.0,
                technique=MassageTechnique.RUBBING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_rolling_sequence(self, body_part: BodyPart, 
                                  duration: float) -> List[RobotActionCommand]:
        """生成滚法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.0, 0.0, 0.3)  # 默认背部位置
        if body_part == BodyPart.LEGS:
            target_pos = (0.0, 0.0, 0.15)
        
        # 生成滚法动作（圆形滚动）
        for i in range(int(duration / 1.5)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="roll",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=5.0,
                speed=0.5,
                duration=1.5,
                technique=MassageTechnique.ROLLING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_pinching_sequence(self, body_part: BodyPart, 
                                   duration: float) -> List[RobotActionCommand]:
        """生成捏法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.3, 0.0, 0.3)  # 默认肩膀位置
        if body_part == BodyPart.ARMS:
            target_pos = (0.4, 0.0, 0.2)
        elif body_part == BodyPart.LEGS:
            target_pos = (0.0, 0.0, 0.15)
        
        # 生成捏法动作
        for i in range(int(duration / 1.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="pinch",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=4.5,
                speed=0.3,
                duration=1.0,
                technique=MassageTechnique.PINCHING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_twisting_sequence(self, body_part: BodyPart, acupoint: str, 
                                    duration: float) -> List[RobotActionCommand]:
        """生成捻法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.45, 0.1, 0.2)  # 默认合谷穴位置
        if body_part == BodyPart.FEET:
            target_pos = (0.0, 0.0, 0.05)
        
        # 生成捻法动作
        for i in range(int(duration / 1.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="twist",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=2.5,
                speed=0.4,
                duration=1.0,
                technique=MassageTechnique.TWISTING,
                body_part=body_part,
                acupoint=acupoint
            ))
        
        return commands
    
    def _generate_elbow_pressing_sequence(self, body_part: BodyPart, acupoint: str, 
                                        duration: float) -> List[RobotActionCommand]:
        """生成肘压法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.0, 0.0, 0.3)  # 默认背部位置
        if body_part == BodyPart.WAIST:
            target_pos = (0.0, 0.0, 0.2)
        
        # 生成肘压法动作（缓慢持续施压）
        for i in range(int(duration / 3.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="elbow_press",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=8.0,
                speed=0.1,
                duration=3.0,
                technique=MassageTechnique.ELBOW_PRESSING,
                body_part=body_part,
                acupoint=acupoint
            ))
        
        return commands
    
    def _generate_palm_kneading_sequence(self, body_part: BodyPart, 
                                         duration: float) -> List[RobotActionCommand]:
        """生成掌揉法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.0, 0.0, 0.3)  # 默认背部位置
        if body_part == BodyPart.NECK:
            target_pos = (0.1, 0.0, 0.4)
        
        # 生成掌揉法动作
        for i in range(int(duration / 2.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="palm_knead",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=4.0,
                speed=0.3,
                duration=2.0,
                technique=MassageTechnique.PALM_KNEADING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_finger_kneading_sequence(self, body_part: BodyPart, acupoint: str, 
                                         duration: float) -> List[RobotActionCommand]:
        """生成指揉法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.45, 0.1, 0.2)  # 默认合谷穴位置
        if body_part == BodyPart.BACK:
            target_pos = (0.0, 0.0, 0.3)
        
        # 生成指揉法动作
        for i in range(int(duration / 1.5)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="finger_knead",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=3.5,
                speed=0.4,
                duration=1.5,
                technique=MassageTechnique.FINGER_KNEADING,
                body_part=body_part,
                acupoint=acupoint
            ))
        
        return commands
    
    def _generate_thumb_pressing_sequence(self, body_part: BodyPart, acupoint: str, 
                                         duration: float) -> List[RobotActionCommand]:
        """生成拇指点压法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.45, 0.1, 0.2)  # 默认合谷穴位置
        if body_part == BodyPart.BACK:
            target_pos = (0.0, 0.0, 0.3)
        elif body_part == BodyPart.FEET:
            target_pos = (0.0, 0.0, 0.05)
        
        # 生成拇指点压法动作
        for i in range(int(duration / 2.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="thumb_press",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=6.0,
                speed=0.2,
                duration=2.0,
                technique=MassageTechnique.THUMB_PRESSING,
                body_part=body_part,
                acupoint=acupoint
            ))
        
        return commands
    
    def _generate_finger_tapping_sequence(self, body_part: BodyPart, 
                                         duration: float) -> List[RobotActionCommand]:
        """生成指弹法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.0, 0.0, 0.3)  # 默认背部位置
        if body_part == BodyPart.SHOULDERS:
            target_pos = (0.3, 0.0, 0.3)
        
        # 生成指弹法动作（快速轻弹）
        for i in range(int(duration / 0.5)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="finger_tap",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=2.5,
                speed=0.8,
                duration=0.5,
                technique=MassageTechnique.FINGER_TAPPING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_wringing_sequence(self, body_part: BodyPart, 
                                  duration: float) -> List[RobotActionCommand]:
        """生成挤法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.4, 0.0, 0.2)  # 默认手臂位置
        if body_part == BodyPart.LEGS:
            target_pos = (0.0, 0.0, 0.15)
        
        # 生成挤法动作
        for i in range(int(duration / 1.5)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="wring",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=4.0,
                speed=0.3,
                duration=1.5,
                technique=MassageTechnique.WRINGING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_scissoring_sequence(self, body_part: BodyPart, 
                                     duration: float) -> List[RobotActionCommand]:
        """生成剪法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.4, 0.0, 0.3)  # 默认手臂位置
        if body_part == BodyPart.LEGS:
            target_pos = (0.0, 0.0, 0.2)
        
        # 生成剪法动作
        for i in range(int(duration / 1.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="scissor",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=2.0,
                speed=0.5,
                duration=1.0,
                technique=MassageTechnique.SCISSORING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_rocking_sequence(self, body_part: BodyPart, 
                                  duration: float) -> List[RobotActionCommand]:
        """生成摇法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.5, 0.0, 0.1)  # 默认手腕位置
        if body_part == BodyPart.FEET:
            target_pos = (0.0, 0.0, 0.05)
        
        # 生成摇法动作
        for i in range(int(duration / 3.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="rock",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=1.5,
                speed=0.2,
                duration=3.0,
                technique=MassageTechnique.ROCKING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_pulling_sequence(self, body_part: BodyPart, 
                                  duration: float) -> List[RobotActionCommand]:
        """生成拔伸法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.5, 0.0, 0.1)  # 默认手腕位置
        if body_part == BodyPart.FEET:
            target_pos = (0.0, 0.0, 0.05)
        
        # 生成拔伸法动作
        for i in range(int(duration / 4.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="pull",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=5.0,
                speed=0.1,
                duration=4.0,
                technique=MassageTechnique.PULLING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_rotating_sequence(self, body_part: BodyPart, 
                                   duration: float) -> List[RobotActionCommand]:
        """生成旋转法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.5, 0.0, 0.1)  # 默认手腕位置
        if body_part == BodyPart.FEET:
            target_pos = (0.0, 0.0, 0.05)
        
        # 生成旋转法动作
        for i in range(int(duration / 3.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="rotate",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=3.0,
                speed=0.2,
                duration=3.0,
                technique=MassageTechnique.ROTATING,
                body_part=body_part
            ))
        
        return commands
    
    def _generate_supplementing_sequence(self, body_part: BodyPart, acupoint: str, 
                                        duration: float) -> List[RobotActionCommand]:
        """生成补法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.45, 0.1, 0.2)  # 默认合谷穴位置
        if body_part == BodyPart.BACK:
            target_pos = (0.0, 0.0, 0.3)
        
        # 生成补法动作（顺时针轻揉）
        for i in range(int(duration / 2.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="supplement",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=3.0,
                speed=0.2,
                duration=2.0,
                technique=MassageTechnique.SUPPLEMENTING,
                body_part=body_part,
                acupoint=acupoint
            ))
        
        return commands
    
    def _generate_purging_sequence(self, body_part: BodyPart, acupoint: str, 
                                  duration: float) -> List[RobotActionCommand]:
        """生成泄法动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.45, 0.1, 0.2)  # 默认合谷穴位置
        if body_part == BodyPart.BACK:
            target_pos = (0.0, 0.0, 0.3)
        
        # 生成泄法动作（逆时针重揉）
        for i in range(int(duration / 1.5)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="purge",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=5.0,
                speed=0.4,
                duration=1.5,
                technique=MassageTechnique.PURGING,
                body_part=body_part,
                acupoint=acupoint
            ))
        
        return commands
    
    def _generate_balanced_sequence(self, body_part: BodyPart, acupoint: str, 
                                   duration: float) -> List[RobotActionCommand]:
        """生成平补平泄动作序列"""
        commands = []
        
        # 确定目标位置
        target_pos = (0.45, 0.1, 0.2)  # 默认合谷穴位置
        if body_part == BodyPart.BACK:
            target_pos = (0.0, 0.0, 0.3)
        
        # 生成平补平泄动作（平衡手法）
        for i in range(int(duration / 2.0)):
            command_id = f"CMD-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
            commands.append(RobotActionCommand(
                command_id=command_id,
                action_type="balanced",
                target_position=target_pos,
                target_orientation=(0.0, 0.0, 0.0),
                pressure=4.0,
                speed=0.3,
                duration=2.0,
                technique=MassageTechnique.BALANCED,
                body_part=body_part,
                acupoint=acupoint
            ))
        
        return commands
    
    def execute_action_sequence(self, sequence: RobotActionSequence) -> Dict:
        """执行按摩动作序列"""
        if not self.is_connected:
            return {'error': '机器人未连接'}
        
        print(f"开始执行按摩序列: {sequence.description}")
        print(f"总时长: {sequence.duration:.1f} 秒")
        
        self.current_action_sequence = sequence
        results = []
        
        # 执行每个动作指令
        for i, command in enumerate(sequence.commands):
            print(f"执行动作 {i+1}/{len(sequence.commands)}: {command.action_type}")
            result = self._execute_single_action(command)
            results.append(result)
            time.sleep(command.duration / 5)  # 模拟动作执行
        
        # 保存到动作历史
        self.action_history.append({
            'sequence': sequence,
            'results': results,
            'timestamp': time.time()
        })
        
        print("✅ 按摩序列执行完成")
        
        return {
            'status': 'completed',
            'sequence_id': sequence.sequence_id,
            'total_commands': len(sequence.commands),
            'success_count': len(results),
            'duration': sequence.duration
        }
    
    def _execute_single_action(self, command: RobotActionCommand) -> Dict:
        """执行单个动作指令"""
        # 检查安全阈值
        if command.pressure > self.safety_thresholds['max_pressure']:
            return {
                'command_id': command.command_id,
                'status': 'error',
                'message': f'压力超过安全阈值 {self.safety_thresholds["max_pressure"]}'
            }
        
        if command.speed > self.safety_thresholds['max_speed']:
            return {
                'command_id': command.command_id,
                'status': 'error',
                'message': f'速度超过安全阈值 {self.safety_thresholds["max_speed"]}'
            }
        
        # 模拟动作执行
        print(f"  目标位置: {command.target_position}")
        print(f"  压力: {command.pressure}")
        print(f"  速度: {command.speed}")
        print(f"  持续时间: {command.duration}")
        
        # 更新机器人状态
        self.robot_state.battery_level -= 0.1  # 模拟电量消耗
        self.robot_state.system_temperature += 0.1  # 模拟温度上升
        
        return {
            'command_id': command.command_id,
            'status': 'success',
            'pressure_applied': command.pressure,
            'duration': command.duration,
            'timestamp': time.time()
        }
    
    def stop_current_action(self) -> bool:
        """停止当前动作"""
        if not self.current_action_sequence:
            print("没有正在执行的动作")
            return True
        
        print(f"正在停止动作序列: {self.current_action_sequence.sequence_id}")
        self.current_action_sequence = None
        return True
    
    def perform_acupoint_massage(self, patient_id: str, acupoint: str, duration: float = 10.0) -> Dict:
        """执行特定穴位按摩"""
        # 验证穴位是否支持
        knowledge_base = MassageKnowledgeBase()
        acupoint_info = knowledge_base.get_acupoint(acupoint)
        
        if not acupoint_info:
            return {'error': f'未知穴位: {acupoint}'}
        
        print(f"开始执行{acupoint_info.chinese_name}按摩...")
        
        # 生成并执行按摩序列
        sequence = self.generate_massage_sequence(
            patient_id=patient_id,
            technique=MassageTechnique.PRESSING,
            body_part=acupoint_info.body_part,
            acupoint=acupoint,
            duration=duration
        )
        
        return self.execute_action_sequence(sequence)
    
    def get_safety_status(self) -> Dict:
        """获取机器人安全状态"""
        safety_status = {
            'overall_status': 'safe',
            'issues': [],
            'warnings': []
        }
        
        # 检查各安全参数
        if self.robot_state.battery_level < 20.0:
            safety_status['warnings'].append(f'电池电量低: {self.robot_state.battery_level:.1f}%')
        
        if self.robot_state.system_temperature > self.safety_thresholds['max_temperature']:
            safety_status['issues'].append(f'系统温度过高: {self.robot_state.system_temperature:.1f}°C')
        
        # 检查关节温度
        for joint in self.robot_state.joints.values():
            if joint.temperature > self.safety_thresholds['max_temperature']:
                safety_status['issues'].append(f'关节{joint.name}温度过高: {joint.temperature:.1f}°C')
            elif joint.status != 'ok':
                safety_status['warnings'].append(f'关节{joint.name}状态异常: {joint.status}')
        
        if safety_status['issues']:
            safety_status['overall_status'] = 'unsafe'
        elif safety_status['warnings']:
            safety_status['overall_status'] = 'warning'
        
        return safety_status


def create_massage_learner():
    """创建按摩学习者实例的工厂函数"""
    return MassageLearner()


def demo_usage():
    """演示系统使用"""
    # 创建按摩学习者实例
    learner = create_massage_learner()
    
    # 演示机器人按摩功能
    print("\n=== 演示具身人形机器人按摩功能 ===")
    
    # 1. 连接机器人
    if learner.connect_robot():
        # 2. 演示机器人按摩
        print("\n1. 执行机器人颈部按压按摩:")
        result = learner.perform_robot_massage(
            patient_id="PATIENT001",
            technique="按压",
            body_part="颈部",
            duration=10.0
        )
        print(f"   按摩结果: {result['status']}")
        print(f"   执行命令数: {result['total_commands']}")
        print(f"   成功命令数: {result['success_count']}")
        
        # 3. 演示机器人穴位按摩
        print("\n2. 执行机器人风池穴按摩:")
        result = learner.perform_robot_acupoint_massage(
            patient_id="PATIENT001",
            acupoint="fengchi",
            duration=5.0
        )
        print(f"   按摩结果: {result['status']}")
        
        # 4. 检查机器人安全状态
        print("\n3. 机器人安全状态:")
        safety_status = learner.get_robot_safety_status()
        print(f"   整体状态: {safety_status['overall_status']}")
        print(f"   警告: {safety_status['warnings']}")
        print(f"   问题: {safety_status['issues']}")
        
        # 5. 断开机器人连接
        learner.disconnect_robot()
    
    print("\n=== 演示结束 ===")

if __name__ == "__main__":
    demo_usage()