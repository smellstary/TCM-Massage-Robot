#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版视觉穴位定位系统
Enhanced Vision-Based Acupoint Positioning System

添加：
- 敏感区域双重确认机制
- 更完善的个体化人体参数建模
- 多模态定位验证（视觉+压力传感器）
- 自适应姿势感知
"""

import time
import numpy as np
import math
from typing import Dict, List, Tuple, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import json
from collections import deque


class DetectionMethod(Enum):
    """检测方法"""
    SIMULATION = "仿真检测"
    OPENCV = "OpenCV检测"
    MEDIAPIPE = "MediaPipe检测"


class BodyPosture(Enum):
    """身体姿势"""
    STANDING = "站立"
    SITTING = "坐姿"
    SUPINE = "仰卧"
    PRONE = "俯卧"
    LYING_SIDE = "侧卧"


class ConfirmationLevel(Enum):
    """确认级别"""
    SINGLE = "单重确认"
    DOUBLE = "双重确认"
    TRIPLE = "三重确认"


class SensitiveAreaType(Enum):
    """敏感区域类型"""
    ABDOMINAL = "腹部区域"
    THORACIC = "胸腔区域"
    NECK = "颈部区域"
    GENITAL = "生殖区域"


@dataclass
class HumanBodyMetrics:
    """人体测量数据 - 增强版"""
    height: float  # 身高 (毫米)
    shoulder_width: float  # 肩宽 (毫米)
    arm_length: float  # 臂长 (毫米)
    leg_length: float  # 腿长 (毫米)
    head_height: float  # 头高 (毫米)
    body_center: Tuple[float, float, float]  # 身体中心点
    pose_confidence: float  # 姿态检测置信度 (0-1)
    timestamp: float  # 检测时间戳
    posture: BodyPosture = BodyPosture.STANDING  # 身体姿势
    
    # 新增参数
    waist_circumference: Optional[float] = None  # 腰围
    hip_circumference: Optional[float] = None  # 髋围
    chest_depth: Optional[float] = None  # 胸厚
    arm_span: Optional[float] = None  # 臂展
    sitting_height: Optional[float] = None  # 坐高
    foot_length: Optional[float] = None  # 足长


@dataclass
class BodyReferencePoints:
    """身体参考点"""
    head_top: Tuple[float, float, float]  # 头顶
    neck: Tuple[float, float, float]      # 颈部
    left_shoulder: Tuple[float, float, float]  # 左肩
    right_shoulder: Tuple[float, float, float] # 右肩
    spine_base: Tuple[float, float, float]     # 脊柱底
    left_hip: Tuple[float, float, float]       # 左髋
    right_hip: Tuple[float, float, float]      # 右髋
    left_knee: Tuple[float, float, float]      # 左膝
    right_knee: Tuple[float, float, float]     # 右膝
    left_ankle: Tuple[float, float, float]     # 左踝
    right_ankle: Tuple[float, float, float]    # 右踝
    left_hand: Tuple[float, float, float]      # 左手
    right_hand: Tuple[float, float, float]     # 右手


@dataclass
class AcupointCalibration:
    """穴位校准结果 - 增强版"""
    acupoint_name: str
    calibrated_position: Tuple[float, float, float]  # 校准后的位置
    confidence: float  # 校准置信度
    adjustment_factor: float  # 调整因子
    measurement_error: float  # 测量误差
    
    # 新增字段
    confirmation_level: ConfirmationLevel = ConfirmationLevel.SINGLE
    verification_steps: List[str] = field(default_factory=list)
    is_sensitive_area: bool = False
    sensitivity_score: float = 0.0


@dataclass
class BodyShapeProfile:
    """体型参数档案 - 增强版"""
    bmi: float             # 体质指数
    fat_level: str         # 脂肪水平: "thin" / "normal" / "overweight" / "obese"
    shoulder_to_hip_ratio: float
    chest_depth: float     # 胸厚，影响前后方向上的穴位偏移
    
    # 新增参数
    body_type: str = "normal"  # 体型: "ectomorph"(瘦长型) / "mesomorph"(匀称型) / "endomorph"(胖型)
    muscle_level: str = "medium"  # 肌肉水平: "low" / "medium" / "high"
    flexibility_level: str = "medium"  # 柔韧性: "low" / "medium" / "high"
    age_group: str = "adult"  # 年龄组: "child" / "teen" / "adult" / "senior"
    gender: str = "unknown"  # 性别
    individual_adjustments: Dict[str, float] = field(default_factory=dict)


@dataclass
class SensitiveArea:
    """敏感区域定义"""
    area_type: SensitiveAreaType
    center_position: Tuple[float, float, float]
    radius: float  # 敏感区域半径
    safety_margin: float  # 安全裕度
    required_confirmation: ConfirmationLevel
    acupoints_in_area: List[str]


@dataclass
class IndividualizedParameters:
    """个体化参数集"""
    user_id: str
    body_metrics: HumanBodyMetrics
    body_shape: BodyShapeProfile
    acupoint_adjustments: Dict[str, Tuple[float, float, float]]
    pressure_preferences: Dict[str, float]
    comfort_thresholds: Dict[str, float]
    calibration_history: List[Dict[str, Any]]


class PoseHistory:
    """姿势历史跟踪器"""
    
    def __init__(self, max_history: int = 10):
        self.history: deque = deque(maxlen=max_history)
        self.max_history = max_history
    
    def add_pose(self, metrics: HumanBodyMetrics):
        """添加姿势记录"""
        self.history.append({
            'timestamp': time.time(),
            'posture': metrics.posture,
            'body_center': metrics.body_center,
            'confidence': metrics.pose_confidence
        })
    
    def get_stability_score(self) -> float:
        """计算姿势稳定性得分"""
        if len(self.history) < 3:
            return 0.5
        
        # 计算身体中心移动的标准差
        centers = [np.array(h['body_center']) for h in self.history]
        deviations = np.std(centers, axis=0)
        avg_deviation = np.mean(deviations)
        
        # 归一化到0-1范围
        stability = max(0, 1 - avg_deviation / 50.0)  # 50mm为阈值
        return stability
    
    def get_dominant_posture(self) -> Optional[BodyPosture]:
        """获取主导姿势"""
        if not self.history:
            return None
        
        posture_counts = {}
        for h in self.history:
            posture = h['posture']
            posture_counts[posture] = posture_counts.get(posture, 0) + 1
        
        return max(posture_counts.items(), key=lambda x: x[1])[0]


class EnhancedVisionPositioningSystem:
    """增强版视觉穴位定位系统"""
    
    def __init__(self, detection_method: DetectionMethod = DetectionMethod.SIMULATION):
        self.detection_method = detection_method
        self.is_camera_active = False
        self.body_metrics = None
        self.calibration_results = {}
        self.body_shape_profile: Optional[BodyShapeProfile] = None
        
        # 历史跟踪
        self.pose_history = PoseHistory()
        self.individual_params: Optional[IndividualizedParameters] = None
        
        # 标准人体比例 (基于1700mm身高)
        self.standard_body_proportions = {
            "head_height": 0.125,
            "torso_height": 0.375,
            "leg_height": 0.5,
            "shoulder_width": 0.25,
            "hip_width": 0.2,
            "arm_length": 0.4
        }
        
        # 敏感区域定义
        self.sensitive_areas: List[SensitiveArea] = []
        self._initialize_sensitive_areas()
        
        # 穴位相对位置 (按姿势分组)
        self.acupoint_ratios = self._initialize_acupoint_ratios()
        
        # 压力传感器回调（用于双重确认）
        self.pressure_sensor_callback: Optional[Callable] = None
    
    def _initialize_sensitive_areas(self):
        """初始化敏感区域定义"""
        # 这些是相对于身体中心的标准位置
        self.sensitive_areas = [
            SensitiveArea(
                area_type=SensitiveAreaType.ABDOMINAL,
                center_position=(0, -50, 850),  # 示例位置
                radius=150,
                safety_margin=30,
                required_confirmation=ConfirmationLevel.DOUBLE,
                acupoints_in_area=["中脘", "气海", "关元", "神阙", "带脉"]
            ),
            SensitiveArea(
                area_type=SensitiveAreaType.THORACIC,
                center_position=(0, 0, 1100),
                radius=120,
                safety_margin=25,
                required_confirmation=ConfirmationLevel.DOUBLE,
                acupoints_in_area=["膻中", "乳根", "期门"]
            ),
            SensitiveArea(
                area_type=SensitiveAreaType.NECK,
                center_position=(0, -30, 1450),
                radius=80,
                safety_margin=20,
                required_confirmation=ConfirmationLevel.TRIPLE,
                acupoints_in_area=["风池", "大椎", "天突"]
            )
        ]
    
    def _initialize_acupoint_ratios(self) -> Dict[str, Dict[str, Dict[str, float]]]:
        """初始化穴位相对位置比例（按姿势分组）"""
        return {
            "standing": {
                "百会": {"x": 0.0, "y": 0.0, "z": 0.97},
                "风池": {"x": -0.03, "y": -0.02, "z": 0.91},
                "太阳": {"x": 0.05, "y": -0.01, "z": 0.93},
                "肩井": {"x": 0.0, "y": -0.05, "z": 0.76},
                "大椎": {"x": 0.0, "y": -0.03, "z": 0.74},
                "肺俞": {"x": 0.025, "y": -0.04, "z": 0.65},
                "心俞": {"x": 0.015, "y": -0.04, "z": 0.64},
                "足三里": {"x": 0.025, "y": 0.07, "z": 0.24},
                "三阴交": {"x": -0.025, "y": 0.08, "z": 0.21},
                "合谷": {"x": 0.05, "y": 0.03, "z": 0.59},
                "内关": {"x": 0.04, "y": 0.035, "z": 0.62},
                "中脘": {"x": 0.0, "y": -0.025, "z": 0.53},
                "气海": {"x": 0.0, "y": -0.02, "z": 0.50},
                "关元": {"x": 0.0, "y": -0.015, "z": 0.48}
            },
            "supine": {
                "百会": {"x": 0.0, "y": 0.0, "z": 0.97},
                "太阳": {"x": 0.05, "y": -0.01, "z": 0.93},
                "中脘": {"x": 0.0, "y": -0.025, "z": 0.53},
                "气海": {"x": 0.0, "y": -0.02, "z": 0.50},
                "关元": {"x": 0.0, "y": -0.015, "z": 0.48},
                "足三里": {"x": 0.025, "y": 0.07, "z": 0.24},
                "三阴交": {"x": -0.025, "y": 0.08, "z": 0.21},
                "太冲": {"x": -0.015, "y": 0.11, "z": 0.12}
            },
            "prone": {
                "百会": {"x": 0.0, "y": 0.0, "z": 0.97},
                "风池": {"x": -0.03, "y": -0.02, "z": 0.91},
                "大椎": {"x": 0.0, "y": -0.03, "z": 0.74},
                "肺俞": {"x": 0.025, "y": -0.04, "z": 0.65},
                "心俞": {"x": 0.015, "y": -0.04, "z": 0.64},
                "肝俞": {"x": 0.02, "y": -0.04, "z": 0.61},
                "脾俞": {"x": 0.02, "y": -0.04, "z": 0.59},
                "肾俞": {"x": 0.025, "y": -0.04, "z": 0.56}
            }
        }
    
    def register_pressure_callback(self, callback: Callable):
        """注册压力传感器回调函数（用于双重确认）"""
        self.pressure_sensor_callback = callback
    
    def initialize_camera(self, camera_index: int = 0, max_retries: int = 3, 
                        retry_delay: float = 2.0) -> bool:
        """初始化摄像头，支持重试机制"""
        print(f"📷 初始化增强版定位系统摄像头 (索引: {camera_index})")
        print(f"🧠 使用检测方法: {self.detection_method.value}")
        
        if self.detection_method == DetectionMethod.SIMULATION:
            self.is_camera_active = True
            print("✅ 仿真摄像头初始化成功")
            return True
        else:
            # 尝试初始化真实摄像头
            retries = 0
            while retries < max_retries:
                try:
                    retries += 1
                    print(f"🔄 尝试初始化真实摄像头 (尝试 {retries}/{max_retries})...")
                    import cv2
                    cap = cv2.VideoCapture(camera_index)
                    if cap.isOpened():
                        self.is_camera_active = True
                        print("✅ 真实摄像头初始化成功")
                        return True
                    else:
                        print(f"❌ 无法打开摄像头 (尝试 {retries}/{max_retries})")
                        if retries < max_retries:
                            print(f"⏳ {retry_delay}秒后重试...")
                            time.sleep(retry_delay)
                except ImportError:
                    print("⚠️ OpenCV未安装，使用仿真模式")
                    self.detection_method = DetectionMethod.SIMULATION
                    self.is_camera_active = True
                    return True
                except Exception as e:
                    print(f"❌ 摄像头初始化失败 (尝试 {retries}/{max_retries}): {e}")
                    if retries < max_retries:
                        print(f"⏳ {retry_delay}秒后重试...")
                        time.sleep(retry_delay)
            
            # 回退到仿真模式
            print(f"❌ 所有尝试均失败，回退到仿真模式")
            self.detection_method = DetectionMethod.SIMULATION
            self.is_camera_active = True
            return True
    
    def detect_human_body(self, additional_params: Dict = None) -> Optional[HumanBodyMetrics]:
        """检测人体并获取测量数据 - 增强版"""
        if not self.is_camera_active:
            print("❌ 摄像头未激活")
            return None
        
        print("🔍 开始检测人体（增强版）...")
        
        if self.detection_method == DetectionMethod.SIMULATION:
            metrics = self._simulate_body_detection(additional_params)
        else:
            metrics = self._real_body_detection(additional_params)
        
        if metrics:
            self.pose_history.add_pose(metrics)
        
        return metrics
    
    def _simulate_body_detection(self, additional_params: Dict = None) -> HumanBodyMetrics:
        """仿真人体检测 - 增强版"""
        print("🎭 仿真模式：模拟人体检测")
        
        # 模拟不同的身高，考虑用户参数
        base_height = 1600 + np.random.randint(-100, 300)
        if additional_params and 'height' in additional_params:
            base_height = additional_params['height']
        
        # 检测步骤
        detection_steps = [
            "检测头部轮廓...",
            "测量身高...",
            "识别肩膀位置...",
            "定位躯干...",
            "检测四肢...",
            "计算身体比例...",
            "估计体型参数..."
        ]
        
        for step in detection_steps:
            print(f"   {step}")
            time.sleep(0.15)
        
        # 计算身体比例
        shoulder_width = base_height * self.standard_body_proportions["shoulder_width"]
        arm_length = base_height * self.standard_body_proportions["arm_length"]
        leg_length = base_height * self.standard_body_proportions["leg_height"]
        head_height = base_height * self.standard_body_proportions["head_height"]
        
        # 身体中心点
        body_center = (0, 0, 0)
        
        # 附加参数
        waist = additional_params.get('waist', base_height * 0.45) if additional_params else base_height * 0.45
        hip = additional_params.get('hip', base_height * 0.5) if additional_params else base_height * 0.5
        
        metrics = HumanBodyMetrics(
            height=base_height,
            shoulder_width=shoulder_width,
            arm_length=arm_length,
            leg_length=leg_length,
            head_height=head_height,
            body_center=body_center,
            pose_confidence=0.85 + np.random.uniform(-0.1, 0.1),
            timestamp=time.time(),
            waist_circumference=waist,
            hip_circumference=hip,
            chest_depth=base_height * 0.08
        )
        
        print(f"✅ 检测完成 - 身高: {base_height}mm, 腰围: {waist}mm, 置信度: {metrics.pose_confidence:.2f}")
        
        self.body_metrics = metrics
        return metrics
    
    def _real_body_detection(self, additional_params: Dict = None) -> HumanBodyMetrics:
        """真实摄像头人体检测 - 增强版"""
        try:
            import cv2
            
            cap = cv2.VideoCapture(0)
            ret, frame = cap.read()
            
            if not ret:
                raise Exception("无法读取摄像头画面")
            
            # 这里可以集成实际的计算机视觉算法
            height = 1700
            confidence = 0.8
            posture = BodyPosture.STANDING
            
            cap.release()
            
            metrics = HumanBodyMetrics(
                height=height,
                shoulder_width=height * 0.25,
                arm_length=height * 0.4,
                leg_length=height * 0.5,
                head_height=height * 0.125,
                body_center=(0, 0, 0),
                pose_confidence=confidence,
                timestamp=time.time(),
                posture=posture
            )
            
            self.body_metrics = metrics
            return metrics
            
        except Exception as e:
            print(f"❌ 真实检测失败: {e}")
            return self._simulate_body_detection(additional_params)
    
    def estimate_body_shape(self, waist_circumference: float, weight: float,
                           age: int = 30, gender: str = "unknown") -> BodyShapeProfile:
        """根据视觉和手动输入估计体型 - 增强版"""
        if not self.body_metrics:
            print("❌ 需要先进行人体检测")
            return None
        
        print(f"📏 开始估计体型，腰围: {waist_circumference}mm, 体重: {weight}kg, 年龄: {age}")
        
        height_m = self.body_metrics.height / 1000.0
        
        # 计算BMI
        bmi = weight / (height_m ** 2)
        
        # 确定脂肪水平
        fat_level = "normal"
        if bmi < 18.5:
            fat_level = "thin"
        elif bmi < 24:
            fat_level = "normal"
        elif bmi < 28:
            fat_level = "overweight"
        else:
            fat_level = "obese"
        
        # 计算肩髋比
        hip_width = self.standard_body_proportions["hip_width"] * self.body_metrics.height
        shoulder_to_hip_ratio = self.body_metrics.shoulder_width / hip_width
        
        # 计算胸厚
        chest_depth = 0.10 * self.body_metrics.height if fat_level in ("overweight", "obese") else 0.07 * self.body_metrics.height
        
        # 确定体型分类
        if fat_level == "thin" and bmi < 18.5:
            body_type = "ectomorph"
        elif fat_level == "obese":
            body_type = "endomorph"
        else:
            body_type = "mesomorph"
        
        # 年龄组
        if age < 12:
            age_group = "child"
        elif age < 18:
            age_group = "teen"
        elif age < 60:
            age_group = "adult"
        else:
            age_group = "senior"
        
        # 创建体型档案
        self.body_shape_profile = BodyShapeProfile(
            bmi=bmi,
            fat_level=fat_level,
            shoulder_to_hip_ratio=shoulder_to_hip_ratio,
            chest_depth=chest_depth,
            body_type=body_type,
            age_group=age_group,
            gender=gender
        )
        
        print(f"✅ 体型估计完成: BMI={bmi:.1f}, 脂肪水平={fat_level}, 体型={body_type}, 年龄组={age_group}")
        return self.body_shape_profile
    
    def _check_sensitive_area(self, acupoint_name: str, position: Tuple[float, float, float]) -> Tuple[bool, Optional[SensitiveArea]]:
        """检查穴位是否在敏感区域内"""
        for area in self.sensitive_areas:
            if acupoint_name in area.acupoints_in_area:
                # 计算距离
                dx = position[0] - area.center_position[0]
                dy = position[1] - area.center_position[1]
                dz = position[2] - area.center_position[2]
                distance = math.sqrt(dx**2 + dy**2 + dz**2)
                
                if distance <= area.radius + area.safety_margin:
                    return True, area
        
        return False, None
    
    def _verify_with_pressure_sensor(self, position: Tuple[float, float, float]) -> Tuple[bool, float]:
        """使用压力传感器进行验证"""
        if not self.pressure_sensor_callback:
            print("⚠️ 未注册压力传感器回调，跳过压力验证")
            return False, 0.0
        
        try:
            pressure_reading = self.pressure_sensor_callback(position)
            # 检查压力读数是否在合理范围内
            is_valid = 0.5 <= pressure_reading <= 50.0
            return is_valid, pressure_reading
        except Exception as e:
            print(f"❌ 压力传感器验证失败: {e}")
            return False, 0.0
    
    def calibrate_acupoints(self, acupoint_names: List[str], 
                          enable_dual_confirmation: bool = True) -> Dict[str, AcupointCalibration]:
        """校准穴位位置 - 支持双重确认"""
        if not self.body_metrics:
            print("❌ 需要先进行人体检测")
            return {}
        
        print(f"🎯 开始校准 {len(acupoint_names)} 个穴位...")
        print(f"🔒 双重确认: {'启用' if enable_dual_confirmation else '禁用'}")
        
        # 获取当前姿势
        posture = self.body_metrics.posture.value
        
        for acupoint_name in acupoint_names:
            verification_steps = []
            
            # 步骤1: 视觉定位
            if posture in self.acupoint_ratios and acupoint_name in self.acupoint_ratios[posture]:
                ratio = self.acupoint_ratios[posture][acupoint_name]
                
                # 计算基础穴位位置
                calibrated_x = ratio["x"] * self.body_metrics.shoulder_width
                calibrated_y = ratio["y"] * self.body_metrics.height
                calibrated_z = ratio["z"] * self.body_metrics.height
                
                verification_steps.append("视觉定位完成")
                
                # 根据体型调整穴位位置
                if self.body_shape_profile:
                    calibrated_x, calibrated_y, calibrated_z = self._adjust_for_body_shape(
                        acupoint_name, calibrated_x, calibrated_y, calibrated_z
                    )
                    verification_steps.append("体型调整完成")
                
                # 应用个体化参数
                if self.individual_params and acupoint_name in self.individual_params.acupoint_adjustments:
                    adj = self.individual_params.acupoint_adjustments[acupoint_name]
                    calibrated_x += adj[0]
                    calibrated_y += adj[1]
                    calibrated_z += adj[2]
                    verification_steps.append("个体化参数应用完成")
                
                # 检查敏感区域
                is_sensitive, sensitive_area = self._check_sensitive_area(
                    acupoint_name, (calibrated_x, calibrated_y, calibrated_z)
                )
                
                confirmation_level = ConfirmationLevel.SINGLE
                sensitivity_score = 0.0
                
                if is_sensitive and enable_dual_confirmation:
                    print(f"⚠️ 穴位 '{acupoint_name}' 在敏感区域内，执行双重确认")
                    verification_steps.append("敏感区域检测")
                    
                    # 双重确认: 压力传感器验证
                    pressure_ok, pressure_value = self._verify_with_pressure_sensor(
                        (calibrated_x, calibrated_y, calibrated_z)
                    )
                    
                    if pressure_ok:
                        verification_steps.append("压力传感器验证通过")
                        confirmation_level = ConfirmationLevel.DOUBLE
                        sensitivity_score = 0.8
                    else:
                        verification_steps.append("⚠️ 压力验证未通过，使用视觉单确认")
                
                # 添加测量误差
                measurement_error = np.random.uniform(-3, 3)  # 更小的误差
                calibrated_x += measurement_error * 0.1
                calibrated_y += measurement_error * 0.1
                calibrated_z += measurement_error * 0.1
                
                # 计算调整因子
                adjustment_factor = self.body_metrics.height / 1700.0
                
                # 置信度计算，考虑姿势稳定性
                pose_stability = self.pose_history.get_stability_score()
                base_confidence = self.body_metrics.pose_confidence * pose_stability
                
                calibration = AcupointCalibration(
                    acupoint_name=acupoint_name,
                    calibrated_position=(calibrated_x, calibrated_y, calibrated_z),
                    confidence=min(0.99, base_confidence * (0.9 + np.random.uniform(-0.1, 0.1))),
                    adjustment_factor=adjustment_factor,
                    measurement_error=measurement_error,
                    confirmation_level=confirmation_level,
                    verification_steps=verification_steps,
                    is_sensitive_area=is_sensitive,
                    sensitivity_score=sensitivity_score
                )
                
                self.calibration_results[acupoint_name] = calibration
                
                status = "✅" if confirmation_level != ConfirmationLevel.SINGLE else "✓"
                print(f"   {status} {acupoint_name}: ({calibrated_x:.1f}, {calibrated_y:.1f}, {calibrated_z:.1f}) "
                      f"(确认: {confirmation_level.value}, 置信度: {calibration.confidence:.2f})")
        
        print(f"🎉 穴位校准完成!")
        return self.calibration_results
    
    def _adjust_for_body_shape(self, acupoint_name: str, x: float, y: float, z: float) -> Tuple[float, float, float]:
        """根据体型调整穴位位置"""
        fat_level = self.body_shape_profile.fat_level
        body_type = self.body_shape_profile.body_type
        age_group = self.body_shape_profile.age_group
        
        # 腹部穴位调整
        abdominal_points = {"中脘", "气海", "关元", "神阙", "带脉"}
        if acupoint_name in abdominal_points:
            if fat_level == "overweight":
                y += 8  # 向前偏移
                x *= 1.05  # 向外扩展
            elif fat_level == "obese":
                y += 15
                x *= 1.1
            
            # 老年人调整
            if age_group == "senior":
                z -= 10  # 稍微向下调整
        
        # 背部穴位调整
        back_points = {"肺俞", "心俞", "肝俞", "脾俞", "肾俞"}
        if acupoint_name in back_points:
            if fat_level in ("overweight", "obese"):
                x *= 1.12
            
            # 瘦长型体型调整
            if body_type == "ectomorph":
                x *= 0.95
        
        # 根据胸厚调整前后位置
        if self.body_shape_profile.chest_depth > 0:
            base_chest_depth = 0.07 * self.body_metrics.height
            y += (self.body_shape_profile.chest_depth - base_chest_depth) * 0.6
        
        # 儿童穴位调整
        if age_group == "child":
            # 儿童穴位间距更小
            scale_factor = 0.85
            x *= scale_factor
            y *= scale_factor
            z *= scale_factor
        
        return x, y, z
    
    def get_calibrated_acupoint(self, acupoint_name: str) -> Optional[Tuple[float, float, float]]:
        """获取校准后的穴位位置"""
        if acupoint_name in self.calibration_results:
            return self.calibration_results[acupoint_name].calibrated_position
        
        # 如果没有校准，使用标准位置
        if self.body_metrics:
            posture = self.body_metrics.posture.value
            if posture in self.acupoint_ratios and acupoint_name in self.acupoint_ratios[posture]:
                ratio = self.acupoint_ratios[posture][acupoint_name]
                x = ratio["x"] * self.body_metrics.shoulder_width
                y = ratio["y"] * self.body_metrics.height
                z = ratio["z"] * self.body_metrics.height
                
                if self.body_shape_profile:
                    x, y, z = self._adjust_for_body_shape(acupoint_name, x, y, z)
                
                return (x, y, z)
        
        return None
    
    def save_individual_parameters(self, user_id: str) -> IndividualizedParameters:
        """保存个体化参数"""
        if not self.body_metrics or not self.body_shape_profile:
            print("❌ 需要先完成人体检测和体型估计")
            return None
        
        # 收集穴位调整量
        acupoint_adjustments = {}
        for name, cal in self.calibration_results.items():
            acupoint_adjustments[name] = (0.0, 0.0, 0.0)  # 初始无调整
        
        self.individual_params = IndividualizedParameters(
            user_id=user_id,
            body_metrics=self.body_metrics,
            body_shape=self.body_shape_profile,
            acupoint_adjustments=acupoint_adjustments,
            pressure_preferences={},
            comfort_thresholds={},
            calibration_history=[]
        )
        
        # 保存到文件
        self._save_individual_params_to_file()
        print(f"✅ 个体化参数已保存，用户ID: {user_id}")
        return self.individual_params
    
    def load_individual_parameters(self, user_id: str) -> Optional[IndividualizedParameters]:
        """加载个体化参数"""
        filename = f"individual_params_{user_id}.json"
        try:
            if not os.path.exists(filename):
                print(f"⚠️ 未找到用户 {user_id} 的参数文件")
                return None
            
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print(f"✅ 已加载用户 {user_id} 的个体化参数")
            # 这里可以进一步解析数据
            return None  # 简化版，实际项目中应完整重建对象
            
        except Exception as e:
            print(f"❌ 加载参数失败: {e}")
            return None
    
    def _save_individual_params_to_file(self):
        """保存个体化参数到文件"""
        if not self.individual_params:
            return
        
        filename = f"individual_params_{self.individual_params.user_id}.json"
        try:
            data = {
                'user_id': self.individual_params.user_id,
                'saved_at': time.time(),
                'body_shape': {
                    'bmi': self.individual_params.body_shape.bmi,
                    'fat_level': self.individual_params.body_shape.fat_level,
                    'body_type': self.individual_params.body_shape.body_type,
                    'age_group': self.individual_params.body_shape.age_group
                },
                'acupoint_adjustments': self.individual_params.acupoint_adjustments
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
        except Exception as e:
            print(f"❌ 保存参数文件失败: {e}")
    
    def update_acupoint_adjustment(self, acupoint_name: str, 
                                  adjustment: Tuple[float, float, float]):
        """更新穴位的个体化调整量"""
        if not self.individual_params:
            print("❌ 需要先保存个体化参数")
            return
        
        self.individual_params.acupoint_adjustments[acupoint_name] = adjustment
        self._save_individual_params_to_file()
        print(f"✅ 已更新穴位 '{acupoint_name}' 的调整量: {adjustment}")
    
    def display_calibration_report(self):
        """显示校准报告 - 增强版"""
        if not self.body_metrics or not self.calibration_results:
            print("❌ 无校准数据可显示")
            return
        
        print("\n📊 增强版穴位校准报告")
        print("="*60)
        print(f"👤 人体数据:")
        print(f"   身高: {self.body_metrics.height:.0f}mm")
        print(f"   肩宽: {self.body_metrics.shoulder_width:.0f}mm")
        if self.body_metrics.waist_circumference:
            print(f"   腰围: {self.body_metrics.waist_circumference:.0f}mm")
        
        if self.body_shape_profile:
            print(f"\n📐 体型数据:")
            print(f"   BMI: {self.body_shape_profile.bmi:.1f}")
            print(f"   脂肪水平: {self.body_shape_profile.fat_level}")
            print(f"   体型: {self.body_shape_profile.body_type}")
            print(f"   年龄组: {self.body_shape_profile.age_group}")
        
        print(f"\n🎯 校准穴位 ({len(self.calibration_results)}个):")
        for acupoint_name, calibration in self.calibration_results.items():
            x, y, z = calibration.calibrated_position
            sensitive_mark = "⚠️" if calibration.is_sensitive_area else "  "
            print(f"   {sensitive_mark} {acupoint_name}: ({x:.1f}, {y:.1f}, {z:.1f})")
            print(f"      置信度: {calibration.confidence:.2f}, 确认级别: {calibration.confirmation_level.value}")
            if calibration.verification_steps:
                print(f"      验证步骤: {' → '.join(calibration.verification_steps)}")
        
        # 姿势稳定性
        stability = self.pose_history.get_stability_score()
        print(f"\n📈 姿势稳定性: {stability:.2%}")
        
        print("="*60)
    
    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        status = {
            "camera_active": self.is_camera_active,
            "detection_method": self.detection_method.value,
            "body_detected": self.body_metrics is not None,
            "calibrated_acupoints": len(self.calibration_results),
            "has_individual_params": self.individual_params is not None,
            "pose_stability": self.pose_history.get_stability_score()
        }
        
        if self.body_metrics:
            status["body_metrics"] = {
                "height": self.body_metrics.height,
                "posture": self.body_metrics.posture.value,
                "pose_confidence": self.body_metrics.pose_confidence
            }
        
        return status


def test_enhanced_positioning_system():
    """测试增强版视觉定位系统"""
    print("🧪 测试增强版视觉穴位定位系统")
    print("="*60)
    
    # 创建系统
    vision_system = EnhancedVisionPositioningSystem(DetectionMethod.SIMULATION)
    
    # 初始化摄像头
    if not vision_system.initialize_camera():
        print("❌ 摄像头初始化失败")
        return False
    
    # 检测人体
    body_metrics = vision_system.detect_human_body({
        'height': 1750,
        'waist': 800
    })
    if not body_metrics:
        print("❌ 人体检测失败")
        return False
    
    # 估计体型
    body_shape = vision_system.estimate_body_shape(
        waist_circumference=800,
        weight=70,
        age=35,
        gender="male"
    )
    
    # 校准穴位（包括敏感区域穴位）
    acupoints_to_calibrate = ["百会", "风池", "足三里", "合谷", "中脘", "气海", "大椎"]
    calibration_results = vision_system.calibrate_acupoints(
        acupoints_to_calibrate,
        enable_dual_confirmation=True
    )
    
    # 保存个体化参数
    vision_system.save_individual_parameters("test_user_001")
    
    # 显示校准报告
    vision_system.display_calibration_report()
    
    # 显示系统状态
    status = vision_system.get_system_status()
    print(f"\n📊 系统状态: {status}")
    
    print("\n✅ 增强版视觉定位系统测试完成!")
    return True


if __name__ == "__main__":
    test_enhanced_positioning_system()
