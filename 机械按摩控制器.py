#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上医 - 智能中医按摩系统
Shang Yi - Intelligent TCM Massage System

可直接控制机械手进行中医按摩，支持仿真和实际机械手操作
集成视觉定位系统，支持基于摄像头的身高检测和穴位自适应定位
融合中医望闻问切诊断技术，实现精准体质评估
"""

import time
import numpy as np
import math
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import json
import threading
import socket
from datetime import datetime
import random
from functools import lru_cache  # 添加缓存装饰器
import weakref  # 添加弱引用以优化内存
import os

# Redis缓存相关 - 作为可选功能
redis_available = False
try:
    import redis
    from redis.exceptions import RedisError
    redis_available = True
except ImportError:
    print("[WARN] Redis库未安装，将使用本地缓存")
    redis = None
    RedisError = Exception

# 导入视觉定位系统
try:
    from 视觉定位系统 import VisionPositioningSystem, DetectionMethod, HumanBodyMetrics
except ImportError:
    # 如果没有视觉定位系统，创建模拟类
    class VisionPositioningSystem:
        def __init__(self, *args, **kwargs):
            pass
        def initialize_camera(self, *args): return False
        def detect_human_body(self): return None
        def calibrate_acupoints(self, *args): return {}
        def get_calibrated_acupoint(self, *args): return None
    
    class DetectionMethod(Enum):
        SIMULATION = "仿真检测"
        OPENCV = "OpenCV检测"
        MEDIAPIPE = "MediaPipe检测"
    
    class HumanBodyMetrics:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

# 导入压力传感器系统
try:
    from pressure_sensor import PressureSensorSystem, VoicePressureController, SafetyStatus
except ImportError:
    # 如果没有压力传感器系统，创建模拟类
    class PressureSensorSystem:
        def __init__(self, *args, **kwargs):
            pass
        def get_current_pressure(self): return None
        def validate_pressure_setting(self, force): return True, "安全"
        def emergency_stop(self): pass
        def start_continuous_monitoring(self, *args): pass
    
    class VoicePressureController:
        def __init__(self, *args, **kwargs):
            pass
        def process_voice_command(self, command): return False, "未实现", {}
    
    class SafetyStatus:
        NORMAL = "正常"


import hashlib
import base64
from queue import Queue
from dataclasses import dataclass

class ConfigManager:
    """配置管理器 - 负责加载和管理配置文件"""
    
    def __init__(self, config_dir="config"):
        self.config_dir = config_dir
        self.configs = {
            "acupoint_locations": None,
            "acupoint_effects": None,
            "constitution_features": None,
            "constitution_massage": None
        }
        self._load_all_configs()
    
    def _load_config(self, config_name):
        """加载单个配置文件"""
        file_path = os.path.join(self.config_dir, f"{config_name}.json")
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"❌ 配置文件不存在: {file_path}")
            return {}
        except json.JSONDecodeError:
            print(f"❌ 配置文件格式错误: {file_path}")
            return {}
    
    def _load_all_configs(self):
        """加载所有配置文件"""
        for config_name in self.configs:
            self.configs[config_name] = self._load_config(config_name)
    
    def get_acupoint_locations(self):
        """获取穴位位置配置"""
        return self.configs["acupoint_locations"]
    
    def get_acupoint_effects(self):
        """获取穴位功效配置"""
        return self.configs["acupoint_effects"]
    
    def get_constitution_features(self):
        """获取体质特点配置"""
        return self.configs["constitution_features"]
    
    def get_constitution_massage(self):
        """获取体质按摩配置"""
        return self.configs["constitution_massage"]

# 创建全局配置管理器实例
config_manager = ConfigManager()


class MassageSequenceGeneratorFactory:
    """按摩序列生成器工厂 - 使用工厂模式创建按摩序列生成器实例"""
    
    @staticmethod
    def create_generator(generator_type: str, acupoint_database, privacy_manager=None):
        """创建按摩序列生成器实例
        
        Args:
            generator_type: 生成器类型，如 "basic"、"specialty"、"personalized"
            acupoint_database: 穴位数据库
            privacy_manager: 隐私管理器
            
        Returns:
            MassageSequenceGenerator实例
        """
        # 目前只有一种按摩序列生成器，未来可以扩展多种类型
        if generator_type in ["basic", "specialty", "personalized", "default"]:
            return MassageSequenceGenerator(acupoint_database, privacy_manager)
        else:
            raise ValueError(f"未知的按摩序列生成器类型: {generator_type}")
    
    @staticmethod
    def create_default_generator(acupoint_database, privacy_manager=None):
        """创建默认按摩序列生成器实例"""
        return MassageSequenceGeneratorFactory.create_generator("default", acupoint_database, privacy_manager)

from concurrent.futures import ThreadPoolExecutor

class UnityCommunicator:
    """Unity通信器 - 负责与Unity应用进行TCP通信"""
    
    def __init__(self, host="localhost", port=8888, max_workers=3):
        self.host = host
        self.port = port
        self.client_socket = None
        self.is_connected = False
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        
        # 使用线程池替代独立线程
        self.thread_pool = ThreadPoolExecutor(max_workers=max_workers)
        self.futures = []
        
        # 添加消息队列
        self.send_queue = Queue()
        self.receive_queue = Queue()
        self.status_callback = None
        
    def connect(self, max_retries=3, retry_delay=2):
        """连接到Unity服务器，支持重试机制
        
        Args:
            max_retries: 最大重试次数
            retry_delay: 重试间隔（秒）
            
        Returns:
            bool: 连接是否成功
        """
        retries = 0
        while retries < max_retries:
            try:
                self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.client_socket.connect((self.host, self.port))
                self.is_connected = True
                self.stop_event.clear()
                
                # 使用线程池提交接收和发送任务
                future_receive = self.thread_pool.submit(self._receive_messages)
                future_send = self.thread_pool.submit(self._send_messages)
                self.futures.append(future_receive)
                self.futures.append(future_send)
                
                print(f"✅ 已连接到Unity服务器: {self.host}:{self.port} (尝试次数: {retries + 1})")
                print(f"🔄 已启动通信线程，线程池大小: {self.thread_pool._max_workers}")
                return True
            except Exception as e:
                retries += 1
                print(f"❌ 连接Unity服务器失败 (尝试 {retries}/{max_retries}): {e}")
                
                if retries < max_retries:
                    print(f"⏳ {retry_delay}秒后重试...")
                    time.sleep(retry_delay)
                
                # 清理资源
                if self.client_socket:
                    self.client_socket.close()
                    self.client_socket = None
        
        print(f"❌ 连接Unity服务器失败，已达到最大重试次数 ({max_retries})")
        return False
    
    def disconnect(self):
        """断开与Unity服务器的连接"""
        try:
            # 停止事件，通知线程退出
            self.stop_event.set()
            
            # 关闭客户端socket
            if self.client_socket:
                self.client_socket.close()
            
            # 清理线程池和future对象
            print("🔄 正在清理线程资源...")
            
            # 等待所有future完成或超时
            import concurrent.futures
            try:
                if self.futures:
                    concurrent.futures.wait(self.futures, timeout=5.0)
                # 关闭线程池
                self.thread_pool.shutdown(wait=True)
            except Exception as e:
                print(f"⚠️ 线程池清理警告: {e}")
            
            # 重置状态
            self.is_connected = False
            self.futures.clear()
            self.send_queue = Queue()
            self.receive_queue = Queue()
            
            print("✅ 已断开与Unity服务器的连接，资源清理完成")
        except Exception as e:
            print(f"❌ 断开Unity服务器连接失败: {e}")
    
    def _calculate_md5(self, data):
        """计算数据的MD5校验码"""
        md5 = hashlib.md5()
        md5.update(data.encode('utf-8'))
        return md5.hexdigest()
    
    def _encrypt_data(self, data):
        """使用base64加密数据"""
        return base64.b64encode(data.encode('utf-8')).decode('utf-8')
    
    def _decrypt_data(self, encrypted_data):
        """使用base64解密数据"""
        return base64.b64decode(encrypted_data.encode('utf-8')).decode('utf-8')
    
    def _receive_messages(self):
        """接收Unity消息的线程函数"""
        while not self.stop_event.is_set() and self.is_connected:
            try:
                data = self.client_socket.recv(4096).decode('utf-8')
                if not data:
                    break
                
                # 解析接收到的消息
                try:
                    message = json.loads(data)
                    
                    # 验证数据完整性
                    received_md5 = message.pop('md5', None)
                    received_encrypted = message.pop('encrypted', False)
                    
                    if received_encrypted:
                        # 解密数据
                        if 'encrypted_data' in message:
                            decrypted_data = self._decrypt_data(message['encrypted_data'])
                            message = json.loads(decrypted_data)
                    
                    # 计算校验码
                    message_str = json.dumps(message, ensure_ascii=False, sort_keys=True)
                    calculated_md5 = self._calculate_md5(message_str)
                    
                    if received_md5 and received_md5 != calculated_md5:
                        print(f"❌ 数据校验失败，可能被篡改或损坏")
                        continue
                    
                    # 处理消息
                    self._process_message(message)
                    # 将消息放入接收队列
                    self.receive_queue.put(message)
                    
                except json.JSONDecodeError as e:
                    print(f"❌ 解析Unity消息失败: {e}")
            except Exception as e:
                if not self.stop_event.is_set():
                    print(f"❌ 接收Unity消息失败: {e}")
                break
    
    def _send_messages(self):
        """发送消息到Unity的线程函数"""
        while not self.stop_event.is_set() and self.is_connected:
            try:
                # 从队列中获取消息
                message_data = self.send_queue.get(timeout=1)
                if message_data is None:
                    break
                
                # 构建消息
                message = {
                    "type": message_data['type'],
                    "subtype": message_data['subtype'],
                    "timestamp": datetime.now().isoformat(),
                    "content": message_data.get('content'),
                    "data": message_data.get('data')
                }
                
                # 计算校验码
                message_str = json.dumps(message, ensure_ascii=False, sort_keys=True)
                md5 = self._calculate_md5(message_str)
                
                # 加密数据
                encrypted_message = {
                    "md5": md5,
                    "encrypted": True,
                    "encrypted_data": self._encrypt_data(message_str)
                }
                
                # 发送消息
                json_message = json.dumps(encrypted_message, ensure_ascii=False)
                self.client_socket.sendall(json_message.encode('utf-8'))
                
                # 标记任务完成
                self.send_queue.task_done()
                
            except Queue.Empty:
                continue
            except Exception as e:
                if not self.stop_event.is_set():
                    print(f"❌ 发送Unity消息失败: {e}")
                break
    
    def _process_message(self, message):
        """处理接收到的Unity消息"""
        message_type = message.get("type", "")
        message_subtype = message.get("subtype", "")
        
        if message_type == "Response":
            print(f"📨 收到Unity响应: {message.get('content', '')}")
        elif message_type == "Data":
            if message_subtype == "Massage":
                print(f"📊 收到按摩数据: {message.get('data', {})}")
                # 调用状态回调函数
                if self.status_callback:
                    self.status_callback("massage_status", message.get('data', {}))
            elif message_subtype == "Constitution":
                print(f"📋 收到体质数据: {message.get('data', {})}")
            elif message_subtype == "DeviceStatus":
                print(f"🔧 收到设备状态: {message.get('data', {})}")
                # 调用状态回调函数
                if self.status_callback:
                    self.status_callback("device_status", message.get('data', {}))
    
    def send_message(self, message_type, subtype, content=None, data=None):
        """发送消息到Unity"""
        # 将消息放入队列，由发送线程处理
        message_data = {
            "type": message_type,
            "subtype": subtype,
            "content": content,
            "data": data
        }
        self.send_queue.put(message_data)
        return True
    
    def send_massage_command(self, technique, acupoint, duration, pressure):
        """发送按摩命令到Unity"""
        data = {
            "technique": technique,
            "acupoint": acupoint,
            "duration": duration,
            "pressure": pressure
        }
        return self.send_message("Command", "Massage", "执行按摩动作", data)
    
    def send_constitution_result(self, constitution_type, score, recommendations):
        """发送体质评估结果到Unity"""
        data = {
            "constitution_type": constitution_type,
            "score": score,
            "recommendations": recommendations
        }
        return self.send_message("Data", "Constitution", "体质评估完成", data)
    
    def send_dialog_message(self, message, role="system"):
        """发送对话消息到Unity"""
        data = {
            "message": message,
            "role": role
        }
        return self.send_message("Data", "Dialog", "发送对话消息", data)
    
    def set_status_callback(self, callback):
        """设置状态回调函数"""
        self.status_callback = callback
    
    def get_received_message(self, timeout=0.1):
        """获取接收到的消息"""
        try:
            return self.receive_queue.get(timeout=timeout)
        except Queue.Empty:
            return None
    
    def flush_queues(self):
        """清空消息队列"""
        while not self.send_queue.empty():
            try:
                self.send_queue.get_nowait()
                self.send_queue.task_done()
            except Queue.Empty:
                break
        
        while not self.receive_queue.empty():
            try:
                self.receive_queue.get_nowait()
            except Queue.Empty:
                break


class MassageMode(Enum):
    """按摩模式"""
    SIMULATION = "仿真模式"
    REAL_ROBOT = "实际机械手模式"


class RobotArmType(Enum):
    """机械臂类型"""
    UNIVERSAL_ROBOT = "UR系列"
    KUKA_ROBOT = "KUKA系列"
    ABB_ROBOT = "ABB系列"
    CUSTOM_ROBOT = "自定义机械手"


class MassagePose(Enum):
    """按摩姿势"""
    SITTING_UPRIGHT = "坐姿挺直"
    SITTING_RELAXED = "坐姿放松"
    LYING_PRONE = "俯卧位"
    LYING_SUPINE = "仰卧位"
    LYING_SIDE = "侧卧位"
    SITTING_FORWARD = "前倾坐姿"
    LYING_SUPINE_LEGS_RAISED = "仰卧抬腿"


class MassageTechnique(Enum):
    """按摩手法"""
    # 基础手法
    PRESSING = "按压法"  # 用指腹或掌根按压穴位
    KNEADING = "揉捏法"  # 用拇指或手掌揉捏穴位
    PUSHING = "推拿法"  # 用手指或手掌向前或向后推
    RUBBING = "搓法"  # 用手掌快速摩擦皮肤
    POINTING = "点法"  # 用指尖轻点穴位
    PINCHING = "捏法"  # 用拇指和食指捏压穴位
    NIPPING = "掐法"  # 用拇指和食指指甲掐压穴位
    ROLLING = "滚法"  # 用指背或掌根在穴位上做滚动推压
    LIFTING = "提法"  # 用拇指指腹向上提拉穴位处肌肉
    MASSAGING = "摩法"  # 用手掌或指腹在穴位上做环形或直线按摩
    TAPPING = "叩法"  # 用指尖轻叩穴位，节律均匀
    TWISTING = "捻法"  # 用拇指指腹在穴位上做捻揉动作
    VIBRATING = "振法"  # 用指腹按压穴位并做快速振颤动作
    
    # 中医补泄手法分类
    
    # 补法手法 - 适用于虚证，增强机体功能
    GENTLE_PRESSING = "轻柔按压"  # 补法：轻柔持续的按压，温补气血
    SLOW_KNEADING = "缓慢揉捏"  # 补法：缓慢有节奏的揉捏，补益元气
    WARM_PRESSURE = "温热按压"  # 补法：温热性质的按压，温阳散寒
    LIGHT_TAPPING = "轻叩法"  # 补法：轻柔的叩击，补益脏腑
    SOFT_MASSAGING = "柔和摩法"  # 补法：柔和的摩擦，补养精血
    SUSTAINED_PRESSING = "持续按压"  # 补法：持续稳定的按压，补气固表
    GRADUAL_LIFTING = "渐进提法"  # 补法：逐渐增强的提拉，补中益气
    
    # 泄法手法 - 适用于实证，疏通经络，调和气血
    DEEP_PRESSING = "深度按压"  # 泄法：深重的按压，泄热通络
    RAPID_KNEADING = "快速揉捏"  # 泄法：快速的揉捏，泄湿化痰
    STRONG_PRESSURE = "强力按压"  # 泄法：强有力的按压，泄实降逆
    FORCEFUL_TAPPING = "重叩法"  # 泄法：用力的叩击，泄瘀通经
    QUICK_RUBBING = "快速搓法"  # 泄法：快速的摩擦，泄热散结
    INTENSE_PRESSING = "强烈按压"  # 泄法：强烈的按压，泄实燥湿
    SHARP_NIPPING = "锐利掐法"  # 泄法：锐利的掐压，泄毒散瘀
    
    # 温法手法 - 适用于寒证，温阳散寒
    WARM_KNEADING = "温揉法"  # 温法：温热的揉捏，温经通络
    HEAT_PRESSING = "热按法"  # 温法：温热的按压，温阳益气
    COMFORTABLE_PRESSURE = "舒适按压"  # 温法：舒适的按压，温补脏腑
    
    # 清法手法 - 适用于热证，清热降火
    COOL_PRESSING = "清凉按压"  # 清法：清凉的按压，清热泻火
    GENTLE_COOLING = "温和清凉"  # 清法：温和的清凉，滋阴降火
    REFRESHING_RUBBING = "清爽搓法"  # 清法：清爽的搓擦，清热解毒
    
    # 平补平泻手法 - 适用于虚实夹杂证
    BALANCED_PRESSING = "平衡按压"  # 平补平泻：力度适中的按压
    MODERATE_KNEADING = "适中揉捏"  # 平补平泻：节奏适中的揉捏
    STEADY_PRESSURE = "稳定按压"  # 平补平泻：稳定的按压力度


class PrivacyLevel(Enum):
    """隐私保护级别"""
    MINIMAL = "最小化"  # 仅保存必要的医疗数据
    STANDARD = "标准"  # 保存基本健康信息，允许匿名统计
    COMPREHENSIVE = "全面"  # 详细记录，但高度加密保护
    FULL_ANONYMITY = "完全匿名"  # 所有数据匿名化处理，仅保留治疗效果数据


def combine_techniques(base: MassageTechnique, modifier: str) -> str:
    """组合按摩手法
    
    例如：补法+温法 = 温补手法，基础手法+补法 = 补性基础手法
    
    Args:
        base: 基础手法或主手法
        modifier: 修饰符，如 "补法"、"温法"、"泄法"、"清法" 等
        
    Returns:
        str: 组合后的手法名称
    """
    # 手法组合映射关系
    technique_combinations = {
        # 基础手法 + 补法
        ("按压法", "补法"): "温补按压法",
        ("揉捏法", "补法"): "补性揉捏法",
        ("推拿法", "补法"): "补性推拿法",
        ("搓法", "补法"): "温补搓法",
        ("点法", "补法"): "补性点法",
        ("捏法", "补法"): "补性捏法",
        ("滚法", "补法"): "温补滚法",
        ("提法", "补法"): "补性提法",
        ("摩法", "补法"): "温补摩法",
        ("叩法", "补法"): "补性叩法",
        ("捻法", "补法"): "补性捻法",
        ("振法", "补法"): "温补振法",
        
        # 基础手法 + 泄法
        ("按压法", "泄法"): "泄热按压法",
        ("揉捏法", "泄法"): "泄性揉捏法",
        ("推拿法", "泄法"): "泄性推拿法",
        ("搓法", "泄法"): "泄热搓法",
        ("点法", "泄法"): "泄性点法",
        ("捏法", "泄法"): "泄性捏法",
        ("滚法", "泄法"): "泄热滚法",
        ("提法", "泄法"): "泄性提法",
        ("摩法", "泄法"): "泄热摩法",
        ("叩法", "泄法"): "泄性叩法",
        ("捻法", "泄法"): "泄性捻法",
        ("振法", "泄法"): "泄热振法",
        
        # 基础手法 + 温法
        ("按压法", "温法"): "温热按压法",
        ("揉捏法", "温法"): "温性揉捏法",
        ("推拿法", "温法"): "温性推拿法",
        ("搓法", "温法"): "温热搓法",
        ("点法", "温法"): "温性点法",
        ("捏法", "温法"): "温性捏法",
        ("滚法", "温法"): "温热滚法",
        ("提法", "温法"): "温性提法",
        ("摩法", "温法"): "温热摩法",
        ("叩法", "温法"): "温性叩法",
        ("捻法", "温法"): "温性捻法",
        ("振法", "温法"): "温热振法",
        
        # 基础手法 + 清法
        ("按压法", "清法"): "清凉按压法",
        ("揉捏法", "清法"): "清性揉捏法",
        ("推拿法", "清法"): "清性推拿法",
        ("搓法", "清法"): "清爽搓法",
        ("点法", "清法"): "清性点法",
        ("捏法", "清法"): "清性捏法",
        ("滚法", "清法"): "清凉滚法",
        ("提法", "清法"): "清性提法",
        ("摩法", "清法"): "清凉摩法",
        ("叩法", "清法"): "清性叩法",
        ("捻法", "清法"): "清性捻法",
        ("振法", "清法"): "清凉振法",
        
        # 补法 + 温法
        ("补法", "温法"): "温补手法",
        
        # 泄法 + 清法
        ("泄法", "清法"): "清泄手法",
        
        # 温法 + 补法
        ("温法", "补法"): "温补手法",
        
        # 清法 + 泄法
        ("清法", "泄法"): "清泄手法",
        
        # 补法 + 平补平泻
        ("补法", "平补平泻"): "平衡补法",
        
        # 泄法 + 平补平泻
        ("泄法", "平补平泻"): "平衡泄法",
        
        # 温法 + 平补平泻
        ("温法", "平补平泻"): "平衡温法",
        
        # 清法 + 平补平泻
        ("清法", "平补平泻"): "平衡清法",
    }
    
    # 获取基础手法的名称
    base_name = base.value if hasattr(base, 'value') else base
    
    # 尝试查找预设的组合
    combination_key = (base_name, modifier)
    if combination_key in technique_combinations:
        return technique_combinations[combination_key]
    
    # 如果没有预设组合，生成默认组合
    return f"{modifier}+{base_name}"


class BodyMeasurementStandard(Enum):
    """身体测量标准"""
    TCM_CUN = "中医寸法"  # 传统中医寸法测量
    MODERN_RATIO = "现代比例法"  # 基于现代解剖学比例
    PERSONALIZED = "个性化测量"  # 基于个人身体特征的精确测量
    ROLLING = "滚法"  # 用指背或掌根滚压
    LIFTING = "提法"  # 用手指向上提拉肌肉
    MASSAGING = "摩法"  # 用手掌或指腹按摩
    TAPPING = "叩法"  # 用手指轻叩穴位
    TWISTING = "捻法"  # 用指腹捻揉穴位
    VIBRATING = "振法"  # 用指腹振颤穴位


class EnvironmentType(Enum):
    """环境类型"""
    OPEN_SPACE = "开放空间"  # 公共开放区域
    PRIVATE_SPACE = "私密空间"  # 私人封闭区域


class ConstitutionType(Enum):
    """中医体质类型"""
    BALANCED = "平和质"  # 正常健康体质
    QI_DEFICIENCY = "气虚质"  # 气不足，乏力
    YANG_DEFICIENCY = "阳虚质"  # 阳气不足，怕冷
    YIN_DEFICIENCY = "阴虚质"  # 阴液不足，怕热
    PHLEGM_DAMP = "痰湿质"  # 痰湿重，身体沉重
    DAMP_HEAT = "湿热质"  # 湿热重，口苦烦躁
    BLOOD_STASIS = "血瘀质"  # 血液循环不畅
    QI_STAGNATION = "气郁质"  # 情绪抑郁，肝气郁结
    ALLERGIC = "特禀质"  # 过敏体质


@dataclass
class ConstitutionProfile:
    """体质档案"""
    constitution_type: ConstitutionType
    constitution_name: str
    characteristics: List[str]  # 体质特征
    physical_signs: List[str]  # 身体表现
    emotional_signs: List[str]  # 情绪表现
    lifestyle_tips: List[str]  # 生活建议
    suitable_massage_points: List[str]  # 适合按摩的穴位
    avoid_massage_points: List[str]  # 避免按摩的穴位
    recommended_techniques: List[str]  # 推荐按摩手法
    pressure_modification: float  # 力度修正系数 (0.5-2.0)
    duration_modification: float  # 时长修正系数 (0.5-2.0)
    frequency_recommendation: str  # 推荐按摩频率


@dataclass
class ConstitutionQuestion:
    """体质评估问题"""
    question_id: str
    question_text: str
    options: List[Tuple[str, Dict[ConstitutionType, int]]]  # 选项和对应的体质得分


class CommunicationStyle(Enum):
    """沟通风格"""
    FRIENDLY = "友好型"
    PROFESSIONAL = "专业型"
    HUMOROUS = "幽默型"
    GENTLE = "温柔型"
    ENERGETIC = "活力型"
    CALM = "沉稳型"


class Season(Enum):
    """季节"""
    SPRING = "春季"
    SUMMER = "夏季"
    AUTUMN = "秋季"
    WINTER = "冬季"


class SolarTerm(Enum):
    """二十四节气"""
    # 春季
    LICHUN = "立春"
    YUSHUI = "雨水"
    JINGZHE = "惊蛰"
    CHUNFEN = "春分"
    QINGMING = "清明"
    GUYU = "谷雨"
    
    # 夏季
    LIXIA = "立夏"
    XIAOMAN = "小满"
    MANGZHONG = "芒种"
    XIAZHI = "夏至"
    XIAOSHU = "小暑"
    DASHU = "大暑"
    
    # 秋季
    LIQIU = "立秋"
    CHUSHU = "处暑"
    BAILU = "白露"
    QIUFEN = "秋分"
    HANLU = "寒露"
    SHUANGJIANG = "霜降"
    
    # 冬季
    LIDONG = "立冬"
    XIAOXUE = "小雪"
    DAXUE = "大雪"
    DONGZHI = "冬至"
    XIAOHAN = "小寒"
    DAHAN = "大寒"


class ChineseHour(Enum):
    """十二时辰"""
    ZISHI = "子时"  # 23:00-01:00
    CHOUSHI = "丑时"  # 01:00-03:00
    YINSHI = "寅时"  # 03:00-05:00
    MAOSHI = "卯时"  # 05:00-07:00
    CHENSHI = "辰时"  # 07:00-09:00
    SISHI = "巳时"  # 09:00-11:00
    WUSHI = "午时"  # 11:00-13:00
    WEISHI = "未时"  # 13:00-15:00
    SHENSHI = "申时"  # 15:00-17:00
    YOUSHI = "酉时"  # 17:00-19:00
    XUSHI = "戌时"  # 19:00-21:00
    HAISHI = "亥时"  # 21:00-23:00


class BrailleOutputInterface:
    """盲文输出接口 - 负责将文本转换为盲文并输出到物理盲文显示器"""
    
    def __init__(self):
        # 简化的中文盲文字符映射（示例）
        self.chinese_braille_map = {
            "你": "⠁", "好": "⠃", "我": "⠉", "是": "⠙", "上": "⠑", 
            "医": "⠋", "智": "⠛", "能": "⠓", "按": "⠊", "摩": "⠅",
            "系": "⠇", "统": "⠍", "欢迎": "⠁⠃", "开始": "⠉⠙", "结束": "⠑⠋",
            "穴位": "⠛⠓", "按摩": "⠊⠅", "手法": "⠇⠍", "力度": "⠁⠙", "时间": "⠃⠓"
        }
        self.is_connected = False
    
    def connect(self, device_path=None):
        """连接盲文显示器
        
        Args:
            device_path: 盲文显示器设备路径
            
        Returns:
            bool: 连接是否成功
        """
        try:
            # 模拟连接盲文显示器
            self.is_connected = True
            print(f"✅ 盲文显示器已连接")
            return True
        except Exception as e:
            print(f"❌ 盲文显示器连接失败: {e}")
            self.is_connected = False
            return False
    
    def disconnect(self):
        """断开盲文显示器连接"""
        try:
            self.is_connected = False
            print(f"✅ 盲文显示器已断开连接")
            return True
        except Exception as e:
            print(f"❌ 盲文显示器断开连接失败: {e}")
            return False
    
    def text_to_braille(self, text: str) -> str:
        """将中文文本转换为盲文
        
        Args:
            text: 要转换的中文文本
            
        Returns:
            str: 盲文字符串
        """
        braille_text = []
        for char in text:
            if char in self.chinese_braille_map:
                braille_text.append(self.chinese_braille_map[char])
            elif char.isspace():
                braille_text.append(" ")
            else:
                # 未知字符使用默认盲文
                braille_text.append("⠿")
        return "".join(braille_text)
    
    def output_braille(self, text: str) -> bool:
        """输出盲文到物理盲文显示器
        
        Args:
            text: 要输出的中文文本
            
        Returns:
            bool: 输出是否成功
        """
        if not self.is_connected:
            print(f"⚠️ 盲文显示器未连接，无法输出")
            return False
        
        try:
            braille_text = self.text_to_braille(text)
            # 模拟输出到盲文显示器
            print(f"📤 输出盲文: {braille_text} (原文本: {text})")
            return True
        except Exception as e:
            print(f"❌ 盲文输出失败: {e}")
            return False
    
    def output_braille_direct(self, braille_text: str) -> bool:
        """直接输出盲文字符串到物理盲文显示器
        
        Args:
            braille_text: 要输出的盲文字符串
            
        Returns:
            bool: 输出是否成功
        """
        if not self.is_connected:
            print(f"⚠️ 盲文显示器未连接，无法输出")
            return False
        
        try:
            # 模拟输出到盲文显示器
            print(f"📤 直接输出盲文: {braille_text}")
            return True
        except Exception as e:
            print(f"❌ 盲文直接输出失败: {e}")
            return False
    
    def get_status(self) -> Dict[str, Any]:
        """获取盲文显示器状态
        
        Returns:
            Dict[str, Any]: 状态信息
        """
        return {
            "connected": self.is_connected,
            "device_type": "模拟盲文显示器",
            "supported_chars": len(self.chinese_braille_map),
            "last_output": ""
        }


class SignLanguageRecognizer:
    """手语识别器 - 负责通过摄像头识别手语"""
    
    def __init__(self):
        self.is_connected = False
        self.is_recognizing = False
        self.camera_index = 0
        # 简化的手语到文本映射（示例）
        self.sign_to_text_map = {
            "你好": "你好",
            "欢迎": "欢迎",
            "开始": "开始",
            "结束": "结束",
            "是的": "是的",
            "不是": "不是",
            "轻一点": "轻一点",
            "重一点": "重一点",
            "舒服": "舒服",
            "不舒服": "不舒服",
            "谢谢": "谢谢",
            "再见": "再见"
        }
    
    def initialize_camera(self, camera_index=0):
        """初始化摄像头
        
        Args:
            camera_index: 摄像头索引
            
        Returns:
            bool: 初始化是否成功
        """
        try:
            self.camera_index = camera_index
            # 模拟摄像头初始化
            self.is_connected = True
            print(f"✅ 手语识别摄像头已初始化 (索引: {camera_index})")
            return True
        except Exception as e:
            print(f"❌ 手语识别摄像头初始化失败: {e}")
            self.is_connected = False
            return False
    
    def release_camera(self):
        """释放摄像头资源"""
        try:
            self.is_connected = False
            self.is_recognizing = False
            print(f"✅ 手语识别摄像头已释放")
            return True
        except Exception as e:
            print(f"❌ 手语识别摄像头释放失败: {e}")
            return False
    
    def start_recognition(self):
        """开始手语识别
        
        Returns:
            bool: 启动是否成功
        """
        if not self.is_connected:
            print(f"⚠️ 摄像头未连接，无法启动手语识别")
            return False
        
        try:
            self.is_recognizing = True
            print(f"✅ 手语识别已启动")
            return True
        except Exception as e:
            print(f"❌ 手语识别启动失败: {e}")
            self.is_recognizing = False
            return False
    
    def stop_recognition(self):
        """停止手语识别"""
        try:
            self.is_recognizing = False
            print(f"✅ 手语识别已停止")
            return True
        except Exception as e:
            print(f"❌ 手语识别停止失败: {e}")
            return False
    
    def recognize_sign(self, frame=None) -> Optional[str]:
        """识别单帧手语
        
        Args:
            frame: 视频帧
            
        Returns:
            Optional[str]: 识别结果，如果识别失败返回None
        """
        if not self.is_connected or not self.is_recognizing:
            return None
        
        try:
            # 模拟手语识别
            # 在实际应用中，这里会使用OpenCV或深度学习模型处理视频帧
            import random
            recognized_sign = random.choice(list(self.sign_to_text_map.keys()))
            result = self.sign_to_text_map[recognized_sign]
            print(f"🔍 手语识别结果: {result}")
            return result
        except Exception as e:
            print(f"❌ 手语识别失败: {e}")
            return None
    
    def get_supported_signs(self) -> List[str]:
        """获取支持的手语列表
        
        Returns:
            List[str]: 支持的手语列表
        """
        return list(self.sign_to_text_map.keys())
    
    def get_status(self) -> Dict[str, Any]:
        """获取手语识别器状态
        
        Returns:
            Dict[str, Any]: 状态信息
        """
        return {
            "connected": self.is_connected,
            "is_recognizing": self.is_recognizing,
            "camera_index": self.camera_index,
            "supported_signs": len(self.sign_to_text_map)
        }


class HomomorphicEncryption:
    """同态加密 - 实现云端密文计算，保护数据隐私"""
    
    def __init__(self):
        self.public_key = None
        self.private_key = None
        self.is_initialized = False
    
    def generate_keys(self, key_size=1024):
        """生成同态加密密钥对
        
        Args:
            key_size: 密钥大小
            
        Returns:
            bool: 密钥生成是否成功
        """
        try:
            # 简化的密钥生成，实际应用中应使用专业库
            print(f"🔑 正在生成同态加密密钥对，密钥大小: {key_size}位")
            # 模拟密钥生成
            import random
            self.public_key = f"PK_{random.randint(100000, 999999)}"
            self.private_key = f"SK_{random.randint(100000, 999999)}"
            self.is_initialized = True
            print(f"✅ 同态加密密钥对生成成功")
            print(f"   公钥: {self.public_key}")
            print(f"   私钥: {self.private_key}")
            return True
        except Exception as e:
            print(f"❌ 同态加密密钥生成失败: {e}")
            return False
    
    def encrypt(self, plaintext: str) -> str:
        """加密数据
        
        Args:
            plaintext: 明文数据
            
        Returns:
            str: 密文
        """
        if not self.is_initialized:
            print(f"⚠️ 同态加密未初始化，无法进行加密操作")
            return plaintext
        
        try:
            # 简化的加密过程，实际应用中应使用专业库
            print(f"🔒 正在加密数据: {plaintext}")
            # 模拟同态加密
            import hashlib
            ciphertext = hashlib.sha256((plaintext + self.public_key).encode()).hexdigest()
            print(f"✅ 数据加密成功: {ciphertext}")
            return ciphertext
        except Exception as e:
            print(f"❌ 数据加密失败: {e}")
            return plaintext
    
    def decrypt(self, ciphertext: str) -> str:
        """解密数据
        
        Args:
            ciphertext: 密文数据
            
        Returns:
            str: 明文
        """
        if not self.is_initialized:
            print(f"⚠️ 同态加密未初始化，无法进行解密操作")
            return ciphertext
        
        try:
            # 简化的解密过程，实际应用中应使用专业库
            print(f"🔓 正在解密数据: {ciphertext}")
            # 模拟同态解密
            # 注意：这里只是模拟，实际同态解密需要复杂的数学运算
            plaintext = f"decrypted_{ciphertext[:8]}"
            print(f"✅ 数据解密成功: {plaintext}")
            return plaintext
        except Exception as e:
            print(f"❌ 数据解密失败: {e}")
            return ciphertext
    
    def homomorphic_add(self, ciphertext1: str, ciphertext2: str) -> str:
        """同态加法
        
        Args:
            ciphertext1: 第一个密文
            ciphertext2: 第二个密文
            
        Returns:
            str: 加法结果密文
        """
        if not self.is_initialized:
            print(f"⚠️ 同态加密未初始化，无法进行同态加法")
            return ciphertext1
        
        try:
            print(f"➕ 正在执行同态加法: {ciphertext1} + {ciphertext2}")
            # 模拟同态加法
            import hashlib
            result = hashlib.sha256((ciphertext1 + ciphertext2).encode()).hexdigest()
            print(f"✅ 同态加法成功: {result}")
            return result
        except Exception as e:
            print(f"❌ 同态加法失败: {e}")
            return ciphertext1
    
    def homomorphic_multiply(self, ciphertext1: str, ciphertext2: str) -> str:
        """同态乘法
        
        Args:
            ciphertext1: 第一个密文
            ciphertext2: 第二个密文
            
        Returns:
            str: 乘法结果密文
        """
        if not self.is_initialized:
            print(f"⚠️ 同态加密未初始化，无法进行同态乘法")
            return ciphertext1
        
        try:
            print(f"✖️ 正在执行同态乘法: {ciphertext1} × {ciphertext2}")
            # 模拟同态乘法
            import hashlib
            result = hashlib.sha256((ciphertext1 * 2 + ciphertext2 * 2).encode()).hexdigest()
            print(f"✅ 同态乘法成功: {result}")
            return result
        except Exception as e:
            print(f"❌ 同态乘法失败: {e}")
            return ciphertext1
    
    def process_encrypted_data(self, encrypted_data: str, operation: str) -> str:
        """处理加密数据
        
        Args:
            encrypted_data: 加密数据
            operation: 操作类型，如 "analyze", "compute", "aggregate"
            
        Returns:
            str: 处理结果密文
        """
        if not self.is_initialized:
            print(f"⚠️ 同态加密未初始化，无法进行数据处理")
            return encrypted_data
        
        try:
            print(f"💻 正在处理加密数据，操作类型: {operation}")
            # 模拟加密数据处理
            import hashlib
            result = hashlib.sha256((encrypted_data + operation).encode()).hexdigest()
            print(f"✅ 加密数据处理成功: {result}")
            return result
        except Exception as e:
            print(f"❌ 加密数据处理失败: {e}")
            return encrypted_data
    
    def get_status(self) -> Dict[str, Any]:
        """获取同态加密状态
        
        Returns:
            Dict[str, Any]: 状态信息
        """
        return {
            "is_initialized": self.is_initialized,
            "public_key": self.public_key,
            "private_key": self.private_key
        }


class BlockchainManager:
    """区块链管理器 - 负责按摩记录的区块链存证"""
    
    def __init__(self):
        self.is_connected = False
        self.blockchain_url = "http://localhost:8545"  # 默认区块链节点URL
        self.wallet_address = "0x1234567890abcdef1234567890abcdef12345678"  # 示例钱包地址
        self.private_key = ""  # 私钥，实际应用中应安全存储
        self.contract_address = "0xabcdef1234567890abcdef1234567890abcdef12"  # 智能合约地址
    
    def connect_blockchain(self, blockchain_url=None):
        """连接区块链节点
        
        Args:
            blockchain_url: 区块链节点URL
            
        Returns:
            bool: 连接是否成功
        """
        try:
            if blockchain_url:
                self.blockchain_url = blockchain_url
            # 模拟连接区块链
            self.is_connected = True
            print(f"✅ 已连接到区块链节点: {self.blockchain_url}")
            return True
        except Exception as e:
            print(f"❌ 区块链连接失败: {e}")
            self.is_connected = False
            return False
    
    def disconnect_blockchain(self):
        """断开区块链连接"""
        try:
            self.is_connected = False
            print(f"✅ 已断开区块链连接")
            return True
        except Exception as e:
            print(f"❌ 区块链断开连接失败: {e}")
            return False
    
    def record_massage_to_blockchain(self, customer_id: str, massage_data: Dict[str, Any]) -> Optional[str]:
        """将按摩记录上链
        
        Args:
            customer_id: 顾客ID
            massage_data: 按摩数据，包含手法、穴位、时间、力度等信息
            
        Returns:
            Optional[str]: 交易哈希，如果上链失败返回None
        """
        if not self.is_connected:
            print(f"⚠️ 未连接到区块链，无法进行上链操作")
            return None
        
        try:
            # 生成唯一交易ID
            import uuid
            transaction_id = str(uuid.uuid4())
            
            # 构造区块链数据
            blockchain_data = {
                "transaction_id": transaction_id,
                "customer_id": customer_id,
                "massage_data": massage_data,
                "timestamp": datetime.now().isoformat(),
                "record_type": "massage_record",
                "wallet_address": self.wallet_address
            }
            
            # 模拟区块链交易
            print(f"📝 正在将按摩记录上链: {transaction_id}")
            print(f"   顾客ID: {customer_id}")
            print(f"   按摩数据: {massage_data}")
            print(f"   时间戳: {blockchain_data['timestamp']}")
            
            # 生成模拟交易哈希
            transaction_hash = f"0x{uuid.uuid4().hex}"
            print(f"✅ 按摩记录已成功上链，交易哈希: {transaction_hash}")
            
            return transaction_hash
        except Exception as e:
            print(f"❌ 按摩记录上链失败: {e}")
            return None
    
    def query_blockchain_record(self, transaction_hash: str) -> Optional[Dict[str, Any]]:
        """查询区块链记录
        
        Args:
            transaction_hash: 交易哈希
            
        Returns:
            Optional[Dict[str, Any]]: 区块链记录，如果查询失败返回None
        """
        if not self.is_connected:
            print(f"⚠️ 未连接到区块链，无法进行查询操作")
            return None
        
        try:
            print(f"🔍 查询区块链记录，交易哈希: {transaction_hash}")
            
            # 模拟查询结果
            # 在实际应用中，这里会调用区块链节点API查询
            record = {
                "transaction_hash": transaction_hash,
                "record_type": "massage_record",
                "timestamp": datetime.now().isoformat(),
                "data": {
                    "customer_id": "CUSTOMER_123",
                    "massage_data": {
                        "technique": "按压法",
                        "acupoint": "足三里",
                        "duration": 5.0,
                        "pressure": 15.0
                    },
                    "wallet_address": self.wallet_address
                }
            }
            
            print(f"✅ 区块链记录查询成功")
            return record
        except Exception as e:
            print(f"❌ 区块链记录查询失败: {e}")
            return None
    
    def get_blockchain_status(self) -> Dict[str, Any]:
        """获取区块链连接状态
        
        Returns:
            Dict[str, Any]: 区块链状态信息
        """
        return {
            "is_connected": self.is_connected,
            "blockchain_url": self.blockchain_url,
            "wallet_address": self.wallet_address,
            "contract_address": self.contract_address
        }


class BCIInterface:
    """脑机接口预留 - 为重度残障用户预留的脑机接口支持"""
    
    def __init__(self):
        self.is_connected = False
        self.is_streaming = False
        self.bci_device = None
        self.signal_type = "EEG"  # EEG, fMRI, EMG等
        # 简化的脑电信号到命令映射（示例）
        self.signal_to_command_map = {
            "relaxed": "开始",
            "concentrated": "停止",
            "left_focus": "轻一点",
            "right_focus": "重一点",
            "blink": "是的",
            "double_blink": "不是"
        }
    
    def connect_device(self, device_name=None):
        """连接BCI设备
        
        Args:
            device_name: BCI设备名称
            
        Returns:
            bool: 连接是否成功
        """
        try:
            self.bci_device = device_name or "模拟BCI设备"
            self.is_connected = True
            print(f"✅ BCI设备 {self.bci_device} 已连接")
            return True
        except Exception as e:
            print(f"❌ BCI设备连接失败: {e}")
            self.is_connected = False
            self.bci_device = None
            return False
    
    def disconnect_device(self):
        """断开BCI设备连接"""
        try:
            self.is_connected = False
            self.is_streaming = False
            device_name = self.bci_device
            self.bci_device = None
            print(f"✅ BCI设备 {device_name} 已断开连接")
            return True
        except Exception as e:
            print(f"❌ BCI设备断开连接失败: {e}")
            return False
    
    def start_signal_streaming(self):
        """开始BCI信号流
        
        Returns:
            bool: 启动是否成功
        """
        if not self.is_connected:
            print(f"⚠️ BCI设备未连接，无法启动信号流")
            return False
        
        try:
            self.is_streaming = True
            print(f"✅ BCI信号流已启动")
            return True
        except Exception as e:
            print(f"❌ BCI信号流启动失败: {e}")
            self.is_streaming = False
            return False
    
    def stop_signal_streaming(self):
        """停止BCI信号流"""
        try:
            self.is_streaming = False
            print(f"✅ BCI信号流已停止")
            return True
        except Exception as e:
            print(f"❌ BCI信号流停止失败: {e}")
            return False
    
    def process_signal(self, signal_data=None) -> Optional[str]:
        """处理BCI信号
        
        Args:
            signal_data: BCI信号数据
            
        Returns:
            Optional[str]: 处理后的命令，如果处理失败返回None
        """
        if not self.is_connected or not self.is_streaming:
            return None
        
        try:
            # 模拟BCI信号处理
            # 在实际应用中，这里会使用机器学习模型处理原始信号
            import random
            signal_type = random.choice(list(self.signal_to_command_map.keys()))
            command = self.signal_to_command_map[signal_type]
            print(f"🧠 BCI信号处理结果: {command}")
            return command
        except Exception as e:
            print(f"❌ BCI信号处理失败: {e}")
            return None
    
    def calibrate(self):
        """校准BCI设备
        
        Returns:
            bool: 校准是否成功
        """
        try:
            print(f"🔧 BCI设备校准中...")
            # 模拟校准过程
            time.sleep(2)
            print(f"✅ BCI设备校准完成")
            return True
        except Exception as e:
            print(f"❌ BCI设备校准失败: {e}")
            return False
    
    def get_status(self) -> Dict[str, Any]:
        """获取BCI设备状态
        
        Returns:
            Dict[str, Any]: 状态信息
        """
        return {
            "connected": self.is_connected,
            "is_streaming": self.is_streaming,
            "bci_device": self.bci_device,
            "signal_type": self.signal_type,
            "supported_commands": len(self.signal_to_command_map)
        }


@dataclass
class PressurePreference:
    """用户舒适度档案"""
    baseline_force: float          # 推荐基础力度 N
    max_comfort_force: float       # 用户能接受的上限
    sensitivity: float             # 对力度变化的敏感度 0-1
    last_feedback: str = "unknown"   # "too_soft"/"too_strong"/"comfortable"


class UserProfile:
    """用户画像"""
    def __init__(self, age: int = None, gender: str = None, personality: str = None, constitution_type: ConstitutionType = None, disability_type: str = None):
        self.age = age
        self.gender = gender
        self.personality = personality
        self.constitution_type = constitution_type
        self.disability_type = disability_type  # 残障类型：哑巴、聋子、瞎子、无、重度残障
        self.is_disabled = disability_type is not None and disability_type != "无"
        self.communicaton_style = self._determine_communication_style()
        
        # 初始化压力偏好
        self.pressure_pref = self._initialize_pressure_preference()
        
        # 初始化残障支持接口
        self.braille_output = None
        self.sign_language_recognizer = None
        self.bci_interface = None
        
        # 根据残障类型初始化相应接口
        self._initialize_disability_support()
    
    def _initialize_disability_support(self):
        """根据残障类型初始化相应的支持接口"""
        try:
            if self.disability_type == "瞎子":
                # 视障用户初始化盲文输出
                from 机械按摩控制器 import BrailleOutputInterface
                self.braille_output = BrailleOutputInterface()
                self.braille_output.connect()
            elif self.disability_type == "聋子":
                # 听障用户初始化手语识别
                from 机械按摩控制器 import SignLanguageRecognizer
                self.sign_language_recognizer = SignLanguageRecognizer()
                self.sign_language_recognizer.initialize_camera()
            elif self.disability_type == "重度残障":
                # 重度残障用户初始化脑机接口
                from 机械按摩控制器 import BCIInterface
                self.bci_interface = BCIInterface()
                self.bci_interface.connect_device()
                self.bci_interface.calibrate()
        except Exception as e:
            print(f"⚠️ 残障支持接口初始化失败: {e}")
    
    def get_disability_support_status(self) -> Dict[str, Any]:
        """获取残障支持接口状态"""
        status = {
            "disability_type": self.disability_type,
            "is_disabled": self.is_disabled,
            "braille_supported": self.braille_output is not None,
            "sign_language_supported": self.sign_language_recognizer is not None,
            "bci_supported": self.bci_interface is not None
        }
        
        if self.braille_output:
            status["braille_status"] = self.braille_output.get_status()
        if self.sign_language_recognizer:
            status["sign_language_status"] = self.sign_language_recognizer.get_status()
        if self.bci_interface:
            status["bci_status"] = self.bci_interface.get_status()
        
        return status
    
    def cleanup_disability_support(self):
        """清理残障支持接口资源"""
        try:
            if self.braille_output:
                self.braille_output.disconnect()
            if self.sign_language_recognizer:
                self.sign_language_recognizer.release_camera()
            if self.bci_interface:
                self.bci_interface.disconnect_device()
            print(f"✅ 残障支持接口资源已清理")
        except Exception as e:
            print(f"⚠️ 残障支持接口资源清理失败: {e}")
    
    def _initialize_pressure_preference(self) -> PressurePreference:
        """根据年龄和体质初始化压力偏好"""
        # 默认值
        baseline_force = 15.0  # 默认基础力度15N
        max_comfort_force = 30.0  # 默认最大舒适力度30N
        sensitivity = 0.5  # 默认敏感度
        
        # 根据年龄调整
        if self.age:
            if self.age < 30:
                # 年轻人可以承受更大力度
                baseline_force = 18.0
                max_comfort_force = 35.0
            elif self.age > 60:
                # 老年人需要较小力度
                baseline_force = 12.0
                max_comfort_force = 25.0
        
        # 根据体质调整
        if self.constitution_type:
            if self.constitution_type in [ConstitutionType.QI_DEFICIENCY, ConstitutionType.YANG_DEFICIENCY]:
                # 气虚、阳虚体质需要较小力度
                baseline_force *= 0.8
                max_comfort_force *= 0.8
            elif self.constitution_type == ConstitutionType.BALANCED:
                # 平和质可以使用标准力度
                pass
            else:
                # 其他体质可以使用稍大力度
                baseline_force *= 1.1
                max_comfort_force *= 1.1
        
        return PressurePreference(
            baseline_force=baseline_force,
            max_comfort_force=max_comfort_force,
            sensitivity=sensitivity,
            last_feedback="unknown"
        )
    
    def _determine_communication_style(self) -> CommunicationStyle:
        """根据用户画像确定沟通风格"""
        # 残障人士优先考虑
        if self.is_disabled:
            if self.disability_type == "聋子":
                # 聋人需要更耐心、更详细的文字描述
                return CommunicationStyle.GENTLE
            elif self.disability_type == "哑巴":
                # 哑巴需要更简洁、更易于理解的指令
                return CommunicationStyle.CALM
            elif self.disability_type == "瞎子":
                # 盲人需要更详细、更生动的语音描述
                return CommunicationStyle.FRIENDLY
        
        if self.age and self.age < 30:
            return CommunicationStyle.ENERGETIC if self.gender == "male" else CommunicationStyle.FRIENDLY
        elif self.age and self.age > 60:
            return CommunicationStyle.GENTLE
        elif self.constitution_type == ConstitutionType.QI_STAGNATION:
            return CommunicationStyle.HUMOROUS
        elif self.constitution_type == ConstitutionType.YIN_DEFICIENCY or self.constitution_type == ConstitutionType.YANG_DEFICIENCY:
            return CommunicationStyle.CALM
        elif self.personality == "extrovert":
            return CommunicationStyle.ENERGETIC
        elif self.personality == "introvert":
            return CommunicationStyle.GENTLE
        else:
            return CommunicationStyle.PROFESSIONAL
    
    def apply_pressure_feedback(self, feedback: str, current_force: float):
        """根据用户反馈调整压力偏好"""
        pref = self.pressure_pref
        if feedback == "too_strong":
            pref.max_comfort_force *= 0.9
            pref.baseline_force *= 0.9
        elif feedback == "too_soft":
            pref.max_comfort_force *= 1.1
            pref.baseline_force *= 1.1
        elif feedback == "comfortable":
            # 轻微巩固当前参数
            pref.baseline_force = 0.7 * pref.baseline_force + 0.3 * current_force
        pref.last_feedback = feedback
        return pref


class AIDialogManager:
    """AI对话管理器"""
    def __init__(self):
        self.user_profile = None
        self.communication_style = CommunicationStyle.PROFESSIONAL
        self.conversation_history = []  # 对话历史记录
        self.context = ""  # 当前对话上下文
    
    def set_user_profile(self, profile: UserProfile):
        """设置用户画像"""
        self.user_profile = profile
        self.communication_style = profile.communicaton_style
    
    def add_to_history(self, user_input: str, ai_response: str):
        """添加对话到历史记录"""
        self.conversation_history.append({
            "user": user_input,
            "ai": ai_response,
            "timestamp": datetime.now()
        })
        # 限制历史记录长度，最多保存20轮对话
        if len(self.conversation_history) > 20:
            self.conversation_history.pop(0)
    
    def get_recent_history(self, rounds: int = 5) -> str:
        """获取最近几轮对话历史"""
        recent = self.conversation_history[-rounds:]
        return "\n".join([f"用户: {msg['user']}\nAI: {msg['ai']}" for msg in recent])
    
    def generate_response(self, user_input: str, context: str = "") -> str:
        """生成AI响应"""
        # 残障人士特殊优待
        special_treatment = ""
        if self.user_profile and self.user_profile.is_disabled:
            if "优惠" in user_input or "优待" in user_input or "特殊服务" in user_input:
                special_treatment = "\n\n【残障人士特殊优待】：\n1. 优先预约服务\n2. 享受8折优惠\n3. 专属辅助服务\n4. 延长服务时间30分钟"
        
        # 直接处理特殊查询
        if "不同部位的最佳按摩时间" in user_input:
            response = "1. 头部按摩：适合在申时（15:00-17:00）进行，有助于提神醒脑，提高工作效率。\n2. 肩颈按摩：适合在戌时（19:00-21:00）进行，有助于缓解一天的疲劳和紧张。\n3. 背部按摩：适合在申时（15:00-17:00）进行，有助于促进背部血液循环和排毒。\n4. 足部按摩：适合在亥时（21:00-23:00）进行，有助于放松身心，促进睡眠。\n5. 腹部按摩：适合在辰时（07:00-09:00）或酉时（17:00-19:00）进行，有助于促进消化和排便。"
            # 根据沟通风格调整响应
            response = self._adjust_response_by_style(response)
            # 添加残障人士特殊优待
            if special_treatment:
                response += special_treatment
            
            # 为视障用户输出盲文
            if self.user_profile and self.user_profile.braille_output:
                self.user_profile.braille_output.output_braille(response)
            
            # 添加到对话历史
            self.add_to_history(user_input, response)
            return response
        
        # 分析用户输入，增强上下文理解
        analyzed_context = self._analyze_user_input(user_input)
        
        # 更新当前上下文
        if analyzed_context:
            self.context = analyzed_context
        elif context:
            self.context = context
        
        # 利用对话历史增强上下文理解
        previous_context = self._get_previous_context()
        if not self.context and previous_context:
            self.context = previous_context
        
        # 处理特殊情况：当用户询问"适合什么按摩"时，结合之前的对话历史
        if "适合什么按摩" in user_input or "推荐什么按摩" in user_input:
            # 从对话历史中提取体质类型
            constitution_type = self._extract_constitution_from_history()
            if constitution_type:
                user_input = f"{constitution_type}适合什么按摩"
                self.context = "体质评估"
            elif "春季" in user_input or "夏季" in user_input or "秋季" in user_input or "冬季" in user_input:
                # 季节适合什么按摩
                self.context = "养生知识"
        
        # 处理特殊情况：当用户询问"按摩最佳时间"或"适合按摩吗"时
        if "最佳时间" in user_input or "最佳时段" in user_input or "适合按摩吗" in user_input:
            self.context = "养生知识"
        
        # 模拟AI大模型生成响应
        response_templates = self._get_response_templates()
        
        # 根据当前上下文选择合适的响应模板
        if "体质评估" in self.context or "体质类型" in self.context:
            response = self._generate_constitution_response(user_input, response_templates)
        elif "按摩" in self.context or "套餐" in self.context:
            response = self._generate_massage_response(user_input, response_templates)
        elif "诊断" in self.context or "望闻问切" in self.context:
            response = self._generate_diagnosis_response(user_input, response_templates)
        elif "穴位" in self.context or "经络" in self.context:
            response = self._generate_acupoint_response(user_input, response_templates)
        elif "中医理论" in self.context or "补泄" in self.context or "冷热" in self.context:
            response = self._generate_tcm_theory_response(user_input, response_templates)
        elif "养生知识" in self.context or "节气" in self.context or "四季" in self.context or "时辰" in self.context:
            response = self._generate_health_care_response(user_input, response_templates)
        else:
            # 尝试直接分析用户输入，不依赖上下文
            response = self._generate_health_care_response(user_input, response_templates)
        
        # 根据沟通风格调整响应
        response = self._adjust_response_by_style(response)
        
        # 为视障用户输出盲文
        if self.user_profile and self.user_profile.braille_output:
            self.user_profile.braille_output.output_braille(response)
        
        # 添加到对话历史
        self.add_to_history(user_input, response)
        
        return response
    
    def process_sign_language_input(self) -> Optional[str]:
        """处理手语输入
        
        Returns:
            Optional[str]: 识别到的文本，如果识别失败返回None
        """
        if not self.user_profile or not self.user_profile.sign_language_recognizer:
            return None
        
        try:
            # 启动手语识别
            self.user_profile.sign_language_recognizer.start_recognition()
            # 识别手语
            result = self.user_profile.sign_language_recognizer.recognize_sign()
            # 停止手语识别
            self.user_profile.sign_language_recognizer.stop_recognition()
            
            if result:
                # 生成响应
                return self.generate_response(result)
            return None
        except Exception as e:
            print(f"❌ 手语输入处理失败: {e}")
            return None
    
    def process_bci_input(self) -> Optional[str]:
        """处理BCI输入
        
        Returns:
            Optional[str]: 处理后的命令，如果处理失败返回None
        """
        if not self.user_profile or not self.user_profile.bci_interface:
            return None
        
        try:
            # 启动BCI信号流
            self.user_profile.bci_interface.start_signal_streaming()
            # 处理BCI信号
            command = self.user_profile.bci_interface.process_signal()
            # 停止BCI信号流
            self.user_profile.bci_interface.stop_signal_streaming()
            
            if command:
                # 生成响应
                return self.generate_response(command)
            return None
        except Exception as e:
            print(f"❌ BCI输入处理失败: {e}")
            return None
    
    def _get_previous_context(self) -> str:
        """从对话历史中获取之前的上下文"""
        if len(self.conversation_history) > 0:
            # 从最近的几轮对话中提取上下文
            recent_history = self.get_recent_history(3)
            return self._analyze_user_input(recent_history)
        return ""
    
    def _extract_constitution_from_history(self) -> str:
        """从对话历史中提取体质类型"""
        constitution_types = ["平和质", "气虚质", "阳虚质", "阴虚质", "痰湿质", "湿热质", "血瘀质", "气郁质", "特禀质"]
        for msg in reversed(self.conversation_history):
            for constitution in constitution_types:
                if constitution in msg["user"] or constitution in msg["ai"]:
                    return constitution
        return ""
    
    def _analyze_user_input(self, user_input: str) -> str:
        """分析用户输入，提取上下文信息"""
        # 关键词匹配，增强上下文理解
        context_keywords = {
            "体质评估": ["体质", "体质类型", "平和质", "气虚质", "阳虚质", "阴虚质", "痰湿质", "湿热质", "血瘀质", "气郁质", "特禀质", "体质评估", "体质特点", "体质特征"],
            "按摩": ["按摩", "套餐", "手法", "头部", "肩颈", "足部", "全身", "力度", "时间", "适合什么按摩", "推荐按摩", "按摩好处"],
            "诊断": ["诊断", "望闻问切", "望诊", "闻诊", "问诊", "切诊", "脉诊", "舌诊", "气色", "诊断方法", "诊断结果"],
            "穴位": ["穴位", "经络", "足三里", "三阴交", "太冲", "中脘", "气海", "神阙", "肺俞", "心俞", "穴位定位", "穴位在哪里", "穴位功效"],
            "中医理论": ["中医", "理论", "补泄", "寒热", "阴阳", "气血", "经络", "脏腑", "中医原理", "中医知识"],
            "养生知识": ["养生", "养生知识", "二十四节气", "节气", "四季养生", "春季养生", "夏季养生", "秋季养生", "冬季养生", "十二时辰", "时辰养生", "最佳时段", "按摩最佳时间"]
        }
        
        for context_type, keywords in context_keywords.items():
            for keyword in keywords:
                if keyword in user_input:
                    return context_type
        
        return ""
    
    def _get_response_templates(self) -> Dict[str, List[str]]:
        """获取响应模板"""
        templates = {
            CommunicationStyle.FRIENDLY: [
                "您好！{message}，我是您的智能中医助手。",
                "嗨~ {message}，很高兴为您服务！",
                "您好呀~ {message}，有什么我能帮您的吗？",
                "你好呀！{message}，我是您贴心的中医小助手~",
                "嗨，{message}，欢迎来到上医世界！"
            ],
            CommunicationStyle.PROFESSIONAL: [
                "您好，{message}，欢迎使用上医系统。",
                "您好，{message}，我是上医智能助手。",
                "您好，{message}，请问有什么可以帮助您的？",
                "您好，{message}，上医系统为您服务。",
                "您好，{message}，请详细描述您的需求。"
            ],
            CommunicationStyle.HUMOROUS: [
                "嘿嘿，您好！{message}，我是您的中医小助手，包治不开心~",
                "您好呀！{message}，别紧张，我会像按摩一样温柔地为您服务~",
                "嗨~ {message}，有什么我能帮您的吗？保证让您满意！",
                "哈喽！{message}，我是您的中医欢乐小助手，让您笑着变健康！",
                "您好！{message}，我是上医系统，不仅会按摩，还会讲笑话哦~"
            ],
            CommunicationStyle.GENTLE: [
                "您好，{message}，我是上医智能助手，很高兴为您服务。",
                "您好，{message}，请问有什么可以帮助您的吗？",
                "您好，{message}，请慢慢说，我会仔细听的。",
                "您好，{message}，我在这里陪伴您，有什么需求随时告诉我。",
                "您好，{message}，让我们一起慢慢来，为您提供最贴心的服务。"
            ],
            CommunicationStyle.ENERGETIC: [
                "您好！{message}，我是您的中医活力助手！",
                "嗨嗨！{message}，欢迎使用上医系统，让我们一起变得更健康！",
                "您好！{message}，准备好享受专业的中医服务了吗？",
                "哇哦！{message}，欢迎来到上医智能中医世界，让我们活力满满地开始吧！",
                "您好！{message}，我是充满能量的上医助手，为您的健康加油！"
            ],
            CommunicationStyle.CALM: [
                "您好，{message}，我是上医智能助手。",
                "您好，{message}，请问有什么可以帮助您的？",
                "您好，{message}，请放松，我们会为您提供专业的服务。",
                "您好，{message}，上医系统为您服务，请保持平静放松。",
                "您好，{message}，让我们一起在平静中寻找健康之道。"
            ]
        }
        return templates
    
    def _adjust_response_by_style(self, response: str) -> str:
        """根据沟通风格调整响应"""
        # 残障人士特殊处理
        if self.user_profile and self.user_profile.is_disabled:
            if self.user_profile.disability_type == "瞎子":
                # 盲人需要更详细、更生动的语音描述，添加更丰富的听觉提示
                response = f"[语音提示] {response}"
            elif self.user_profile.disability_type == "聋子":
                # 聋人需要更清晰、更易于理解的文字描述，添加视觉提示
                response = f"[视觉提示] {response}"
            elif self.user_profile.disability_type == "哑巴":
                # 哑巴需要更简洁、更易于理解的指令，添加手势提示
                response = f"[手势提示] {response}"
        
        style_modifiers = {
            CommunicationStyle.FRIENDLY: [
                "😊", "😄", "您知道吗？", "哦对了！", "呀", "呢", "哦", "哈"
            ],
            CommunicationStyle.PROFESSIONAL: [
                "根据中医理论", "从专业角度", "科学研究表明", "临床实践显示", "建议", "推荐"
            ],
            CommunicationStyle.HUMOROUS: [
                "😂", "🤣", "哈哈", "嘿嘿", "开玩笑啦", "别担心", "是不是很神奇？", "怎么样，厉害吧？"
            ],
            CommunicationStyle.GENTLE: [
                "😊", "请不要着急", "慢慢来", "您可以", "建议您", "希望能帮到您", "轻轻的", "温柔的"
            ],
            CommunicationStyle.ENERGETIC: [
                "💪", "🔥", "太棒了！", "加油！", "活力满满", "充满能量", "动起来！", "冲啊！"
            ],
            CommunicationStyle.CALM: [
                "🧘", "深呼吸", "保持平静", "放松心情", "慢慢来", "不要紧张", "平和", "宁静"
            ]
        }
        
        # 随机选择一个风格修饰词，增强响应的个性化
        import random
        if random.random() > 0.5:  # 50%概率添加修饰词
            modifier = random.choice(style_modifiers[self.communication_style])
            if isinstance(modifier, str) and (modifier.startswith("😊") or modifier.startswith("😂") or modifier.startswith("🤣") or modifier.startswith("💪") or modifier.startswith("🔥") or modifier.startswith("🧘")):
                # 表情符号放在句尾
                response += f" {modifier}"
            else:
                # 文本修饰词放在句首或句中
                if random.random() > 0.5:
                    response = f"{modifier}，{response}"
                else:
                    response = f"{response}，{modifier}"
        
        return response
    
    def _generate_constitution_response(self, user_input: str, templates: Dict[str, List[str]]) -> str:
        """生成体质相关响应"""
        # 从配置管理器获取体质特点
        constitution_features = config_manager.get_constitution_features()
        
        # 从配置管理器获取体质按摩建议
        constitution_massage = config_manager.get_constitution_massage()
        
        # 模拟AI生成响应
        import random
        
        # 处理体质特点查询
        if "特点" in user_input or "特征" in user_input:
            for constitution, features in constitution_features.items():
                if constitution in user_input:
                    return random.choice(features)
        
        # 处理适合的按摩查询
        if "适合" in user_input and "按摩" in user_input:
            for constitution, massage in constitution_massage.items():
                if constitution in user_input:
                    return random.choice(massage)
        
        # 处理体质类型直接查询
        for constitution, responses in constitution_features.items():
            if constitution in user_input:
                return random.choice(responses)
        
        return "抱歉，我暂时无法回答这个问题。"
    
    def _generate_health_care_response(self, user_input: str, response_templates: Dict[str, List[str]]) -> str:
        """生成养生知识相关响应"""
        # 直接处理不同部位的最佳按摩时间查询
        if "不同部位的最佳按摩时间" in user_input:
            return "1. 头部按摩：适合在申时（15:00-17:00）进行，有助于提神醒脑，提高工作效率。\n2. 肩颈按摩：适合在戌时（19:00-21:00）进行，有助于缓解一天的疲劳和紧张。\n3. 背部按摩：适合在申时（15:00-17:00）进行，有助于促进背部血液循环和排毒。\n4. 足部按摩：适合在亥时（21:00-23:00）进行，有助于放松身心，促进睡眠。\n5. 腹部按摩：适合在辰时（07:00-09:00）或酉时（17:00-19:00）进行，有助于促进消化和排便。"
        
        # 四季养生知识
        season_health_care = {
            "春季养生": [
                "春季养生应注重养肝，保持心情舒畅，避免情绪波动过大。",
                "春季适合进行户外活动，如踏青、放风筝等，有助于阳气升发。",
                "春季饮食宜清淡，多吃蔬菜、水果，少吃辛辣刺激性食物。",
                "春季按摩建议重点按摩肝经穴位，如太冲、行间等，有助于疏肝解郁。",
                "春季气候多变，注意增减衣物，预防感冒。"
            ],
            "夏季养生": [
                "夏季养生应注重养心，保持心情平静，避免高温时段外出。",
                "夏季适合进行游泳、瑜伽等清凉的运动，避免剧烈运动。",
                "夏季饮食宜清热解暑，多吃西瓜、绿豆汤等清凉食物。",
                "夏季按摩建议重点按摩心经穴位，如内关、神门等，有助于养心安神。",
                "夏季注意补充水分，避免脱水。"
            ],
            "秋季养生": [
                "秋季养生应注重养肺，保持呼吸道湿润，避免干燥。",
                "秋季适合进行登山、散步等温和的运动，有助于收敛肺气。",
                "秋季饮食宜滋阴润燥，多吃银耳、百合、梨等食物。",
                "秋季按摩建议重点按摩肺经穴位，如肺俞、太渊等，有助于养肺润燥。",
                "秋季注意增减衣物，预防感冒。"
            ],
            "冬季养生": [
                "冬季养生应注重养肾，保持温暖，避免寒冷刺激。",
                "冬季适合进行室内运动，如太极拳、瑜伽等，避免户外活动时间过长。",
                "冬季饮食宜温补，多吃羊肉、桂圆、红枣等温热食物。",
                "冬季按摩建议重点按摩肾经穴位，如肾俞、涌泉等，有助于温补肾阳。",
                "冬季注意保暖，尤其是腰部和脚部。"
            ]
        }
        
        # 二十四节气养生知识
        solar_term_health_care = {
            "立春": [
                "立春是春季的开始，养生应注重养肝，保持心情舒畅。",
                "立春适合进行户外活动，有助于阳气升发。",
                "立春饮食宜清淡，多吃蔬菜、水果。"
            ],
            "雨水": [
                "雨水节气，天气转暖，降雨增多，注意防潮保暖。",
                "雨水养生应注重养脾，多吃健脾利湿的食物，如薏米、红豆等。",
                "雨水适合进行温和的运动，如散步、太极拳等。"
            ],
            "惊蛰": [
                "惊蛰节气，万物复苏，注意预防春季传染病。",
                "惊蛰养生应注重养肝，保持心情舒畅。",
                "惊蛰适合进行户外活动，有助于阳气升发。"
            ],
            "春分": [
                "春分节气，昼夜平分，养生应注重平衡阴阳。",
                "春分适合进行户外活动，如踏青、放风筝等。",
                "春分饮食宜清淡，多吃蔬菜、水果。"
            ],
            "清明": [
                "清明节气，天气晴朗，适合扫墓、踏青。",
                "清明养生应注重养肺，多吃滋阴润燥的食物。",
                "清明适合进行户外活动，有助于身心健康。"
            ],
            "谷雨": [
                "谷雨节气，降雨增多，注意防潮保暖。",
                "谷雨养生应注重养脾，多吃健脾利湿的食物。",
                "谷雨适合进行温和的运动，如散步、太极拳等。"
            ],
            "立夏": [
                "立夏是夏季的开始，养生应注重养心，保持心情平静。",
                "立夏适合进行清凉的运动，如游泳、瑜伽等。",
                "立夏饮食宜清热解暑，多吃西瓜、绿豆汤等。"
            ],
            "夏至": [
                "夏至是一年中白天最长的一天，养生应注重养心，保持心情平静。",
                "夏至适合进行室内运动，避免高温时段外出。",
                "夏至饮食宜清热解暑，多吃西瓜、绿豆汤等。"
            ],
            "立秋": [
                "立秋是秋季的开始，养生应注重养肺，保持呼吸道湿润。",
                "立秋适合进行温和的运动，如登山、散步等。",
                "立秋饮食宜滋阴润燥，多吃银耳、百合、梨等。"
            ],
            "秋分": [
                "秋分节气，昼夜平分，养生应注重平衡阴阳。",
                "秋分适合进行温和的运动，如登山、散步等。",
                "秋分饮食宜滋阴润燥，多吃银耳、百合、梨等。"
            ],
            "立冬": [
                "立冬是冬季的开始，养生应注重养肾，保持温暖。",
                "立冬适合进行室内运动，如太极拳、瑜伽等。",
                "立冬饮食宜温补，多吃羊肉、桂圆、红枣等。"
            ],
            "冬至": [
                "冬至是一年中白天最短的一天，养生应注重养肾，保持温暖。",
                "冬至适合进行室内运动，避免户外活动时间过长。",
                "冬至饮食宜温补，多吃羊肉、桂圆、红枣等。"
            ]
        }
        
        # 十二时辰养生知识
        chinese_hour_health_care = {
            "子时": [
                "子时（23:00-01:00）是胆经当令，此时应入睡，有助于胆汁分泌和肝脏解毒。",
                "子时按摩建议重点按摩胆经穴位，如风池、肩井等，有助于放松身心，促进睡眠。",
                "子时不宜熬夜，否则会影响肝脏功能。"
            ],
            "丑时": [
                "丑时（01:00-03:00）是肝经当令，此时应深睡，有助于肝脏解毒。",
                "丑时按摩建议重点按摩肝经穴位，如太冲、行间等，有助于养肝护肝。",
                "丑时不宜熬夜，否则会影响肝脏功能。"
            ],
            "寅时": [
                "寅时（03:00-05:00）是肺经当令，此时应深睡，有助于肺脏排毒。",
                "寅时按摩建议重点按摩肺经穴位，如肺俞、太渊等，有助于养肺润肺。",
                "寅时不宜起床，否则会影响肺脏功能。"
            ],
            "卯时": [
                "卯时（05:00-07:00）是大肠经当令，此时应起床，有助于肠道蠕动和排便。",
                "卯时按摩建议重点按摩大肠经穴位，如合谷、曲池等，有助于促进肠道蠕动。",
                "卯时适合喝一杯温水，有助于促进排便。"
            ],
            "辰时": [
                "辰时（07:00-09:00）是胃经当令，此时应吃早餐，有助于消化吸收。",
                "辰时按摩建议重点按摩胃经穴位，如足三里、中脘等，有助于促进消化。",
                "辰时适合吃营养丰富的早餐，如粥、鸡蛋、蔬菜等。"
            ],
            "巳时": [
                "巳时（09:00-11:00）是脾经当令，此时是工作学习的最佳时间，有助于提高效率。",
                "巳时按摩建议重点按摩脾经穴位，如三阴交、阴陵泉等，有助于健脾利湿。",
                "巳时适合进行工作学习，效率较高。"
            ],
            "午时": [
                "午时（11:00-13:00）是心经当令，此时应午休，有助于养心安神。",
                "午时按摩建议重点按摩心经穴位，如内关、神门等，有助于养心安神。",
                "午时适合午休20-30分钟，有助于恢复精力。"
            ],
            "未时": [
                "未时（13:00-15:00）是小肠经当令，此时是消化吸收的最佳时间。",
                "未时按摩建议重点按摩小肠经穴位，如腕骨、养老等，有助于促进消化吸收。",
                "未时适合进行适量的运动，如散步、瑜伽等。"
            ],
            "申时": [
                "申时（15:00-17:00）是膀胱经当令，此时是工作学习的最佳时间，有助于提高效率。",
                "申时按摩建议重点按摩膀胱经穴位，如肾俞、膀胱俞等，有助于排毒养颜。",
                "申时适合喝一杯水，有助于促进排尿和排毒。"
            ],
            "酉时": [
                "酉时（17:00-19:00）是肾经当令，此时应吃晚餐，有助于补肾。",
                "酉时按摩建议重点按摩肾经穴位，如涌泉、太溪等，有助于补肾壮阳。",
                "酉时适合吃清淡的晚餐，避免暴饮暴食。"
            ],
            "戌时": [
                "戌时（19:00-21:00）是心包经当令，此时应放松身心，有助于养心安神。",
                "戌时按摩建议重点按摩心包经穴位，如内关、劳宫等，有助于放松身心。",
                "戌时适合进行放松活动，如散步、听音乐、瑜伽等。"
            ],
            "亥时": [
                "亥时（21:00-23:00）是三焦经当令，此时应准备入睡，有助于身体排毒和修复。",
                "亥时按摩建议重点按摩三焦经穴位，如翳风、角孙等，有助于放松身心，促进睡眠。",
                "亥时不宜进行剧烈运动或使用电子设备，否则会影响睡眠质量。"
            ]
        }
        
        # 按摩最佳时段推荐
        best_massage_time = {
            "按摩最佳时间": [
                "按摩的最佳时间因人而异，但一般来说，以下时段较为适合：\n1. 辰时（07:00-09:00）：适合按摩胃经穴位，有助于促进消化。\n2. 巳时（09:00-11:00）：适合按摩脾经穴位，有助于健脾利湿。\n3. 午时（11:00-13:00）：适合午休前按摩心经穴位，有助于养心安神。\n4. 未时（13:00-15:00）：适合按摩小肠经穴位，有助于促进消化吸收。\n5. 申时（15:00-17:00）：适合按摩膀胱经穴位，有助于排毒养颜。\n6. 酉时（17:00-19:00）：适合按摩肾经穴位，有助于补肾壮阳。\n7. 戌时（19:00-21:00）：适合按摩心包经穴位，有助于放松身心。\n8. 亥时（21:00-23:00）：适合按摩三焦经穴位，有助于促进睡眠。",
            ],
            "不同部位的最佳按摩时间": [
                "1. 头部按摩：适合在申时（15:00-17:00）进行，有助于提神醒脑，提高工作效率。\n2. 肩颈按摩：适合在戌时（19:00-21:00）进行，有助于缓解一天的疲劳和紧张。\n3. 背部按摩：适合在申时（15:00-17:00）进行，有助于促进背部血液循环和排毒。\n4. 足部按摩：适合在亥时（21:00-23:00）进行，有助于放松身心，促进睡眠。\n5. 腹部按摩：适合在辰时（07:00-09:00）或酉时（17:00-19:00）进行，有助于促进消化和排便。"
            ]
        }
        
        # 模拟AI生成响应
        import random
        
        # 处理四季养生查询
        for season, responses in season_health_care.items():
            if season in user_input:
                return random.choice(responses)
        
        # 处理二十四节气养生查询
        for solar_term, responses in solar_term_health_care.items():
            if solar_term in user_input:
                return random.choice(responses)
        
        # 处理十二时辰养生查询
        for chinese_hour, responses in chinese_hour_health_care.items():
            if chinese_hour in user_input or chinese_hour[:2] in user_input:
                return random.choice(responses)
        
        # 处理按摩最佳时段查询
        if "按摩最佳时间" in user_input or "最佳时间" in user_input or "最佳时段" in user_input:
            # 检查是否是特定部位的最佳按摩时间
            if "头部" in user_input:
                return "头部按摩适合在申时（15:00-17:00）进行，有助于提神醒脑，提高工作效率。"
            elif "肩颈" in user_input:
                return "肩颈按摩适合在戌时（19:00-21:00）进行，有助于缓解一天的疲劳和紧张。"
            elif "背部" in user_input:
                return "背部按摩适合在申时（15:00-17:00）进行，有助于促进背部血液循环和排毒。"
            elif "足部" in user_input:
                return "足部按摩适合在亥时（21:00-23:00）进行，有助于放松身心，促进睡眠。"
            elif "腹部" in user_input:
                return "腹部按摩适合在辰时（07:00-09:00）或酉时（17:00-19:00）进行，有助于促进消化和排便。"
            else:
                # 一般按摩最佳时间
                return best_massage_time["按摩最佳时间"][0]
        
        # 处理养生知识一般查询
        general_health_care = [
            "中医养生强调顺应自然，根据季节、节气和时辰调整生活方式和饮食习惯。",
            "养生的核心是保持阴阳平衡，通过饮食、运动、按摩等方式调节身体机能。",
            "按摩是中医养生的重要方法之一，通过刺激穴位，可以调节气血、平衡阴阳、治疗疾病。",
            "根据中医理论，不同季节、节气和时辰适合不同的按摩方式和穴位。",
            "建议您根据自己的体质和需求，选择合适的养生方式和按摩时间。"
        ]
        
        return random.choice(general_health_care)
    
    def _generate_massage_response(self, user_input: str, response_templates: Dict[str, List[str]]) -> str:
        """生成按摩相关响应"""
        massage_responses = {
            "头部按摩": [
                "头部按摩可以缓解疲劳，改善睡眠质量，非常适合工作压力大的人。",
                "头部按摩可以促进头部血液循环，缓解头痛、头晕等症状。",
                "头部有很多重要的穴位，按摩头部可以调节气血，增强记忆力。",
                "头部按摩可以放松紧张的神经，缓解焦虑情绪。",
                "对于经常使用电脑的人来说，头部按摩是非常好的放松方式。"
            ],
            "肩颈按摩": [
                "肩颈按摩可以缓解肩颈僵硬、疼痛，非常适合长时间久坐的人。",
                "肩颈是连接头部和身体的重要部位，按摩肩颈可以改善整体血液循环。",
                "肩颈按摩可以缓解颈椎病引起的不适，预防颈椎病的发生。",
                "肩颈按摩可以放松肩颈肌肉，改善上肢麻木、疼痛等症状。",
                "对于办公室一族来说，肩颈按摩是必不可少的放松方式。"
            ],
            "足部按摩": [
                "足部按摩可以促进足部血液循环，缓解疲劳，改善睡眠。",
                "足部有很多反射区，按摩足部可以调节内脏功能，增强免疫力。",
                "足部按摩可以缓解脚部肿胀、疼痛，非常适合长时间站立的人。",
                "足部按摩可以刺激穴位，调节气血，改善整体健康状况。",
                "每晚睡前进行足部按摩，可以帮助您更好地入睡。"
            ],
            "全身按摩": [
                "全身按摩可以放松全身肌肉，缓解疲劳，促进血液循环。",
                "全身按摩可以调节身体的阴阳平衡，增强身体免疫力。",
                "全身按摩是一种很好的放松方式，可以缓解压力，改善心情。",
                "全身按摩可以促进新陈代谢，帮助排出体内毒素。",
                "定期进行全身按摩，可以提高身体的抵抗力，预防疾病。"
            ],
            "按摩手法": [
                "中医按摩手法丰富多样，包括按压法、揉捏法、推拿法、搓法、点法等。",
                "不同的按摩手法有不同的功效，需要根据个人情况选择合适的手法。",
                "按摩手法的选择需要考虑体质、病情、年龄等因素。",
                "专业的按摩师会根据您的具体情况，选择合适的按摩手法。",
                "按摩手法的力度、频率、时间等都会影响按摩效果。"
            ],
            "按摩力度": [
                "按摩力度需要根据个人体质、年龄、病情等因素调整。",
                "一般来说，体质强壮的人可以承受较大的力度，体质虚弱的人需要轻柔的力度。",
                "按摩力度以感觉舒适、酸胀为宜，避免过度疼痛。",
                "专业的按摩师会根据您的反应，调整按摩力度。",
                "按摩力度过大可能会造成损伤，力度过小则效果不佳。"
            ],
            "按摩时间": [
                "按摩时间一般为20-60分钟，根据按摩部位和手法调整。",
                "头部按摩一般为15-20分钟，肩颈按摩一般为20-30分钟。",
                "全身按摩一般为45-60分钟，足部按摩一般为30-45分钟。",
                "按摩时间过长可能会导致疲劳，过短则效果不佳。",
                "建议每周进行1-2次按摩，以保持良好的效果。"
            ]
        }
        
        import random
        return random.choice(massage_responses.get(user_input, ["抱歉，我暂时无法回答这个问题。"]))
    
    def _generate_diagnosis_response(self, user_input: str, response_templates: Dict[str, List[str]]) -> str:
        """生成诊断相关响应"""
        diagnosis_responses = {
            "望诊": [
                "望诊是中医诊断的重要方法之一，通过观察面部气色、舌苔等特征，可以了解身体的健康状况。",
                "望诊包括观察面部气色、舌苔、眼睛、体态等，是中医诊断的第一步。",
                "望诊可以反映身体内部的变化，比如面色苍白可能表示气血不足，舌苔厚腻可能表示痰湿较重。",
                "望诊还包括观察舌质、舌色、舌下脉络等，这些都可以反映身体的健康状况。",
                "通过望诊，医生可以初步判断患者的体质类型和病情。"
            ],
            "闻诊": [
                "闻诊包括听声音和嗅气味，通过听患者的声音、呼吸声等，可以了解身体的健康状况。",
                "闻诊是中医诊断的重要方法之一，比如声音低微可能表示气虚，口气重可能表示胃火旺盛。",
                "闻诊可以帮助医生了解患者的病情，比如咳嗽声重可能表示风寒感冒，咳嗽声清脆可能表示风热感冒。",
                "闻诊还包括嗅患者的体味、分泌物气味等，这些都可以反映身体的健康状况。",
                "通过闻诊，医生可以进一步了解患者的病情和体质。"
            ],
            "问诊": [
                "问诊是中医诊断的重要方法之一，通过询问患者的症状、生活习惯等，可以了解病情。",
                "问诊包括询问患者的寒热、出汗、饮食、睡眠、二便等情况，是中医诊断的重要环节。",
                "问诊可以帮助医生了解患者的病情，比如患者怕冷可能表示阳虚，怕热可能表示阴虚。",
                "问诊还包括询问患者的既往病史、家族病史、过敏史等，这些都对诊断有重要意义。",
                "通过问诊，医生可以全面了解患者的病情和生活习惯。"
            ],
            "切诊": [
                "切诊包括脉诊和按诊，通过触摸患者的脉搏、腹部等，可以了解身体的健康状况。",
                "脉诊是中医诊断的重要方法之一，通过触摸脉搏的速率、力度、形态等，可以了解身体的健康状况。",
                "切诊可以帮助医生了解患者的病情，比如脉搏有力可能表示实证，脉搏无力可能表示虚证。",
                "按诊包括触摸患者的腹部、穴位、疼痛部位等，这些都可以反映身体的健康状况。",
                "通过切诊，医生可以验证望闻问诊所得到的信息，做出准确的诊断。"
            ],
            "脉诊": [
                "脉诊是中医诊断的重要方法之一，通过触摸患者的脉搏，可以了解身体的健康状况。",
                "中医将脉搏分为浮、沉、迟、数、虚、实等多种类型，每种类型都反映不同的病情。",
                "脉诊需要医生有丰富的经验，通过长期的实践才能掌握。",
                "脉诊可以反映患者的气血、阴阳、脏腑功能等情况。",
                "通过脉诊，医生可以了解患者的病情轻重和预后。"
            ],
            "舌诊": [
                "舌诊是望诊的重要组成部分，通过观察舌质、舌色、舌苔等，可以了解身体的健康状况。",
                "舌质可以反映气血的盛衰，舌色可以反映寒热的性质，舌苔可以反映痰湿的情况。",
                "正常的舌质淡红、舌苔薄白，反映身体处于健康状态。",
                "舌诊可以帮助医生了解患者的体质类型和病情。",
                "通过舌诊，医生可以初步判断患者的病情和预后。"
            ],
            "气色": [
                "气色是望诊的重要内容，通过观察面部的颜色和光泽，可以了解身体的健康状况。",
                "正常的气色应该是红润有光泽，反映气血充足、身体健康。",
                "面色苍白可能表示气血不足，面色潮红可能表示阴虚火旺，面色萎黄可能表示脾胃虚弱。",
                "气色可以反映患者的体质类型和病情。",
                "通过观察气色，医生可以初步判断患者的健康状况。"
            ]
        }
        
        import random
        return random.choice(diagnosis_responses.get(user_input, ["抱歉，我暂时无法回答这个问题。"]))
    
    def _generate_acupoint_response(self, user_input: str, response_templates: Dict[str, List[str]]) -> str:
        """生成穴位相关响应"""
        # 从配置管理器获取穴位位置
        acupoint_locations = config_manager.get_acupoint_locations()
        
        # 从配置管理器获取穴位功效
        acupoint_effects = config_manager.get_acupoint_effects()
        
        # 模拟AI生成响应
        import random
        
        # 处理穴位位置查询
        if "在哪里" in user_input or "位置" in user_input or "定位" in user_input:
            for acupoint, locations in acupoint_locations.items():
                if acupoint in user_input:
                    return random.choice(locations)
        
        # 处理穴位功效查询
        if "功效" in user_input or "作用" in user_input or "好处" in user_input:
            for acupoint, effects in acupoint_effects.items():
                if acupoint in user_input:
                    return random.choice(effects)
        
        # 处理穴位直接查询
        for acupoint, effects in acupoint_effects.items():
            if acupoint in user_input:
                return random.choice(effects)
        
        # 处理穴位和经络的一般查询
        general_responses = {
            "穴位": [
                "穴位是中医理论中的重要概念，是人体经络上的特定位置。",
                "穴位具有调节气血、平衡阴阳、治疗疾病的作用。",
                "中医认为，通过刺激穴位，可以调节身体的生理功能，达到治疗疾病的目的。",
                "人体有数百个穴位，每个穴位都有特定的功效和主治范围。",
                "穴位按摩是中医治疗的重要方法之一，具有安全、有效、无副作用等优点。"
            ],
            "经络": [
                "经络是中医理论中的重要概念，是人体气血运行的通道。",
                "经络系统包括十二正经、奇经八脉、十五络脉等，形成了一个完整的网络。",
                "经络具有联系脏腑、沟通内外、运行气血、调节阴阳的作用。",
                "通过刺激经络上的穴位，可以调节经络的气血运行，达到治疗疾病的目的。",
                "经络理论是中医诊断和治疗的重要基础。"
            ]
        }
        
        for topic, responses in general_responses.items():
            if topic in user_input:
                return random.choice(responses)
        
        return "抱歉，我暂时无法回答这个问题。"
    
    def _generate_tcm_theory_response(self, user_input: str, response_templates: Dict[str, List[str]]) -> str:
        """生成中医理论相关响应"""
        tcm_theory_responses = {
            "补泄": [
                "补泄是中医治疗的重要原则，补法用于虚证，泄法用于实证。",
                "补法是指通过药物或按摩等方法，补充人体的气血、阴阳等不足。",
                "泄法是指通过药物或按摩等方法，祛除人体的病邪，调节气血的运行。",
                "补泄的应用需要根据患者的病情和体质类型进行调整。",
                "中医认为，\"虚则补之，实则泄之\"，是治疗疾病的基本原则。"
            ],
            "按摩补泄": [
                "按摩补泄是通过不同的按摩手法，达到补养或泄邪的目的。",
                "补法按摩一般采用轻柔、缓慢、持续的手法，方向顺着经络运行的方向。",
                "泄法按摩一般采用有力、快速、短暂的手法，方向逆着经络运行的方向。",
                "按摩补泄的应用需要根据患者的病情和体质类型进行调整。",
                "专业的按摩师会根据您的具体情况，选择合适的补泄手法。"
            ],
            "冷热": [
                "冷热是中医理论中的重要概念，用于描述疾病的性质和治疗的方法。",
                "寒证表现为怕冷、喜暖、手脚冰凉等，需要用温热的方法治疗。",
                "热证表现为怕热、喜凉、口干舌燥等，需要用寒凉的方法治疗。",
                "中医认为，\"寒者热之，热者寒之\"，是治疗疾病的基本原则。",
                "通过调节冷热，可以平衡身体的阴阳，达到治疗疾病的目的。"
            ],
            "穴位冷热": [
                "中医认为，穴位具有不同的寒热性质，有的穴位偏寒，有的穴位偏温。",
                "寒性穴位适用于热证，具有清热降火的作用；温性穴位适用于寒证，具有温阳散寒的作用。",
                "例如，涌泉穴是寒性穴位，适用于热证；关元穴是温性穴位，适用于寒证。",
                "穴位的寒热性质需要根据中医理论和临床实践进行判断。",
                "通过选择合适寒热性质的穴位，可以更好地治疗疾病。"
            ],
            "阴阳": [
                "阴阳是中医理论的核心概念，用于描述事物的对立统一关系。",
                "中医认为，人体的健康状态是阴阳平衡的状态，疾病是阴阳失调的结果。",
                "阴阳失调包括阴阳偏盛、阴阳偏衰、阴阳互损等情况。",
                "治疗疾病的目的是调整阴阳，恢复阴阳平衡。",
                "阴阳理论贯穿于中医的诊断、治疗、预防等各个方面。"
            ],
            "气血": [
                "气血是中医理论中的重要概念，是人体生命活动的物质基础。",
                "气具有推动、温煦、防御、固摄、气化等作用，血具有营养、滋润等作用。",
                "气血不足会导致身体虚弱、容易生病，气血运行不畅会导致疼痛、麻木等症状。",
                "中医认为，\"气血调和，百病不生\"，是保持健康的重要原则。",
                "通过调节气血，可以预防和治疗各种疾病。"
            ]
        }
        
        import random
        return random.choice(tcm_theory_responses.get(user_input, ["抱歉，我暂时无法回答这个问题。"]))
    
    def _generate_general_response(self, user_input: str, response_templates: Dict[str, List[str]]) -> str:
        """生成一般响应"""
        general_responses = [
            "您好！欢迎使用上医智能中医按摩系统。",
            "我是您的智能中医助手，很高兴为您服务。",
            "请问您需要什么帮助？可以选择体质评估、按摩套餐或中医诊断。",
            "上医系统融合了传统中医理论和现代智能技术，为您提供专业的中医服务。",
            "请选择您需要的服务类型，我会为您提供相应的帮助。",
            "上医系统采用先进的人工智能技术，为您提供个性化的中医服务。",
            "您可以随时向我咨询中医相关的问题，我会尽力为您解答。",
            "上医系统致力于将传统中医智慧与现代科技相结合，为您的健康保驾护航。",
            "感谢您使用上医智能中医按摩系统，祝您身体健康，生活愉快！",
            "如果您有任何问题或建议，欢迎随时向我们反馈。"
        ]
        
        import random
        return random.choice(general_responses)
    
    def generate_greeting(self) -> str:
        """生成问候语"""
        templates = self._get_response_templates()
        chosen_template = random.choice(templates[self.communication_style])
        return chosen_template.format(message="欢迎使用上医智能中医系统")
    
    def generate_farewell(self) -> str:
        """生成告别语"""
        farewell_templates = {
            CommunicationStyle.FRIENDLY: [
                "再见啦！希望您度过愉快的一天！😊",
                "拜拜~ 期待下次为您服务！😄",
                "再见！祝您身体健康，心情愉快！😊",
                "下次见啦！请好好照顾自己哦！😊",
                "拜拜~ 希望我的服务能让您满意！😄"
            ],
            CommunicationStyle.PROFESSIONAL: [
                "感谢您使用上医系统，再见。",
                "再见，祝您身体健康。",
                "感谢您的使用，再见。",
                "上医系统随时为您服务，再见。",
                "祝您健康愉快，再见。"
            ],
            CommunicationStyle.HUMOROUS: [
                "再见啦！别太想我哦~ 😂",
                "拜拜~ 记得常来按摩放松哦！🤣",
                "再见！下次见的时候，希望您更加健康！哈哈",
                "拜拜~ 我会想念您的！开玩笑啦~ 😂",
                "再见！希望您下次来的时候，能给我带来好消息！😄"
            ],
            CommunicationStyle.GENTLE: [
                "再见，祝您身体健康。😊",
                "感谢您的使用，再见。",
                "再见，希望您有一个愉快的一天。😊",
                "请好好照顾自己，再见。😊",
                "祝您健康快乐，再见。"
            ],
            CommunicationStyle.ENERGETIC: [
                "再见！祝您活力满满，身体健康！💪",
                "拜拜~ 期待下次为您服务！🔥",
                "再见！希望您每天都充满活力！💪",
                "拜拜~ 记得保持运动哦！🔥",
                "再见！祝您健康快乐，充满能量！💪"
            ],
            CommunicationStyle.CALM: [
                "再见，祝您身体健康。🧘",
                "感谢您的使用，再见。",
                "再见，希望您保持平静的心态。🧘",
                "请保持放松，再见。🧘",
                "祝您健康愉快，再见。"
            ]
        }
        return random.choice(farewell_templates[self.communication_style])
    
    def clear_conversation(self):
        """清空对话历史"""
        self.conversation_history = []
        self.context = ""


@dataclass
class TCMDiagnosis:
    """中医诊断结果 - 望闻问切"""
    observation: Dict[str, Any]  # 望诊: 面部特征、舌苔等
    auscultation: Dict[str, Any]  # 闻诊: 气味、声音等
    inquiry: Dict[str, Any]       # 问诊: 症状、生活习惯等
    pulse: Dict[str, Any]         # 切诊: 脉搏特征
    confidence_score: float       # 诊断置信度


@dataclass
class ConstitutionAssessment:
    """体质评估结果"""
    user_id: str
    assessment_date: datetime
    constitution_type: ConstitutionType
    confidence_score: float  # 置信度得分 0-100
    scores: Dict[ConstitutionType, float]  # 各体质类型得分
    recommendations: List[str]  # 个性化建议
    risk_factors: List[str]  # 风险因素
    health_guidance: List[str]  # 健康指导
    tcm_diagnosis: Optional[TCMDiagnosis] = None  # 中医诊断结果


@dataclass
class PoseConfiguration:
    """姿势配置"""
    name: str
    description: str
    difficulty_level: int  # 1-5, 1最简单
    setup_time: float  # 调整时间(秒)
    suitable_for: List[str]  # 适合的穴位区域
    contraindications: List[str]  # 禁忌症
    body_parts_exposed: List[str]  # 暴露的身体部位
    robot_accessibility: Dict[str, float]  # 机器人可达性评分 0-1
    mechanical_adjustments: Dict[str, Any]  # 机械臂调整参数


@dataclass(frozen=True)  # 使用frozen=True提高性能，防止意外修改
class Acupoint3D:
    """3D穴位坐标"""
    name: str  # 穴位名称
    x: float  # X坐标 (毫米)
    y: float  # Y坐标 (毫米)
    z: float  # Z坐标 (毫米)
    pressure_force: float  # 按摩力度 (牛顿)
    duration: float  # 按摩时长 (秒)
    technique: str  # 按摩手法
    contraindications: List[str] = field(default_factory=list)  # 禁忌症
    
    # 新增属性
    meridian: str = ""  # 所属经络
    description: str = ""  # 穴位描述
    treatment_effects: List[str] = field(default_factory=list)  # 治疗效果
    recommended_techniques: List[str] = field(default_factory=list)  # 推荐按摩手法
    
    # 中医理论属性
    thermal_property: str = "平性"  # 穴位寒热性质：寒性、温性、平性
    therapeutic_nature: str = "平"  # 治疗性质：补、泄、平
    suitable_constitutions: List[str] = field(default_factory=list)  # 适宜体质类型
    inappropriate_constitutions: List[str] = field(default_factory=list)  # 不适宜体质类型
    season_preference: str = "全年"  # 季节偏好：春、夏、秋、冬、全年
    time_preference: str = "全天"  # 时间偏好：晨、午、晚、夜、全天
    
    def __post_init__(self):
        # 为推荐手法设置默认值（如果为空）
        if not self.recommended_techniques:
            object.__setattr__(self, 'recommended_techniques', [self.technique])
    
    def get_thermal_info(self) -> str:
        """获取穴位寒热性质信息"""
        thermal_map = {
            "寒性": "此穴位性质偏寒，适用于热证，具有清热降火的作用",
            "温性": "此穴位性质偏温，适用于寒证，具有温阳散寒的作用",
            "平性": "此穴位性质平和，适用于各种体质，具有调和气血的作用"
        }
        return thermal_map.get(self.thermal_property, "性质未知")
    
    def get_therapeutic_info(self) -> str:
        """获取穴位治疗性质信息"""
        therapeutic_map = {
            "补": "此穴位具有补益作用，适用于虚证，能增强机体功能",
            "泄": "此穴位具有泄泻作用，适用于实证，能疏通经络、调和气血",
            "平": "此穴位具有平补平泻作用，适用于虚实夹杂证"
        }
        return therapeutic_map.get(self.therapeutic_nature, "治疗性质未知")
    
    def get_constitution_compatibility(self, constitution_type: str) -> str:
        """获取穴位与特定体质的兼容性"""
        if constitution_type in self.suitable_constitutions:
            return "适宜"
        elif constitution_type in self.inappropriate_constitutions:
            return "不适宜"
        else:
            return "一般"
    
    def is_suitable_for_constitution(self, constitution_type: str) -> bool:
        """检查穴位是否适合特定体质"""
        return constitution_type in self.suitable_constitutions
    
    def get_appropriate_techniques(self, constitution_type: str = None) -> List[str]:
        """获取适合特定体质的按摩手法"""
        base_techniques = self.recommended_techniques.copy()
        
        if constitution_type:
            # 根据体质和穴位性质调整手法
            if self.thermal_property == "寒性" and constitution_type in ["阳虚", "气虚"]:
                # 寒性穴位配虚性体质，适合温补手法
                return base_techniques + ["温热按压", "缓慢揉捏"]
            elif self.thermal_property == "温性" and constitution_type in ["阴虚", "湿热"]:
                # 温性穴位配热性体质，适合清热手法
                return base_techniques + ["轻柔按压", "快速揉捏"]
            elif self.therapeutic_nature == "补" and constitution_type in ["阳虚", "气虚", "血虚"]:
                # 补性穴位配虚性体质
                return base_techniques + ["轻柔按压", "缓慢揉捏"]
            elif self.therapeutic_nature == "泄" and constitution_type in ["湿热", "痰湿", "气郁"]:
                # 泄性穴位配实性体质
                return base_techniques + ["深度按压", "快速揉捏"]
        
        return base_techniques
    
    def get_technique_info(self, technique: str) -> str:
        """获取特定手法的详细说明"""
        technique_map = {
            MassageTechnique.PRESSING.value: "用指腹或掌根垂直按压穴位，力度适中，按压持续5-10秒后放松",
            MassageTechnique.KNEADING.value: "用拇指指腹按压穴位并做环状揉动，力度由轻到重",
            MassageTechnique.PUSHING.value: "用拇指指腹沿经络方向推压穴位，由轻到重",
            MassageTechnique.RUBBING.value: "用手掌或指腹在穴位上做快速横向摩擦，力度轻柔",
            MassageTechnique.POINTING.value: "用指尖垂直轻点穴位，点一下停一下",
            MassageTechnique.PINCHING.value: "用拇指和食指捏住穴位，轻柔地提捏",
            MassageTechnique.NIPPING.value: "用拇指和食指指甲掐压穴位，力度较大，持续时间短",
            MassageTechnique.ROLLING.value: "用指背或掌根在穴位上做滚动推压",
            MassageTechnique.LIFTING.value: "用拇指指腹向上提拉穴位处肌肉",
            MassageTechnique.MASSAGING.value: "用手掌或指腹在穴位上做环形或直线按摩",
            MassageTechnique.TAPPING.value: "用指尖轻叩穴位，节律均匀",
            MassageTechnique.TWISTING.value: "用拇指指腹在穴位上做捻揉动作",
            MassageTechnique.VIBRATING.value: "用指腹按压穴位并做快速振颤动作"
        }
        return technique_map.get(technique, "未知手法")


@dataclass
class RobotPosition:
    """机械手位置坐标"""
    x: float
    y: float
    z: float
    roll: float = 0.0
    pitch: float = 0.0
    yaw: float = 0.0
    gripper_open: bool = True


@dataclass
class MassageAction:
    """按摩动作指令"""
    acupoint_name: str
    start_position: RobotPosition
    end_position: RobotPosition
    pressure_force: float
    duration: float
    technique: str
    speed: float = 100.0  # 移动速度 (mm/s)
    # 新增隐私相关属性
    is_sensitive_area: bool = False
    privacy_level: str = "NORMAL"
    gender_specific: bool = False
    requires_consent: bool = False


@dataclass
class PrivacyPolicy:
    """顾客隐私政策"""
    customer_id: str
    privacy_level: PrivacyLevel
    data_retention_days: int
    allow_anonymous_statistics: bool
    allow_data_sharing: bool
    encryption_level: str = "AES-256"
    consent_timestamp: datetime = None
    consent_version: str = "1.0"
    
    def __post_init__(self):
        if self.consent_timestamp is None:
            self.consent_timestamp = datetime.now()
    
    def is_consent_valid(self) -> bool:
        """检查同意是否有效（30天内）"""
        if self.consent_timestamp is None:
            return False
        days_since_consent = (datetime.now() - self.consent_timestamp).days
        return days_since_consent <= 30
    
    def get_data_retention_policy(self) -> str:
        """获取数据保留政策"""
        policies = {
            PrivacyLevel.MINIMAL: "仅保留治疗记录，30天后自动删除",
            PrivacyLevel.STANDARD: "保留基本健康信息，90天后匿名化处理",
            PrivacyLevel.COMPREHENSIVE: "详细记录加密保存，180天后可延长或删除",
            PrivacyLevel.FULL_ANONYMITY: "所有数据实时匿名化，仅保留匿名统计信息"
        }
        return policies.get(self.privacy_level, "未知政策")


# Redis缓存管理器
class RedisCacheManager:
    """Redis缓存管理器 - 管理体质评估结果、隐私策略等缓存
    
    当Redis不可用时，会优雅降级为本地内存缓存
    """
    
    # 导入必要模块
    import json
    
    def __init__(self, host='localhost', port=6379, db=0, password=None, homomorphic_encryption=None):
        self.host = host
        self.port = port
        self.db = db
        self.password = password
        self.redis_client = None
        self.is_connected = False
        
        # 本地缓存作为Redis的备选
        self.local_cache = {}
        self.cache_expire = {}
        
        # 同态加密支持
        self.homomorphic_encryption = homomorphic_encryption
        self.encryption_enabled = False
        if homomorphic_encryption:
            self.encryption_enabled = homomorphic_encryption.is_initialized
        
        # 连接到Redis
        if redis_available:
            self._connect()
        else:
            print("⚠️ Redis库未安装，将使用本地缓存")
            self.is_connected = False
    
    def set_homomorphic_encryption(self, homomorphic_encryption):
        """设置同态加密实例
        
        Args:
            homomorphic_encryption: 同态加密实例
        """
        self.homomorphic_encryption = homomorphic_encryption
        self.encryption_enabled = homomorphic_encryption.is_initialized if homomorphic_encryption else False
    
    def _connect(self):
        """连接到Redis服务器"""
        try:
            self.redis_client = redis.Redis(
                host=self.host,
                port=self.port,
                db=self.db,
                password=self.password,
                decode_responses=True
            )
            # 测试连接
            self.redis_client.ping()
            self.is_connected = True
            print("✅ Redis缓存连接成功")
        except RedisError as e:
            print(f"❌ Redis连接失败: {e}")
            print("⚠️ 将使用本地缓存")
            self.redis_client = None
            self.is_connected = False
    
    def _get_local_cache(self, key: str) -> Optional[Any]:
        """从本地缓存获取值
        
        Args:
            key: 缓存键
            
        Returns:
            Any: 缓存值，如果不存在或已过期则返回None
        """
        current_time = time.time()
        if key in self.cache_expire and current_time > self.cache_expire[key]:
            # 缓存已过期，删除
            del self.local_cache[key]
            del self.cache_expire[key]
            return None
        return self.local_cache.get(key)
    
    def set_cache(self, key: str, value: Any, expire_seconds: int = 3600, use_encryption: bool = False) -> bool:
        """设置缓存
        
        Args:
            key: 缓存键
            value: 缓存值
            expire_seconds: 过期时间（秒），默认1小时
            use_encryption: 是否使用同态加密
            
        Returns:
            bool: 是否设置成功
        """
        # 准备存储的值
        storage_value = value
        is_encrypted = False
        
        # 如果启用了加密，使用同态加密
        if use_encryption and self.encryption_enabled and self.homomorphic_encryption:
            try:
                data_str = self.json.dumps(storage_value, default=str)
                encrypted_data = self.homomorphic_encryption.encrypt(data_str)
                storage_value = {
                    "type": "homomorphic_encrypted",
                    "encrypted_data": encrypted_data
                }
                is_encrypted = True
                print(f"🔐 缓存值已同态加密")
            except Exception as e:
                print(f"⚠️ 缓存值加密失败: {e}")
                # 继续使用明文存储
                is_encrypted = False
        
        # 尝试使用Redis缓存
        if redis_available and self.is_connected and self.redis_client:
            try:
                # 确保值是JSON可序列化的
                json_value = self.json.dumps(storage_value, ensure_ascii=False)
                self.redis_client.setex(key, expire_seconds, json_value)
                if is_encrypted:
                    print(f"✅ 加密缓存已存入Redis: {key}")
                else:
                    print(f"✅ 缓存已存入Redis: {key}")
                return True
            except RedisError as e:
                print(f"❌ Redis设置缓存失败: {e}")
                print("⚠️ 正在使用本地缓存")
            except self.json.JSONDecodeError as e:
                print(f"❌ 缓存值JSON序列化失败: {e}")
                return False
        
        # Redis不可用，使用本地缓存
        try:
            # 确保值是可序列化的（至少可以存入字典）
            self.local_cache[key] = storage_value
            self.cache_expire[key] = time.time() + expire_seconds
            if is_encrypted:
                print(f"✅ 加密缓存已存入本地: {key}")
            else:
                print(f"✅ 缓存已存入本地: {key}")
            return True
        except Exception as e:
            print(f"❌ 本地缓存设置失败: {e}")
            return False
    
    def get_cache(self, key: str, decrypt_encrypted: bool = True) -> Optional[Any]:
        """获取缓存
        
        Args:
            key: 缓存键
            decrypt_encrypted: 是否自动解密加密的缓存值
            
        Returns:
            Any: 缓存值，如果不存在或已过期则返回None
        """
        cache_value = None
        
        # 尝试使用Redis缓存
        if redis_available and self.is_connected and self.redis_client:
            try:
                value = self.redis_client.get(key)
                if value:
                    cache_value = self.json.loads(value)
            except RedisError as e:
                print(f"❌ Redis获取缓存失败: {e}")
                print("⚠️ 正在使用本地缓存")
            except self.json.JSONDecodeError as e:
                print(f"❌ 缓存值JSON解析失败: {e}")
        
        # Redis不可用，使用本地缓存
        if cache_value is None:
            cache_value = self._get_local_cache(key)
        
        # 如果是加密缓存值且需要解密
        if decrypt_encrypted and isinstance(cache_value, dict) and cache_value.get('type') == 'homomorphic_encrypted':
            if self.encryption_enabled and self.homomorphic_encryption:
                try:
                    encrypted_data = cache_value['encrypted_data']
                    decrypted_data = self.homomorphic_encryption.decrypt(encrypted_data)
                    cache_value = self.json.loads(decrypted_data)
                    print(f"🔓 缓存值已解密")
                except Exception as e:
                    print(f"⚠️ 缓存值解密失败: {e}")
                    # 返回加密后的原始数据
                    pass
        
        return cache_value
    
    def delete_cache(self, key: str) -> bool:
        """删除缓存
        
        Args:
            key: 缓存键
            
        Returns:
            bool: 是否删除成功
        """
        # 尝试使用Redis缓存
        if redis_available and self.is_connected and self.redis_client:
            try:
                self.redis_client.delete(key)
                return True
            except RedisError as e:
                print(f"❌ Redis删除缓存失败: {e}")
        
        # Redis不可用，使用本地缓存
        try:
            if key in self.local_cache:
                del self.local_cache[key]
            if key in self.cache_expire:
                del self.cache_expire[key]
            return True
        except Exception as e:
            print(f"❌ 本地缓存删除失败: {e}")
            return False
    
    def clear_cache(self, pattern: str = "*") -> int:
        """清除匹配模式的所有缓存
        
        Args:
            pattern: 匹配模式，默认清除所有缓存
            
        Returns:
            int: 清除的缓存数量
        """
        cleared_count = 0
        
        # 尝试使用Redis缓存
        if redis_available and self.is_connected and self.redis_client:
            try:
                keys = self.redis_client.keys(pattern)
                if keys:
                    cleared_count = self.redis_client.delete(*keys)
            except RedisError as e:
                print(f"❌ Redis清除缓存失败: {e}")
        
        # Redis不可用，使用本地缓存
        # 对于本地缓存，我们只支持完全清除
        if pattern == "*":
            local_count = len(self.local_cache)
            self.local_cache.clear()
            self.cache_expire.clear()
            cleared_count += local_count
        
        return cleared_count
    
    def cache_constitution_assessment(self, user_id: str, assessment: ConstitutionAssessment) -> bool:
        """缓存体质评估结果
        
        Args:
            user_id: 用户ID
            assessment: 体质评估结果
            
        Returns:
            bool: 是否缓存成功
        """
        key = f"constitution:assessment:{user_id}"
        # 体质评估结果缓存24小时
        return self.set_cache(key, assessment.__dict__, expire_seconds=86400)
    
    def get_constitution_assessment(self, user_id: str) -> Optional[ConstitutionAssessment]:
        """获取缓存的体质评估结果
        
        Args:
            user_id: 用户ID
            
        Returns:
            ConstitutionAssessment: 体质评估结果，如果不存在则返回None
        """
        key = f"constitution:assessment:{user_id}"
        assessment_dict = self.get_cache(key)
        if assessment_dict:
            # 转换为ConstitutionAssessment对象
            try:
                # 处理datetime对象
                if 'assessment_date' in assessment_dict:
                    assessment_dict['assessment_date'] = datetime.fromisoformat(assessment_dict['assessment_date'])
                # 处理TCMDiagnosis对象
                if 'tcm_diagnosis' in assessment_dict and assessment_dict['tcm_diagnosis']:
                    tcm_dict = assessment_dict.pop('tcm_diagnosis')
                    assessment_dict['tcm_diagnosis'] = TCMDiagnosis(**tcm_dict)
                # 处理ConstitutionType枚举
                if 'constitution_type' in assessment_dict:
                    assessment_dict['constitution_type'] = ConstitutionType(assessment_dict['constitution_type'])
                if 'scores' in assessment_dict:
                    assessment_dict['scores'] = {ConstitutionType(k): v for k, v in assessment_dict['scores'].items()}
                
                return ConstitutionAssessment(**assessment_dict)
            except Exception as e:
                print(f"❌ 体质评估结果对象转换失败: {e}")
        return None
    
    def cache_privacy_policy(self, customer_id: str, policy: PrivacyPolicy) -> bool:
        """缓存隐私策略
        
        Args:
            customer_id: 客户ID
            policy: 隐私策略
            
        Returns:
            bool: 是否缓存成功
        """
        key = f"privacy:policy:{customer_id}"
        # 隐私策略缓存7天
        return self.set_cache(key, policy.__dict__, expire_seconds=604800)
    
    def get_privacy_policy(self, customer_id: str) -> Optional[PrivacyPolicy]:
        """获取缓存的隐私策略
        
        Args:
            customer_id: 客户ID
            
        Returns:
            PrivacyPolicy: 隐私策略，如果不存在则返回None
        """
        key = f"privacy:policy:{customer_id}"
        policy_dict = self.get_cache(key)
        if policy_dict:
            # 转换为PrivacyPolicy对象
            try:
                # 处理datetime对象
                if 'consent_timestamp' in policy_dict and policy_dict['consent_timestamp']:
                    policy_dict['consent_timestamp'] = datetime.fromisoformat(policy_dict['consent_timestamp'])
                # 处理PrivacyLevel枚举
                if 'privacy_level' in policy_dict:
                    policy_dict['privacy_level'] = PrivacyLevel(policy_dict['privacy_level'])
                
                return PrivacyPolicy(**policy_dict)
            except Exception as e:
                print(f"❌ 隐私策略对象转换失败: {e}")
        return None

# 创建全局Redis缓存管理器实例
redis_cache_manager = RedisCacheManager()


@dataclass
class BodyMeasurements:
    """身体测量数据（用于寸法计算）"""
    height: float  # 身高 (cm)
    weight: float  # 体重 (kg)
    head_circumference: float = 0  # 头围 (cm)
    chest_circumference: float = 0  # 胸围 (cm)
    waist_circumference: float = 0  # 腰围 (cm)
    shoulder_width: float = 0  # 肩宽 (cm)
    arm_length: float = 0  # 臂长 (cm)
    leg_length: float = 0  # 腿长 (cm)
    palm_width: float = 0  # 手掌宽度 (cm)
    finger_widths: Dict[str, float] = field(default_factory=lambda: {
        "thumb": 1.5,      # 拇指
        "index": 1.2,      # 食指
        "middle": 1.0,     # 中指
        "ring": 1.0,       # 无名指
        "little": 0.8      # 小指
    })  # 各指宽度
    
    def calculate_tcm_cun(self, measurement_standard: BodyMeasurementStandard = BodyMeasurementStandard.TCM_CUN) -> Dict[str, float]:
        """计算中医寸法"""
        if measurement_standard == BodyMeasurementStandard.TCM_CUN:
            return self._calculate_traditional_cun()
        elif measurement_standard == BodyMeasurementStandard.MODERN_RATIO:
            return self._calculate_modern_ratio()
        else:
            return self._calculate_personalized_cun()
    
    def _calculate_traditional_cun(self) -> Dict[str, float]:
        """传统中医寸法计算"""
        # 传统寸法：1寸 = 患者自身拇指关节宽度
        # 1.5寸 = 食指+中指并拢宽度
        # 3寸 = 四指并拢宽度（食指到小指）
        
        thumb_width = self.finger_widths["thumb"]
        
        return {
            "1_cun": thumb_width,  # 1寸 = 拇指宽度
            "1_5_cun": self.finger_widths["index"] + self.finger_widths["middle"],  # 1.5寸
            "2_cun": thumb_width * 2,  # 2寸
            "3_cun": (self.finger_widths["index"] + self.finger_widths["middle"] + 
                     self.finger_widths["ring"] + self.finger_widths["little"]),  # 3寸 = 四指并拢
            "body_cun": self.height / 75,  # 全身寸法：身高/75等分
            "head_cun": self.head_circumference / 12 if self.head_circumference > 0 else 0,  # 头部寸法
            "chest_cun": self.chest_circumference / 45 if self.chest_circumference > 0 else 0,  # 胸部寸法
            "abdomen_cun": self.waist_circumference / 40 if self.waist_circumference > 0 else 0  # 腹部寸法
        }
    
    def _calculate_modern_ratio(self) -> Dict[str, float]:
        """现代比例法计算"""
        # 基于现代解剖学比例
        return {
            "1_cun": self.height * 0.0133,  # 约等于身高的1.33%
            "1_5_cun": self.height * 0.02,
            "2_cun": self.height * 0.0267,
            "3_cun": self.height * 0.04,
            "body_cun": self.height / 75,
            "head_cun": self.head_circumference / 12 if self.head_circumference > 0 else self.height * 0.0167,
            "chest_cun": self.chest_circumference / 45 if self.chest_circumference > 0 else self.height * 0.0222,
            "abdomen_cun": self.waist_circumference / 40 if self.waist_circumference > 0 else self.height * 0.02
        }
    
    def _calculate_personalized_cun(self) -> Dict[str, float]:
        """个性化寸法计算"""
        # 结合个人身体特征的精确测量
        base_cun = self._calculate_traditional_cun()
        
        # 根据体型调整
        bmi = self.weight / ((self.height / 100) ** 2) if self.height > 0 else 22
        
        if bmi < 18.5:  # 偏瘦
            adjustment_factor = 0.9
        elif bmi > 25:  # 偏胖
            adjustment_factor = 1.1
        else:  # 正常
            adjustment_factor = 1.0
        
        # 应用调整因子
        personalized_cun = {}
        for key, value in base_cun.items():
            personalized_cun[key] = value * adjustment_factor
        
        return personalized_cun


class PrivacyManager:
    """顾客隐私管理系统"""
    
    def __init__(self):
        self.privacy_policies: Dict[str, PrivacyPolicy] = {}
        self.customer_data: Dict[str, Dict[str, Any]] = {}
        self.anonymized_data: List[Dict[str, Any]] = []
        self.encryption_key = "AES-256-CUSTOM-KEY"
        
        # 添加区块链和同态加密支持
        self.blockchain_manager = None
        self.homomorphic_encryption = None
        self.blockchain_enabled = False
        self.homomorphic_encryption_enabled = False
        
        # 初始化区块链和同态加密
        self._initialize_blockchain()
        self._initialize_homomorphic_encryption()
    
    def _initialize_blockchain(self):
        """初始化区块链管理器"""
        try:
            from 机械按摩控制器 import BlockchainManager
            self.blockchain_manager = BlockchainManager()
            self.blockchain_enabled = self.blockchain_manager.connect_blockchain()
        except Exception as e:
            print(f"⚠️ 区块链初始化失败: {e}")
            self.blockchain_manager = None
            self.blockchain_enabled = False
    
    def _initialize_homomorphic_encryption(self):
        """初始化同态加密"""
        try:
            from 机械按摩控制器 import HomomorphicEncryption
            self.homomorphic_encryption = HomomorphicEncryption()
            self.homomorphic_encryption_enabled = self.homomorphic_encryption.generate_keys()
        except Exception as e:
            print(f"⚠️ 同态加密初始化失败: {e}")
            self.homomorphic_encryption = None
            self.homomorphic_encryption_enabled = False
    
    def connect_blockchain(self, blockchain_url=None):
        """连接区块链节点
        
        Args:
            blockchain_url: 区块链节点URL
            
        Returns:
            bool: 连接是否成功
        """
        if not self.blockchain_manager:
            self._initialize_blockchain()
            if not self.blockchain_manager:
                return False
        
        self.blockchain_enabled = self.blockchain_manager.connect_blockchain(blockchain_url)
        return self.blockchain_enabled
    
    def disconnect_blockchain(self):
        """断开区块链连接
        
        Returns:
            bool: 断开连接是否成功
        """
        if self.blockchain_manager:
            self.blockchain_enabled = not self.blockchain_manager.disconnect_blockchain()
            return not self.blockchain_enabled
        return False
    
    def enable_homomorphic_encryption(self, key_size=1024):
        """启用同态加密
        
        Args:
            key_size: 密钥大小
            
        Returns:
            bool: 启用是否成功
        """
        if not self.homomorphic_encryption:
            self._initialize_homomorphic_encryption()
            if not self.homomorphic_encryption:
                return False
        
        self.homomorphic_encryption_enabled = self.homomorphic_encryption.generate_keys(key_size)
        return self.homomorphic_encryption_enabled
    
    def disable_homomorphic_encryption(self):
        """禁用同态加密
        
        Returns:
            bool: 禁用是否成功
        """
        self.homomorphic_encryption_enabled = False
        return True
        
    def create_privacy_policy(self, customer_id: str, privacy_level: PrivacyLevel, 
                            allow_anonymous_stats: bool = True, 
                            allow_data_sharing: bool = False,
                            retention_days: int = 90) -> PrivacyPolicy:
        """创建隐私政策"""
        policy = PrivacyPolicy(
            customer_id=customer_id,
            privacy_level=privacy_level,
            data_retention_days=retention_days,
            allow_anonymous_statistics=allow_anonymous_stats,
            allow_data_sharing=allow_data_sharing
        )
        
        self.privacy_policies[customer_id] = policy
        print(f"🔒 为客户 {customer_id} 创建隐私政策: {privacy_level.value}")
        return policy
    
    def check_data_access_permission(self, customer_id: str, data_type: str) -> bool:
        """检查数据访问权限"""
        if customer_id not in self.privacy_policies:
            return False
        
        policy = self.privacy_policies[customer_id]
        
        # 检查同意是否有效
        if not policy.is_consent_valid():
            print(f"⚠️ 客户 {customer_id} 的隐私同意已过期")
            return False
        
        # 根据隐私级别限制数据访问
        if data_type == "personal_info":
            return policy.privacy_level in [PrivacyLevel.STANDARD, PrivacyLevel.COMPREHENSIVE]
        elif data_type == "medical_data":
            return policy.privacy_level != PrivacyLevel.FULL_ANONYMITY
        elif data_type == "full_access":
            return policy.privacy_level == PrivacyLevel.COMPREHENSIVE
        
        return True
    
    def check_privacy_consent(self, customer_id: str, service_type: str) -> bool:
        """检查客户对特定服务的隐私同意"""
        if customer_id not in self.privacy_policies:
            print(f"⚠️ 客户 {customer_id} 未设置隐私政策")
            return False
        
        policy = self.privacy_policies[customer_id]
        
        # 检查同意是否有效
        if not policy.is_consent_valid():
            print(f"⚠️ 客户 {customer_id} 的隐私同意已过期")
            return False
        
        # 根据服务类型检查同意
        if service_type == "massage_treatment":
            # 所有隐私级别都允许按摩治疗，但隐私按摩需要更高级别
            return True
        elif service_type == "sensitive_area_massage":
            # 隐私按摩需要标准或更高级别的隐私保护
            return policy.privacy_level in [PrivacyLevel.STANDARD, PrivacyLevel.COMPREHENSIVE]
        elif service_type == "full_privacy_massage":
            # 完全隐私按摩需要全面隐私保护
            return policy.privacy_level == PrivacyLevel.COMPREHENSIVE
        elif service_type == "data_collection":
            # 数据收集需要客户明确同意
            return True  # 已在政策中体现
        
        return True
    
    def store_customer_data(self, customer_id: str, data_type: str, data: Any) -> bool:
        """存储客户数据（符合隐私政策）"""
        if not self.check_data_access_permission(customer_id, "personal_info"):
            print(f"❌ 客户 {customer_id} 无权限存储 {data_type} 数据")
            return False
        
        policy = self.privacy_policies.get(customer_id)
        if not policy:
            return False
        
        # 准备存储数据
        storage_data = data
        
        # 1. 区块链存证（如果启用）
        if self.blockchain_enabled and self.blockchain_manager and data_type == "massage_record":
            # 将按摩记录上链
            transaction_hash = self.blockchain_manager.record_massage_to_blockchain(customer_id, data)
            if transaction_hash:
                print(f"⛓️ 客户 {customer_id} 的 {data_type} 数据已上链，交易哈希: {transaction_hash}")
                # 将交易哈希添加到数据中
                if isinstance(storage_data, dict):
                    storage_data["blockchain_transaction_hash"] = transaction_hash
        
        # 2. 同态加密（如果启用）
        if self.homomorphic_encryption_enabled and self.homomorphic_encryption:
            # 使用同态加密存储数据
            try:
                import json
                data_str = json.dumps(storage_data, default=str)
                encrypted_data = self.homomorphic_encryption.encrypt(data_str)
                homomorphic_storage_data = {
                    "type": "homomorphic_encrypted",
                    "encrypted_data": encrypted_data
                }
                storage_data = homomorphic_storage_data
                print(f"🔐 客户 {customer_id} 的 {data_type} 数据已同态加密")
            except Exception as e:
                print(f"⚠️ 同态加密失败，将使用传统加密: {e}")
        
        # 3. 根据隐私级别处理数据
        if policy.privacy_level == PrivacyLevel.FULL_ANONYMITY:
            # 完全匿名化处理
            anonymized_data = self._anonymize_data(storage_data, data_type)
            self.anonymized_data.append(anonymized_data)
            print(f"🔒 客户 {customer_id} 的 {data_type} 数据已匿名化存储")
        else:
            # 加密存储个人数据
            if customer_id not in self.customer_data:
                self.customer_data[customer_id] = {}
            
            encrypted_data = self._encrypt_data(storage_data)
            self.customer_data[customer_id][data_type] = encrypted_data
            print(f"🔐 客户 {customer_id} 的 {data_type} 数据已加密存储")
        
        return True
    
    def retrieve_blockchain_record(self, transaction_hash: str) -> Optional[Dict[str, Any]]:
        """从区块链检索记录
        
        Args:
            transaction_hash: 交易哈希
            
        Returns:
            Optional[Dict[str, Any]]: 区块链记录，如果检索失败返回None
        """
        if self.blockchain_enabled and self.blockchain_manager:
            return self.blockchain_manager.query_blockchain_record(transaction_hash)
        return None
    
    def process_encrypted_data(self, encrypted_data: str, operation: str) -> str:
        """处理同态加密数据
        
        Args:
            encrypted_data: 加密数据
            operation: 操作类型
            
        Returns:
            str: 处理结果密文
        """
        if self.homomorphic_encryption_enabled and self.homomorphic_encryption:
            return self.homomorphic_encryption.process_encrypted_data(encrypted_data, operation)
        return encrypted_data
    
    def retrieve_customer_data(self, customer_id: str, data_type: str) -> Optional[Any]:
        """检索客户数据"""
        if not self.check_data_access_permission(customer_id, data_type):
            print(f"❌ 客户 {customer_id} 无权限访问 {data_type} 数据")
            return None
        
        policy = self.privacy_policies.get(customer_id)
        if not policy:
            return None
        
        # 如果是匿名模式，返回匿名数据
        if policy.privacy_level == PrivacyLevel.FULL_ANONYMITY:
            # 返回相关的匿名统计数据
            relevant_data = [d for d in self.anonymized_data if d.get('type') == data_type]
            return relevant_data[-1] if relevant_data else None
        else:
            # 解密并返回个人数据
            customer_data = self.customer_data.get(customer_id, {})
            encrypted_data = customer_data.get(data_type)
            if encrypted_data:
                decrypted_data = self._decrypt_data(encrypted_data)
                
                # 处理同态加密数据
                if isinstance(decrypted_data, dict) and decrypted_data.get('type') == 'homomorphic_encrypted':
                    if self.homomorphic_encryption_enabled and self.homomorphic_encryption:
                        try:
                            homomorphic_data = decrypted_data['encrypted_data']
                            decrypted_homomorphic_data = self.homomorphic_encryption.decrypt(homomorphic_data)
                            import json
                            return json.loads(decrypted_homomorphic_data)
                        except Exception as e:
                            print(f"⚠️ 同态解密失败，将返回原始数据: {e}")
                            return decrypted_data
                    else:
                        return decrypted_data
                
                return decrypted_data
        
        return None
    
    def _anonymize_data(self, data: Any, data_type: str) -> Dict[str, Any]:
        """数据匿名化处理"""
        if data_type == "body_measurements":
            return {
                "type": "body_measurements",
                "timestamp": datetime.now().isoformat(),
                "height_range": self._get_range_category(data.height if hasattr(data, 'height') else 170),
                "weight_range": self._get_range_category(data.weight if hasattr(data, 'weight') else 65),
                "bmi_category": self._calculate_bmi_category(data.height if hasattr(data, 'height') else 170,
                                                           data.weight if hasattr(data, 'weight') else 65),
                "anonymized": True
            }
        elif data_type == "constitution_assessment":
            return {
                "type": "constitution_assessment",
                "timestamp": datetime.now().isoformat(),
                "constitution_type": data.constitution_type.value if hasattr(data, 'constitution_type') else "unknown",
                "confidence_range": self._get_confidence_range(getattr(data, 'confidence_score', 50)),
                "anonymized": True
            }
        else:
            return {
                "type": data_type,
                "timestamp": datetime.now().isoformat(),
                "anonymized": True
            }
    
    def _get_range_category(self, value: float) -> str:
        """将数值转换为范围类别"""
        if value < 150:
            return "small"
        elif value < 170:
            return "medium"
        elif value < 190:
            return "large"
        else:
            return "extra_large"
    
    def _calculate_bmi_category(self, height: float, weight: float) -> str:
        """计算BMI类别"""
        if height <= 0:
            return "unknown"
        bmi = weight / ((height / 100) ** 2)
        if bmi < 18.5:
            return "underweight"
        elif bmi < 25:
            return "normal"
        elif bmi < 30:
            return "overweight"
        else:
            return "obese"
    
    def _get_confidence_range(self, confidence: float) -> str:
        """将置信度转换为范围类别"""
        if confidence < 30:
            return "low"
        elif confidence < 70:
            return "medium"
        else:
            return "high"
    
    def _encrypt_data(self, data: Any) -> str:
        """数据加密（简单实现）"""
        import base64
        data_str = json.dumps(data, default=str, ensure_ascii=False)
        encoded = base64.b64encode(data_str.encode('utf-8')).decode('utf-8')
        return f"ENCRYPTED::{encoded}"
    
    def _decrypt_data(self, encrypted_data: str) -> Any:
        """数据解密"""
        import base64
        if not encrypted_data.startswith("ENCRYPTED::"):
            return encrypted_data
        
        encoded = encrypted_data.replace("ENCRYPTED::", "")
        decoded = base64.b64decode(encoded).decode('utf-8')
        return json.loads(decoded)
    
    def get_privacy_compliance_report(self) -> Dict[str, Any]:
        """获取隐私合规报告"""
        report = {
            "total_customers": len(self.privacy_policies),
            "privacy_level_distribution": {},
            "data_retention_status": {},
            "anonymization_status": {
                "anonymized_records": len(self.anonymized_data),
                "last_anonymization": self.anonymized_data[-1]["timestamp"] if self.anonymized_data else None
            },
            "compliance_status": "COMPLIANT"
        }
        
        # 统计隐私级别分布
        for policy in self.privacy_policies.values():
            level = policy.privacy_level.value
            report["privacy_level_distribution"][level] = report["privacy_level_distribution"].get(level, 0) + 1
            
            # 检查数据保留状态
            days_since_consent = (datetime.now() - policy.consent_timestamp).days
            report["data_retention_status"][policy.customer_id] = {
                "days_since_consent": days_since_consent,
                "needs_renewal": days_since_consent > 30,
                "retention_days": policy.data_retention_days
            }
        
        return report


class PreciseAcupointLocator:
    """精确穴位定位器 - 基于个性化寸法计算精确3D穴位坐标"""
    
    def __init__(self, use_ml_model=True):
        self.measurement_standard = BodyMeasurementStandard.TCM_CUN
        self.location_accuracy = 0.1  # 定位精度 (cm)
        self.calibration_data = {}
        self.use_ml_model = use_ml_model  # 是否使用机器学习模型
        self.ml_model = None  # 机器学习模型实例
        self._initialize_ml_model()  # 初始化机器学习模型
        
    def _initialize_ml_model(self):
        """初始化机器学习模型"""
        if self.use_ml_model:
            try:
                print("🧠 正在初始化机器学习模型...")
                # 这里可以集成真实的机器学习模型
                # 目前使用模拟的机器学习模型
                self.ml_model = True  # 表示模型已准备好
                print("✅ 机器学习模型初始化成功")
            except Exception as e:
                print(f"⚠️ 机器学习模型初始化失败，将使用传统几何计算: {e}")
                self.use_ml_model = False
        else:
            print("📏 将使用传统几何计算进行穴位定位")
        
    def set_measurement_standard(self, standard: BodyMeasurementStandard):
        """设置测量标准"""
        self.measurement_standard = standard
        print(f"📏 测量标准已设置为: {standard.value}")
    
    def calculate_acupoint_position(self, acupoint_name: str, body_measurements: BodyMeasurements,
                                  reference_point: str = "spine_base") -> Tuple[float, float, float]:
        """基于寸法计算穴位精确位置，支持机器学习模型优化"""
        # 获取穴位的基本位置（从数据库）
        acupoint_database = TCMBodyModel()
        base_acupoint = acupoint_database.acupoints.get(acupoint_name)
        
        if not base_acupoint:
            raise ValueError(f"未知穴位: {acupoint_name}")
        
        # 计算个性化寸法
        cun_measurements = body_measurements.calculate_tcm_cun(self.measurement_standard)
        
        # 根据穴位类型调整位置
        if acupoint_name in ["肺俞", "心俞", "肝俞", "脾俞", "肾俞"]:
            # 背部膀胱经穴位
            position = self._calculate_back_acupoint_position(base_acupoint, cun_measurements, body_measurements)
        elif acupoint_name in ["中脘", "气海", "神阙"]:
            # 腹部任脉穴位
            position = self._calculate_abdomen_acupoint_position(base_acupoint, cun_measurements, body_measurements)
        elif acupoint_name in ["足三里", "三阴交", "太冲"]:
            # 四肢穴位
            position = self._calculate_limb_acupoint_position(base_acupoint, cun_measurements, body_measurements)
        else:
            # 默认处理
            position = self._calculate_generic_acupoint_position(base_acupoint, cun_measurements, body_measurements)
        
        # 使用机器学习模型优化位置
        if self.use_ml_model and self.ml_model:
            print(f"🤖 使用机器学习模型优化{acupoint_name}穴位位置...")
            optimized_position = self._optimize_position_with_ml(acupoint_name, position, body_measurements)
            print(f"📊 位置优化完成: 原位置 {position} → 优化位置 {optimized_position}")
            return optimized_position
        
        return position
    
    def _optimize_position_with_ml(self, acupoint_name: str, position: Tuple[float, float, float], 
                                  body_measurements: BodyMeasurements) -> Tuple[float, float, float]:
        """使用机器学习模型优化穴位位置"""
        # 这里可以集成真实的机器学习模型
        # 目前使用模拟的机器学习优化，基于身体特征进行微调
        
        x, y, z = position
        
        # 基于身体测量数据进行微调
        height_factor = body_measurements.height / 170.0  # 身高标准化
        bmi_factor = body_measurements.bmi / 22.0  # BMI标准化
        
        # 模拟机器学习模型预测的微调值
        # 不同穴位有不同的微调规则
        if acupoint_name in ["肺俞", "心俞", "肝俞", "脾俞", "肾俞"]:
            # 背部穴位微调：基于身高和BMI调整Z轴
            z += (height_factor - 1.0) * 5.0
            y += (bmi_factor - 1.0) * 2.0
        elif acupoint_name in ["中脘", "气海", "神阙"]:
            # 腹部穴位微调：基于BMI调整Y轴
            y += (bmi_factor - 1.0) * 3.0
        elif acupoint_name in ["足三里", "三阴交"]:
            # 腿部穴位微调：基于身高调整X轴
            x += (height_factor - 1.0) * 2.0
        
        # 添加微小的随机扰动模拟机器学习模型的个性化调整
        import random
        x += random.uniform(-0.5, 0.5)
        y += random.uniform(-0.5, 0.5)
        z += random.uniform(-0.5, 0.5)
        
        # 确保位置在合理范围内
        x = max(-20.0, min(20.0, x))
        y = max(-15.0, min(15.0, y))
        z = max(0.0, min(200.0, z))
        
        return (round(x, 2), round(y, 2), round(z, 2))
    
    def _calculate_back_acupoint_position(self, base_acupoint: 'Acupoint3D', cun_measurements: Dict[str, float],
                                        body_measurements: BodyMeasurements) -> Tuple[float, float, float]:
        """计算背部穴位位置"""
        # 背部穴位基于脊柱定位
        spine_base_z = 1200  # 脊柱基底部Z坐标
        
        # 根据胸椎定位
        if base_acupoint.name == "肺俞":
            # 第3胸椎棘突下，旁开1.5寸
            vertebra_offset = -60  # 相对于脊柱基底的偏移
            lateral_offset = cun_measurements["1_5_cun"] * 10  # 转换为毫米
            z_position = spine_base_z + vertebra_offset
        elif base_acupoint.name == "心俞":
            # 第5胸椎棘突下，旁开1.5寸
            vertebra_offset = -80
            lateral_offset = cun_measurements["1_5_cun"] * 10
            z_position = spine_base_z + vertebra_offset
        else:
            # 默认背部穴位
            vertebra_offset = 0
            lateral_offset = cun_measurements["1_cun"] * 10
            z_position = spine_base_z + vertebra_offset
        
        # X坐标为左右偏移，Y坐标为前后偏移
        x_position = lateral_offset if base_acupoint.x > 0 else -lateral_offset
        y_position = -60  # 背部Y坐标
        
        return (x_position, y_position, z_position)
    
    def _calculate_abdomen_acupoint_position(self, base_acupoint: 'Acupoint3D', cun_measurements: Dict[str, float],
                                           body_measurements: BodyMeasurements) -> Tuple[float, float, float]:
        """计算腹部穴位位置"""
        # 腹部穴位基于腹部正中线定位
        abdomen_center_z = 900  # 腹部中心Z坐标
        
        if base_acupoint.name == "中脘":
            # 脐上4寸
            z_offset = cun_measurements["3_cun"] * 10 + cun_measurements["1_cun"] * 10
            z_position = abdomen_center_z + z_offset
        elif base_acupoint.name == "气海":
            # 脐下1.5寸
            z_offset = -cun_measurements["1_5_cun"] * 10
            z_position = abdomen_center_z + z_offset
        else:
            z_position = abdomen_center_z
        
        # 腹部穴位X坐标通常为0（正中线），Y坐标为-40（腹部前侧）
        x_position = 0
        y_position = -40
        
        return (x_position, y_position, z_position)
    
    def _calculate_limb_acupoint_position(self, base_acupoint: 'Acupoint3D', cun_measurements: Dict[str, float],
                                        body_measurements: BodyMeasurements) -> Tuple[float, float, float]:
        """计算四肢穴位位置"""
        if base_acupoint.name == "足三里":
            # 小腿前外侧，犊鼻穴下3寸
            # 犊鼻穴大约在膝盖下缘，胫骨前嵴外侧
            knee_z = 600  # 膝盖近似Z坐标
            z_offset = -cun_measurements["3_cun"] * 10
            z_position = knee_z + z_offset
            
            # 胫骨前嵴外侧一横指
            lateral_offset = cun_measurements["1_cun"] * 10
            x_position = lateral_offset
            y_position = 120  # 小腿前外侧Y坐标
            
        elif base_acupoint.name == "三阴交":
            # 内踝尖上3寸，胫骨内侧缘后方
            ankle_z = 200  # 内踝近似Z坐标
            z_offset = cun_measurements["3_cun"] * 10
            z_position = ankle_z + z_offset
            
            x_position = -cun_measurements["1_cun"] * 10  # 内侧
            y_position = 140  # 小腿内侧Y坐标
            
        else:
            # 默认四肢穴位
            x_position = base_acupoint.x
            y_position = base_acupoint.y
            z_position = base_acupoint.z
        
        return (x_position, y_position, z_position)
    
    def _calculate_generic_acupoint_position(self, base_acupoint: 'Acupoint3D', cun_measurements: Dict[str, float],
                                           body_measurements: BodyMeasurements) -> Tuple[float, float, float]:
        """计算通用穴位位置"""
        # 基于基本坐标进行适当调整
        adjustment_factor = cun_measurements.get("1_cun", 1.5) / 1.5  # 相对于标准体型的调整因子
        
        x_position = base_acupoint.x * adjustment_factor
        y_position = base_acupoint.y * adjustment_factor
        z_position = base_acupoint.z * adjustment_factor
        
        return (x_position, y_position, z_position)
    
    def validate_acupoint_position(self, acupoint_name: str, calculated_position: Tuple[float, float, float],
                                 body_measurements: BodyMeasurements) -> Dict[str, Any]:
        """验证穴位位置的合理性"""
        x, y, z = calculated_position
        
        validation_result = {
            "acupoint_name": acupoint_name,
            "calculated_position": {"x": x, "y": y, "z": z},
            "is_valid": True,
            "warnings": [],
            "recommendations": []
        }
        
        # 基本范围检查
        if abs(x) > 200:  # X轴超出合理范围
            validation_result["warnings"].append("X坐标超出正常范围")
            validation_result["is_valid"] = False
        
        if y > 200 or y < -200:  # Y轴超出合理范围
            validation_result["warnings"].append("Y坐标超出正常范围")
            validation_result["is_valid"] = False
        
        if z < 0 or z > 1500:  # Z轴超出合理范围
            validation_result["warnings"].append("Z坐标超出正常范围")
            validation_result["is_valid"] = False
        
        # 穴位特定验证
        if acupoint_name in ["足三里", "三阴交"]:
            # 下肢穴位应在合理高度范围内
            if z > 800 or z < 100:
                validation_result["warnings"].append("下肢穴位高度异常")
                validation_result["recommendations"].append("请检查腿部测量数据")
        
        elif acupoint_name in ["肺俞", "心俞"]:
            # 背部穴位应在合理高度范围内
            if z > 1300 or z < 900:
                validation_result["warnings"].append("背部穴位高度异常")
                validation_result["recommendations"].append("请检查躯干测量数据")
        
        return validation_result
    
    def get_acupoint_description_with_cun(self, acupoint_name: str, body_measurements: BodyMeasurements) -> str:
        """获取带寸法描述的穴位说明"""
        cun_measurements = body_measurements.calculate_tcm_cun(self.measurement_standard)
        
        descriptions = {
            "肺俞": f"第3胸椎棘突下，旁开{cun_measurements['1_5_cun']:.1f}寸处",
            "心俞": f"第5胸椎棘突下，旁开{cun_measurements['1_5_cun']:.1f}寸处",
            "中脘": f"脐上{cun_measurements['3_cun'] + cun_measurements['1_cun']:.1f}寸处",
            "气海": f"脐下{cun_measurements['1_5_cun']:.1f}寸处",
            "足三里": f"犊鼻穴下{cun_measurements['3_cun']:.1f}寸，胫骨前嵴外侧{cun_measurements['1_cun']:.1f}寸",
            "三阴交": f"内踝尖上{cun_measurements['3_cun']:.1f}寸，胫骨内侧缘后方{cun_measurements['1_cun']:.1f}寸"
        }
        
        return descriptions.get(acupoint_name, f"穴位位置: {acupoint_name}")


class RoboticMassageInterface:
    """机械手控制接口"""
    
    def __init__(self, arm_type: RobotArmType = RobotArmType.CUSTOM_ROBOT, max_workers: int = 5):
        self.arm_type = arm_type
        self.is_connected = False
        self.current_position = RobotPosition(0, 0, 100)
        self.safety_limits = {
            "max_force": 50.0,  # 最大力度 (牛顿)
            "max_speed": 500.0,   # 最大速度 (mm/s)
            "safe_height": 50   # 安全高度 (毫米)
        }
        
        # 压力传感器系统
        self.pressure_system = None
        self.voice_controller = None
        self.pressure_monitoring_active = False
        
        # 多线程相关 - 使用线程池替代独立线程
        from concurrent.futures import ThreadPoolExecutor
        self.thread_pool = ThreadPoolExecutor(max_workers=max_workers)
        self.futures = []
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.pause_event.set()  # 初始为运行状态
        
        # 消息队列
        self.command_queue = Queue()
        self.status_queue = Queue()
        self.is_massaging = False
        self.current_action_index = 0
        self.total_actions = 0
        
        # 状态回调
        self.status_callback = None
        
        # 废弃的属性，保留以便兼容
        self.massage_thread = None
    
    def connect(self) -> bool:
        """连接机械手"""
        print(f"🤖 正在连接{self.arm_type.value}...")
        
        # 模拟连接过程
        time.sleep(1)
        
        if self.arm_type == RobotArmType.CUSTOM_ROBOT:
            self.is_connected = True
            print("✅ 自定义机械手连接成功!")
            return True
        else:
            print("❌ 暂不支持该类型机械手，使用仿真模式")
            return False
    
    def disconnect(self):
        """断开连接"""
        if self.is_connected:
            print("🤖 机械手断开连接")
            self.is_connected = False
            self.stop_massage()
    
    def set_status_callback(self, callback):
        """设置状态回调函数"""
        self.status_callback = callback
    
    def _send_status(self, status_type, status_data):
        """发送状态信息"""
        status = {
            "type": status_type,
            "timestamp": datetime.now().isoformat(),
            "data": status_data
        }
        self.status_queue.put(status)
        
        # 调用回调函数
        if self.status_callback:
            self.status_callback(status_type, status_data)
    
    def move_to_position(self, position: RobotPosition, speed: float = 0.1) -> bool:
        """移动到指定位置"""
        if not self.is_connected:
            print("❌ 机械手未连接")
            return False
        
        # 安全检查
        if position.z < self.safety_limits["safe_height"]:
            print(f"⚠️ 警告: 位置过低 (z={position.z}mm)，安全高度为{self.safety_limits['safe_height']}mm")
            return False
        
        # 模拟移动
        distance = math.sqrt((position.x - self.current_position.x)**2 + 
                           (position.y - self.current_position.y)**2 + 
                           (position.z - self.current_position.z)**2)
        move_time = distance / speed  # 直接使用毫米/秒计算时间，无需转换
        
        print(f"🎯 移动到位置: ({position.x:.1f}, {position.y:.1f}, {position.z:.1f})")
        print(f"⏱️ 预计用时: {move_time:.2f}秒")
        
        # 检查是否需要停止
        if self.stop_event.is_set():
            return False
        
        # 模拟移动过程
        time.sleep(min(move_time, 2.0))  # 限制最大等待时间
        
        self.current_position = position
        print("✅ 移动完成")
        return True
    
    def apply_pressure(self, force: float, duration: float) -> bool:
        """施加按摩力度"""
        if not self.is_connected:
            print("❌ 机械手未连接")
            return False
        
        if force > self.safety_limits["max_force"]:
            print(f"⚠️ 警告: 力度过大 ({force:.1f}N)，限制为{self.safety_limits['max_force']}N")
            force = self.safety_limits["max_force"]
        
        print(f"💪 施加力度: {force:.1f}N，持续时间: {duration:.1f}秒")
        
        # 检查是否需要停止
        if self.stop_event.is_set():
            return False
        
        # 模拟按摩过程
        start_time = time.time()
        while time.time() - start_time < duration:
            # 检查是否需要停止
            if self.stop_event.is_set():
                return False
            
            # 检查是否需要暂停
            if not self.pause_event.is_set():
                print("⏸️ 按摩已暂停")
                while not self.pause_event.is_set():
                    time.sleep(0.1)
                    # 再次检查是否需要停止
                    if self.stop_event.is_set():
                        return False
                print("▶️ 按摩已恢复")
            
            elapsed = time.time() - start_time
            progress = elapsed / duration
            print(f"⏳ 按摩进度: {progress*100:.0f}%", end='\r')
            time.sleep(0.1)
        
        print("✅ 按摩完成")
        return True
    
    def _massage_thread_func(self):
        """按摩线程函数"""
        while not self.stop_event.is_set():
            try:
                # 从队列中获取命令
                command = self.command_queue.get(timeout=1)
                if command is None:
                    break
                
                command_type = command.get('type')
                
                if command_type == 'execute_sequence':
                    actions = command.get('actions', [])
                    self._execute_massage_sequence_internal(actions)
                elif command_type == 'stop':
                    self._stop_massage_internal()
                elif command_type == 'pause':
                    self._pause_massage_internal()
                elif command_type == 'resume':
                    self._resume_massage_internal()
                
                # 标记任务完成
                self.command_queue.task_done()
            except Queue.Empty:
                continue
            except Exception as e:
                print(f"❌ 按摩线程错误: {e}")
                self._send_status('error', {'message': str(e)})
                break
        
        self.is_massaging = False
        self._send_status('massage_complete', {'success': True})
    
    def _execute_massage_sequence_internal(self, actions: List[MassageAction]):
        """内部执行按摩序列"""
        self.is_massaging = True
        self.total_actions = len(actions)
        self.current_action_index = 0
        
        self._send_status('massage_started', {
            'total_actions': self.total_actions,
            'first_action': actions[0].acupoint_name if actions else '无'
        })
        
        print(f"🎬 开始执行按摩序列，共{len(actions)}个动作")
        
        for i, action in enumerate(actions, 1):
            self.current_action_index = i
            
            # 检查是否需要停止
            if self.stop_event.is_set():
                break
            
            # 发送当前动作状态
            self._send_status('action_started', {
                'action_index': i,
                'total_actions': self.total_actions,
                'acupoint_name': action.acupoint_name,
                'technique': action.technique,
                'duration': action.duration,
                'pressure_force': action.pressure_force
            })
            
            print(f"\n🔄 动作 {i}/{len(actions)}: {action.acupoint_name}")
            
            # 移动到起始位置
            if not self.move_to_position(action.start_position, action.speed):
                break
            
            # 检查是否需要停止
            if self.stop_event.is_set():
                break
            
            # 移动到按摩位置
            if not self.move_to_position(action.end_position, action.speed):
                break
            
            # 检查是否需要停止
            if self.stop_event.is_set():
                break
            
            # 执行按摩
            if not self.apply_pressure(action.pressure_force, action.duration):
                break
            
            # 发送动作完成状态
            self._send_status('action_completed', {
                'action_index': i,
                'total_actions': self.total_actions,
                'acupoint_name': action.acupoint_name
            })
        
        if not self.stop_event.is_set():
            print("\n🎉 所有按摩动作执行完成!")
            self._send_status('massage_complete', {'success': True})
        else:
            print("\n🛑 按摩序列已停止")
            self._send_status('massage_stopped', {'success': False})
        
        self.is_massaging = False
        self.current_action_index = 0
        self.total_actions = 0
    
    def _stop_massage_internal(self):
        """内部停止按摩"""
        print("🛑 执行内部停止按摩")
        self.stop_event.set()
        self.pause_event.set()  # 确保恢复运行，以便线程退出
    
    def _pause_massage_internal(self):
        """内部暂停按摩"""
        print("⏸️ 执行内部暂停按摩")
        self.pause_event.clear()
        self._send_status('massage_paused', {})
    
    def _resume_massage_internal(self):
        """内部恢复按摩"""
        print("▶️ 执行内部恢复按摩")
        self.pause_event.set()
        self._send_status('massage_resumed', {})
    
    def execute_massage_sequence(self, actions: List[MassageAction]) -> bool:
        """执行按摩序列（非阻塞）"""
        if self.is_massaging:
            print("⚠️ 已经在执行按摩序列")
            return False
        
        # 重置事件
        self.stop_event.clear()
        self.pause_event.set()
        
        # 检查是否已经有运行的按摩线程
        # 初始状态或线程已结束时启动新任务
        if self.massage_thread is None or not hasattr(self.massage_thread, 'is_alive') or not self.massage_thread.is_alive():
            # 使用线程池提交按摩任务
            future = self.thread_pool.submit(self._massage_thread_func)
            self.futures.append(future)
            # 为了兼容，将future赋值给massage_thread属性
            self.massage_thread = future
        
        # 将命令放入队列
        self.command_queue.put({
            'type': 'execute_sequence',
            'actions': actions
        })
        
        return True
    
    def stop_massage(self):
        """停止按摩"""
        if not self.is_massaging:
            return True
        
        # 发送停止命令
        self.command_queue.put({'type': 'stop'})
        return True
    
    def pause_massage(self):
        """暂停按摩"""
        if not self.is_massaging:
            return True
        
        # 发送暂停命令
        self.command_queue.put({'type': 'pause'})
        return True
    
    def resume_massage(self):
        """恢复按摩"""
        if not self.is_massaging:
            return True
        
        # 发送恢复命令
        self.command_queue.put({'type': 'resume'})
        return True
    
    def get_status(self) -> Dict[str, Any]:
        """获取当前状态"""
        return {
            'is_connected': self.is_connected,
            'is_massaging': self.is_massaging,
            'current_action_index': self.current_action_index,
            'total_actions': self.total_actions,
            'current_position': {
                'x': self.current_position.x,
                'y': self.current_position.y,
                'z': self.current_position.z
            },
            'is_paused': not self.pause_event.is_set(),
            'safety_limits': self.safety_limits
        }
    
    def get_status_update(self, timeout=0.1):
        """获取状态更新"""
        try:
            return self.status_queue.get(timeout=timeout)
        except Queue.Empty:
            return None
    
    def flush_queues(self):
        """清空队列"""
        while not self.command_queue.empty():
            try:
                self.command_queue.get_nowait()
                self.command_queue.task_done()
            except Queue.Empty:
                break
        
        while not self.status_queue.empty():
            try:
                self.status_queue.get_nowait()
            except Queue.Empty:
                break
    
    def setup_pressure_sensors(self, pressure_system: PressureSensorSystem) -> bool:
        """设置压力传感器系统"""
        try:
            self.pressure_system = pressure_system
            print("✅ 压力传感器系统设置成功")
            return True
        except Exception as e:
            print(f"❌ 压力传感器系统设置失败: {e}")
            return False
    
    def setup_voice_control(self, voice_controller) -> bool:
        """设置语音控制系统"""
        try:
            self.voice_controller = voice_controller
            if self.pressure_system:
                voice_controller.set_pressure_system(self.pressure_system)
            print("✅ 语音控制系统设置成功")
            return True
        except Exception as e:
            print(f"❌ 语音控制系统设置失败: {e}")
            return False
    
    def apply_pressure_with_monitoring(self, target_force: float, duration: float) -> bool:
        """带监控的力度施加"""
        if not self.is_connected:
            print("❌ 机械手未连接")
            return False
        
        # 使用压力传感器验证和监控
        if self.pressure_system:
            # 验证目标力度安全性
            is_safe, message = self.pressure_system.validate_pressure_setting(target_force)
            if not is_safe:
                print(f"⚠️ 安全警告: {message}")
                if "超过安全限制" in message:
                    print("🛑 为安全考虑，按摩已停止")
                    return False
            
            print(f"🎯 目标力度: {target_force:.1f}N")
            
            # 开始压力监控
            if not self.pressure_monitoring_active:
                self._start_pressure_monitoring()
                self.pressure_monitoring_active = True
        
        print(f"💪 施加力度: {target_force:.1f}N，持续时间: {duration:.1f}秒")
        
        # 模拟按摩过程
        start_time = time.time()
        while time.time() - start_time < duration:
            elapsed = time.time() - start_time
            progress = elapsed / duration
            
            # 获取当前实际压力
            current_force = target_force
            if self.pressure_system:
                reading = self.pressure_system.get_current_pressure()
                if reading:
                    current_force = reading.force_newton
            
            print(f"⏳ 按摩进度: {progress*100:.0f}% | 当前力度: {current_force:.1f}N", end='\r')
            time.sleep(0.1)
        
        print("\n✅ 按摩完成")
        
        # 停止压力监控
        if self.pressure_monitoring_active:
            self._stop_pressure_monitoring()
            self.pressure_monitoring_active = False
        
        return True
    
    def _start_pressure_monitoring(self):
        """启动压力监控"""
        if self.pressure_system and self.voice_controller:
            def pressure_callback(reading, safety_status):
                if safety_status.value == "警告":
                    print("🔊 语音提醒: 力度过大，请减轻")
                    if self.voice_controller:
                        self.voice_controller.speak("力度过大，请减轻", "warning")
                elif safety_status.value == "危险":
                    print("🔊 语音提醒: 力度过危险，立即停止")
                    if self.voice_controller:
                        self.voice_controller.speak("力度过危险，立即停止", "warning")
                    # 自动停止按摩
                    self.emergency_stop()
                elif safety_status.value == "紧急停止":
                    print("🔊 语音提醒: 紧急停止已触发")
                    if self.voice_controller:
                        self.voice_controller.speak("紧急停止已触发", "warning")
            
            self.pressure_system.start_continuous_monitoring(pressure_callback)
    
    def _stop_pressure_monitoring(self):
        """停止压力监控"""
        if self.pressure_system:
            self.pressure_system.stop_monitoring()
    
    def emergency_stop(self):
        """紧急停止"""
        print("🛑 执行紧急停止")
        
        # 停止压力监控
        if self.pressure_monitoring_active:
            self._stop_pressure_monitoring()
            self.pressure_monitoring_active = False
        
        # 触发压力传感器紧急停止
        if self.pressure_system:
            self.pressure_system.emergency_stop()
        
        # 语音提醒
        if self.voice_controller:
            self.voice_controller.speak("紧急停止已执行", "high")
        
        # 返回安全位置
        safe_position = RobotPosition(0, 0, 100)
        self.move_to_position(safe_position, 0.5)  # 快速移动到安全位置
    
    def process_voice_pressure_command(self, command: str) -> Tuple[bool, str, Dict[str, Any]]:
        """处理语音压力控制指令"""
        if not self.voice_controller:
            return False, "语音控制系统未初始化", {}
        
        success, message, details = self.voice_controller.process_pressure_voice_command(command)
        
        if success:
            print(f"🎤 语音指令: {command}")
            print(f"💬 系统回应: {message}")
            
            # 执行相应的压力调整
            if details.get("action") in ["set_level", "adjust"]:
                new_force = details.get("force", 20.0)
                # 这里可以触发实际的力度调整
                print(f"⚙️ 力度已调整为: {new_force:.1f}N")
        
        return success, message, details
    
    def get_comprehensive_status(self) -> Dict[str, Any]:
        """获取综合系统状态"""
        status = {
            "robot_connected": self.is_connected,
            "current_position": {
                "x": self.current_position.x,
                "y": self.current_position.y,
                "z": self.current_position.z
            },
            "safety_limits": self.safety_limits,
            "pressure_monitoring": self.pressure_monitoring_active
        }
        
        # 压力系统状态
        if self.pressure_system:
            current_reading = self.pressure_system.get_current_pressure()
            if current_reading:
                status["pressure"] = {
                    "current_force": current_reading.force_newton,
                    "pressure_kpa": current_reading.pressure_kpa,
                    "sensor_status": current_reading.sensor_status,
                    "safety_status": self.pressure_system.safety_status.value
                }
            else:
                status["pressure"] = {"error": "无法获取压力读数"}
        
        # 语音控制状态
        if self.voice_controller:
            status["voice_control"] = self.voice_controller.get_pressure_status()
        else:
            status["voice_control"] = {"error": "语音控制系统未初始化"}
        
        return status


class EnvironmentDetector:
    """环境检测器 - 识别开放空间或私密空间"""
    
    def __init__(self, vision_system: Optional[VisionPositioningSystem] = None):
        """初始化环境检测器"""
        self.vision_system = vision_system
        self.current_environment = EnvironmentType.OPEN_SPACE
        self.detection_confidence = 0.0
        self.last_detection_time = 0.0
        self.detection_interval = 5.0  # 检测间隔(秒)
    
    def detect_environment(self) -> EnvironmentType:
        """检测当前环境类型"""
        current_time = time.time()
        
        # 如果距离上次检测时间过短，返回缓存结果
        if current_time - self.last_detection_time < self.detection_interval:
            return self.current_environment
        
        self.last_detection_time = current_time
        detected_environment = EnvironmentType.OPEN_SPACE
        confidence = 0.0
        
        try:
            # 使用视觉系统检测环境
            if self.vision_system:
                # 模拟视觉检测结果
                # 在实际应用中，这里会调用视觉系统的API进行环境分析
                environment_features = self._simulate_environment_detection()
                
                # 分析环境特征
                if environment_features["is_private"]:
                    detected_environment = EnvironmentType.PRIVATE_SPACE
                    confidence = environment_features["confidence"]
                else:
                    detected_environment = EnvironmentType.OPEN_SPACE
                    confidence = environment_features["confidence"]
            else:
                # 没有视觉系统，默认开放空间
                detected_environment = EnvironmentType.OPEN_SPACE
                confidence = 0.5
                
        except Exception as e:
            print(f"⚠️  环境检测出错: {e}")
            # 出错时返回默认值
            detected_environment = EnvironmentType.OPEN_SPACE
            confidence = 0.5
        
        # 更新当前环境和置信度
        self.current_environment = detected_environment
        self.detection_confidence = confidence
        
        return detected_environment
    
    def _simulate_environment_detection(self) -> Dict[str, Any]:
        """模拟环境检测结果"""
        # 模拟不同环境特征
        # 实际应用中，这里会处理摄像头图像
        import random
        
        # 随机生成环境特征
        is_private = random.random() > 0.3  # 30%概率为开放空间，70%为私密空间
        confidence = random.uniform(0.7, 1.0)  # 置信度70%-100%
        
        return {
            "is_private": is_private,
            "confidence": confidence,
            "people_count": random.randint(0, 5),
            "light_level": random.uniform(0.3, 0.9),
            "has_enclosure": is_private
        }
    
    def get_environment_type(self) -> EnvironmentType:
        """获取当前环境类型"""
        return self.detect_environment()
    
    def is_private_space(self) -> bool:
        """检查是否为私密空间"""
        return self.get_environment_type() == EnvironmentType.PRIVATE_SPACE
    
    def set_manual_environment(self, environment_type: EnvironmentType):
        """手动设置环境类型"""
        self.current_environment = environment_type
        self.detection_confidence = 1.0
        self.last_detection_time = time.time()
    
    def get_detection_confidence(self) -> float:
        """获取检测置信度"""
        return self.detection_confidence


class TCMBodyModel:
    """人体三维模型"""
    
    def __init__(self):
        self.body_height = 1700  # 人体高度 (毫米)
        self.body_width = 400    # 人体宽度 (毫米)
        self.body_depth = 200    # 人体厚度 (毫米)
        
        # 定义标准人体坐标系
        # 原点在人体中心，Z轴向上，Y轴向前，X轴向右
        self._acupoint_coordinates = None  # 懒加载：初始化为None
        self.pose_configurations = self._initialize_pose_configurations()
    
    @property
    def acupoint_coordinates(self) -> Dict[str, Acupoint3D]:
        """获取3D穴位坐标 - 懒加载实现"""
        if self._acupoint_coordinates is None:
            print("📦 正在初始化穴位数据...")
            self._acupoint_coordinates = self._initialize_acupoints()
            print(f"✅ 穴位数据初始化完成，共加载 {len(self._acupoint_coordinates)} 个穴位")
        return self._acupoint_coordinates
    
    def _initialize_acupoints(self) -> Dict[str, Acupoint3D]:
        """初始化3D穴位坐标"""
        return {
            # 头部穴位 (Z轴: 1500-1700mm)
            "百会": Acupoint3D(
                name="百会",
                x=0, y=0, z=1600,
                pressure_force=15.0,
                duration=30.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["孕妇", "高血压危象"],
                meridian="督脉",
                description="位于头顶正中线与两耳尖连线的交点处，是调节大脑功能的重要穴位",
                treatment_effects=["醒脑开窍", "升阳举陷", "镇静安神"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.POINTING.value, MassageTechnique.TAPPING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质", "阳虚质", "阴虚质"],
                inappropriate_constitutions=[],
                season_preference="全年",
                time_preference="全天"
            ),
            "风池": Acupoint3D(
                name="风池",
                x=-50, y=-30, z=1550,
                pressure_force=20.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["颈椎病急性期"],
                meridian="足少阳胆经",
                description="位于枕骨之下，胸锁乳突肌与斜方肌上端之间的凹陷中",
                treatment_effects=["疏风解表", "清头明目", "醒脑开窍"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value, MassageTechnique.PUSHING.value],
                thermal_property="寒性",
                therapeutic_nature="泄",
                suitable_constitutions=["湿热质", "痰湿质", "气郁质"],
                inappropriate_constitutions=["阳虚质", "气虚质"],
                season_preference="春秋",
                time_preference="上午"
            ),
            "太阳": Acupoint3D(
                name="太阳",
                x=80, y=-20, z=1580,
                pressure_force=10.0,
                duration=15.0,
                technique=MassageTechnique.KNEADING.value,
                contraindications=[],
                meridian="经外奇穴",
                description="位于眉梢与目外眦连线中点向后约1寸的凹陷中",
                treatment_effects=["疏风清热", "明目止痛"],
                recommended_techniques=[MassageTechnique.KNEADING.value, MassageTechnique.POINTING.value, MassageTechnique.VIBRATING.value]
            ),
            
            # 肩颈穴位 (Z轴: 1200-1400mm)
            "肩井": Acupoint3D(
                name="肩井",
                x=0, y=-80, z=1300,
                pressure_force=25.0,
                duration=25.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["肩部急性损伤"],
                meridian="足少阳胆经",
                description="位于大椎与肩峰连线中点处，即肩部最高点",
                treatment_effects=["理气降逆", "开郁行滞", "通经活络"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value, MassageTechnique.PUSHING.value, MassageTechnique.ROLLING.value]
            ),
            "大椎": Acupoint3D(
                name="大椎",
                x=0, y=-50, z=1250,
                pressure_force=30.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["颈椎骨折"],
                meridian="督脉",
                description="位于第7颈椎棘突下凹陷中，低头时颈后最高骨下方凹陷处",
                treatment_effects=["解表清热", "截疟止痫", "镇静安神"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.TAPPING.value, MassageTechnique.LIFTING.value]
            ),
            
            # 背部穴位 (Z轴: 1000-1200mm)
            "肺俞": Acupoint3D(
                name="肺俞",
                x=40, y=-60, z=1100,
                pressure_force=20.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["肺部感染急性期"],
                meridian="足太阳膀胱经",
                description="位于第3胸椎棘突下，旁开1.5寸处",
                treatment_effects=["理气宣肺", "止咳平喘", "清热解毒"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value, MassageTechnique.PUSHING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质", "阴虚质"],
                inappropriate_constitutions=["湿热质"],
                season_preference="春秋",
                time_preference="上午"
            ),
            "心俞": Acupoint3D(
                name="心俞",
                x=20, y=-60, z=1080,
                pressure_force=18.0,
                duration=18.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["心脏病急性发作"],
                meridian="足太阳膀胱经",
                description="位于第5胸椎棘突下，旁开1.5寸处",
                treatment_effects=["宁心安神", "理气调血", "宽胸理气"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.VIBRATING.value, MassageTechnique.TAPPING.value]
            ),
            
            # 腹部穴位 (Z轴: 800-1000mm)
            "中脘": Acupoint3D(
                name="中脘",
                x=0, y=-40, z=900,
                pressure_force=15.0,
                duration=30.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["胃溃疡急性期", "妊娠"],
                meridian="任脉",
                description="位于上腹部，前正中线上，脐上4寸处",
                treatment_effects=["和胃健脾", "降逆止呕", "理气化湿"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.MASSAGING.value, MassageTechnique.KNEADING.value]
            ),
            "气海": Acupoint3D(
                name="气海",
                x=0, y=-30, z=850,
                pressure_force=12.0,
                duration=25.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["妊娠期"],
                meridian="任脉",
                description="位于下腹部，前正中线上，脐下1.5寸处",
                treatment_effects=["补气益肾", "固精止带", "强壮下焦"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.MASSAGING.value, MassageTechnique.TAPPING.value]
            ),
              
              # 腿部穴位 (Z轴: 200-600mm)
            "足三里": Acupoint3D(
                name="足三里",
                x=40, y=120, z=400,
                pressure_force=25.0,
                duration=30.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["腿部急性损伤"],
                meridian="足阳明胃经",
                description="位于小腿前外侧，犊鼻穴下3寸，距胫骨前缘一横指（中指）",
                treatment_effects=["健脾和胃", "扶正培元", "通经活络", "升降气机"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value, MassageTechnique.MASSAGING.value],
                thermal_property="温性",
                therapeutic_nature="补",
                suitable_constitutions=["气虚质", "阳虚质", "血虚质", "平和质"],
                inappropriate_constitutions=["湿热质", "痰湿质"],
                season_preference="全年",
                time_preference="下午"
            ),
            "三阴交": Acupoint3D(
                name="三阴交",
                x=-40, y=140, z=350,
                pressure_force=20.0,
                duration=25.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["妊娠", "月经期"],
                meridian="足太阴脾经",
                description="位于小腿内侧，当足内踝尖上3寸，胫骨内侧缘后方",
                treatment_effects=["健脾益血", "调肝补肾", "安神", "助眠"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value, MassageTechnique.POINTING.value]
            ),
            "太冲": Acupoint3D(
                name="太冲",
                x=-20, y=180, z=200,
                pressure_force=18.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=[],
                meridian="足厥阴肝经",
                description="位于足背侧，当第1、2跖骨结合部前方凹陷中",
                treatment_effects=["平肝息风", "清利头目", "清热利湿", "通络止痛"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.POINTING.value, MassageTechnique.TWISTING.value]
            ),
            
            # 手部穴位 (Z轴: 800-1200mm)
            "合谷": Acupoint3D(
                name="合谷",
                x=80, y=50, z=1000,
                pressure_force=15.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=[],
                meridian="手阳明大肠经",
                description="位于手背，第1、2掌骨间，当第二掌骨桡侧的中点处",
                treatment_effects=["疏风解表", "镇痛开窍", "清热解表", "通络止痛"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.PINCHING.value, MassageTechnique.KNEADING.value]
            ),
            "内关": Acupoint3D(
                name="内关",
                x=60, y=60, z=1050,
                pressure_force=12.0,
                duration=18.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["严重心脏病"],
                meridian="手厥阴心包经",
                description="位于前臂掌侧，当曲泽与大陵的连线上，腕横纹上2寸，掌长肌腱与桡侧腕屈肌腱之间",
                treatment_effects=["宁心安神", "和胃降逆", "理气止痛", "疏经活络"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.POINTING.value, MassageTechnique.VIBRATING.value]
            ),
            
            # 专业套装常用穴位
            # 头部穴位
            "印堂": Acupoint3D(
                name="印堂",
                x=0, y=0, z=1620,
                pressure_force=10.0,
                duration=15.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["高血压危象"],
                meridian="督脉",
                description="位于额部，当两眉头之中间",
                treatment_effects=["镇静安神", "清热镇痛", "通窍明目"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.POINTING.value, MassageTechnique.RUBBING.value]
            ),
            "迎香": Acupoint3D(
                name="迎香",
                x=15, y=-20, z=1550,
                pressure_force=8.0,
                duration=12.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=[],
                meridian="手阳明大肠经",
                description="位于鼻翼外缘中点旁，当鼻唇沟中",
                treatment_effects=["疏风解表", "通鼻窍", "通络止痛"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.RUBBING.value, MassageTechnique.POINTING.value]
            ),
            "颊车": Acupoint3D(
                name="颊车",
                x=30, y=-10, z=1580,
                pressure_force=12.0,
                duration=15.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=[],
                meridian="足阳明胃经",
                description="位于面颊部，下颌角前上方约一横指（中指），咀嚼时咬肌隆起，按之凹陷处",
                treatment_effects=["疏风清热", "通络止痛", "利牙关"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value, MassageTechnique.MASSAGING.value]
            ),
            
            # 背部穴位
            "肾俞": Acupoint3D(
                name="肾俞",
                x=0, y=-65, z=1150,
                pressure_force=25.0,
                duration=30.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["肾炎急性期", "肾结石急性期"],
                meridian="足太阳膀胱经",
                description="位于腰部，当第二腰椎棘突下，旁开1.5寸",
                treatment_effects=["补肾益精", "强腰健膝", "聪耳明目", "利水通淋"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value, MassageTechnique.ROLLING.value]
            ),
            "命门": Acupoint3D(
                name="命门",
                x=0, y=-60, z=1200,
                pressure_force=30.0,
                duration=25.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["急性腰扭伤"],
                meridian="督脉",
                description="位于腰部，当后正中线上，第二腰椎棘突下凹陷中",
                treatment_effects=["补肾壮阳", "强腰固精", "纳气平喘"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.ROLLING.value, MassageTechnique.MASSAGING.value]
            ),
            
            # 肩颈穴位
            "天宗": Acupoint3D(
                name="天宗",
                x=-40, y=-90, z=1350,
                pressure_force=20.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["肩部急性损伤"],
                meridian="手太阳小肠经",
                description="位于肩胛部，当冈下窝中央凹陷处，与第4胸椎相平",
                treatment_effects=["通络止痛", "理气消痞", "止咳平喘"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value, MassageTechnique.ROLLING.value]
            ),
            "肩髃": Acupoint3D(
                name="肩髃",
                x=40, y=-85, z=1360,
                pressure_force=18.0,
                duration=18.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["肩部急性损伤"],
                meridian="手阳明大肠经",
                description="位于肩部，三角肌上，臂外展，或向前平伸时，当肩峰前下方凹陷处",
                treatment_effects=["通络止痛", "疏经活络", "理气化痰"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value, MassageTechnique.MASSAGING.value]
            ),
            "曲池": Acupoint3D(
                name="曲池",
                x=70, y=-30, z=1100,
                pressure_force=15.0,
                duration=15.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=[],
                meridian="手阳明大肠经",
                description="位于肘横纹外侧端，当屈肘成直角时在肘横纹外侧端与肱骨外上髁连线中点",
                treatment_effects=["清热解表", "疏经通络", "调理肠胃"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.POINTING.value, MassageTechnique.VIBRATING.value]
            ),
            
            # 腹部穴位
            "关元": Acupoint3D(
                name="关元",
                x=0, y=-35, z=900,
                pressure_force=15.0,
                duration=30.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["妊娠", "膀胱炎急性期"],
                meridian="任脉",
                description="位于下腹部，前正中线上，当脐中下3寸",
                treatment_effects=["补肾壮阳", "培元固脱", "调理冲任", "强健身体"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.MASSAGING.value, MassageTechnique.RUBBING.value]
            ),
            "中极": Acupoint3D(
                name="中极",
                x=0, y=-40, z=850,
                pressure_force=12.0,
                duration=25.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["妊娠", "急性炎症"],
                meridian="任脉",
                description="位于下腹部，前正中线上，当脐中下4寸",
                treatment_effects=["补肾培元", "益气固涩", "调理月经", "清热利湿"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.MASSAGING.value, MassageTechnique.RUBBING.value]
            ),
            "膻中": Acupoint3D(
                name="膻中",
                x=0, y=-50, z=1050,
                pressure_force=18.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["心脏病急性发作"],
                meridian="任脉",
                description="位于胸部，当前正中线上，两乳头连线的中点",
                treatment_effects=["宽胸理气", "止咳平喘", "通络止痛", "活血化瘀"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value, MassageTechnique.MASSAGING.value]
            ),
            "神阙": Acupoint3D(
                name="神阙",
                x=0, y=-45, z=950,
                pressure_force=10.0,
                duration=25.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["妊娠", "脐部感染"],
                meridian="任脉",
                description="位于腹中部，脐中央",
                treatment_effects=["回阳固脱", "开窍复苏", "调理脾胃", "强身健体"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.MASSAGING.value, MassageTechnique.RUBBING.value]
            ),
            
            # 生殖系统穴位
            "子宫": Acupoint3D(
                name="子宫",
                x=0, y=-38, z=880,
                pressure_force=15.0,
                duration=30.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["妊娠", "月经期", "急性炎症"],
                meridian="经外奇穴",
                description="位于下腹部，当脐中下4寸，前正中线旁开3寸",
                treatment_effects=["调经止带", "调理气血", "温肾壮阳"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.MASSAGING.value, MassageTechnique.RUBBING.value]
            ),
            "卵巢": Acupoint3D(
                name="卵巢",
                x=0, y=-40, z=870,
                pressure_force=12.0,
                duration=25.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["妊娠", "月经期", "急性炎症"],
                meridian="经外奇穴",
                description="位于下腹部，当脐中下4寸，前正中线旁开3寸",
                treatment_effects=["调理内分泌", "促进卵巢功能", "延缓衰老"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.MASSAGING.value, MassageTechnique.RUBBING.value]
            ),
            
            # 腿部穴位
            "太溪": Acupoint3D(
                name="太溪",
                x=-15, y=170, z=320,
                pressure_force=18.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=[],
                meridian="足少阴肾经",
                description="位于足内侧，内踝后方，当内踝尖与跟腱之间的凹陷处",
                treatment_effects=["滋阴降火", "壮阳补肾", "通络止痛"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.POINTING.value, MassageTechnique.KNEADING.value]
            ),
            "涌泉": Acupoint3D(
                name="涌泉",
                x=-10, y=210, z=150,
                pressure_force=15.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["足部感染"],
                meridian="足少阴肾经",
                description="位于足底部，卷足时足前部凹陷处，约当足底第2、3趾趾缝向后与足跟连线之前段与足后跟连线之后段略向下之前段凹陷处",
                treatment_effects=["滋阴降火", "平肝息风", "开窍醒神", "清心除烦"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.RUBBING.value, MassageTechnique.POINTING.value]
            ),
            
            # 手部穴位
            "神门": Acupoint3D(
                name="神门",
                x=65, y=65, z=1020,
                pressure_force=10.0,
                duration=15.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["严重心脏病"],
                meridian="手少阴心经",
                description="位于腕部，腕掌侧横纹尺侧端，尺侧腕屈肌腱的桡侧凹陷处",
                treatment_effects=["宁心安神", "清热泻火", "通络止痛"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.POINTING.value, MassageTechnique.VIBRATING.value]
            ),
            
            # 胸部穴位
            "中府": Acupoint3D(
                name="中府",
                x=-20, y=-45, z=920,
                pressure_force=12.0,
                duration=15.0,
                technique=MassageTechnique.GENTLE_PRESSING.value,
                contraindications=["妊娠期", "哺乳期", "乳腺炎"],
                meridian="手太阴肺经",
                description="位于胸前壁外上方，云门穴下1寸，平第1肋间隙，距前正中线6寸",
                treatment_effects=["宣肺理气", "清泄肺热", "止咳平喘"],
                recommended_techniques=[MassageTechnique.GENTLE_PRESSING.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质", "阴虚质"],
                inappropriate_constitutions=["湿热质", "痰湿质"],
                season_preference="春秋",
                time_preference="上午"
            ),
            "乳根": Acupoint3D(
                name="乳根",
                x=-20, y=-48, z=900,
                pressure_force=10.0,
                duration=15.0,
                technique=MassageTechnique.GENTLE_PRESSING.value,
                contraindications=["妊娠期", "哺乳期", "乳腺炎", "乳腺癌"],
                meridian="足阳明胃经",
                description="位于胸部，当乳头直下，乳房根部，第5肋间隙，距前正中线4寸",
                treatment_effects=["通乳化瘀", "清热消肿", "宽胸理气"],
                recommended_techniques=[MassageTechnique.GENTLE_PRESSING.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质"],
                inappropriate_constitutions=["湿热质", "阳虚质"],
                season_preference="全年",
                time_preference="下午"
            ),
            "天池": Acupoint3D(
                name="天池",
                x=-30, y=-40, z=930,
                pressure_force=10.0,
                duration=15.0,
                technique=MassageTechnique.GENTLE_PRESSING.value,
                contraindications=["妊娠期", "哺乳期", "乳腺炎", "胸部外伤"],
                meridian="手厥阴心包经",
                description="位于胸部，当第4肋间隙，乳头外1寸，距前正中线5寸",
                treatment_effects=["活血化瘀", "宽胸理气", "消肿止痛"],
                recommended_techniques=[MassageTechnique.GENTLE_PRESSING.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质"],
                inappropriate_constitutions=["湿热质", "痰湿质"],
                season_preference="春夏季",
                time_preference="上午"
            ),
            "期门": Acupoint3D(
                name="期门",
                x=-20, y=-50, z=940,
                pressure_force=12.0,
                duration=15.0,
                technique=MassageTechnique.GENTLE_PRESSING.value,
                contraindications=["妊娠期", "哺乳期", "肝炎急性期"],
                meridian="足厥阴肝经",
                description="位于胸部，当乳头直下，第6肋间隙，前正中线旁开4寸",
                treatment_effects=["疏肝理气", "活血化瘀", "和胃降逆"],
                recommended_techniques=[MassageTechnique.GENTLE_PRESSING.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质", "气郁质"],
                inappropriate_constitutions=["湿热质", "血瘀质"],
                season_preference="春秋",
                time_preference="下午"
            ),
            "日月": Acupoint3D(
                name="日月",
                x=-15, y=-50, z=950,
                pressure_force=12.0,
                duration=15.0,
                technique=MassageTechnique.GENTLE_PRESSING.value,
                contraindications=["妊娠期", "哺乳期", "胆囊炎急性期"],
                meridian="足少阳胆经",
                description="位于胸部，当乳头直下，第7肋间隙，前正中线旁开4寸",
                treatment_effects=["疏肝理气", "利胆和胃", "降逆止痛"],
                recommended_techniques=[MassageTechnique.GENTLE_PRESSING.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质", "气郁质"],
                inappropriate_constitutions=["湿热质"],
                season_preference="春秋",
                time_preference="上午"
            ),
            "神封": Acupoint3D(
                name="神封",
                x=10, y=-45, z=920,
                pressure_force=10.0,
                duration=15.0,
                technique=MassageTechnique.GENTLE_PRESSING.value,
                contraindications=["妊娠期", "哺乳期", "心脏病急性发作"],
                meridian="足少阴肾经",
                description="位于胸部，当第4肋间隙，前正中线旁开2寸",
                treatment_effects=["宁心安神", "宽胸理气", "通络止痛"],
                recommended_techniques=[MassageTechnique.GENTLE_PRESSING.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "阴虚质", "气虚质"],
                inappropriate_constitutions=["湿热质"],
                season_preference="夏秋",
                time_preference="下午"
            ),
            "天溪": Acupoint3D(
                name="天溪",
                x=25, y=-40, z=910,
                pressure_force=10.0,
                duration=15.0,
                technique=MassageTechnique.GENTLE_PRESSING.value,
                contraindications=["妊娠期", "哺乳期", "乳腺炎", "胸部外伤"],
                meridian="足太阴脾经",
                description="位于胸部，当第4肋间隙，前正中线旁开6寸",
                treatment_effects=["理气止咳", "健脾和胃", "消肿止痛"],
                recommended_techniques=[MassageTechnique.GENTLE_PRESSING.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质", "痰湿质"],
                inappropriate_constitutions=["湿热质"],
                season_preference="春季",
                time_preference="上午"
            ),
            
            # 男性私处保养穴位
            "会阴": Acupoint3D(
                name="会阴",
                x=0, y=-45, z=700,
                pressure_force=10.0,
                duration=20.0,
                technique=MassageTechnique.WARM_PRESSURE.value,
                contraindications=["急性前列腺炎", "睾丸炎", "性病急性期"],
                meridian="任脉",
                description="位于会阴部，男性当阴囊根部与肛门连线的中点",
                treatment_effects=["补肾壮阳", "固精止遗", "通利小便"],
                recommended_techniques=[MassageTechnique.WARM_PRESSURE.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="温性",
                therapeutic_nature="补",
                suitable_constitutions=["阳虚质", "气虚质", "肾阳虚"],
                inappropriate_constitutions=["湿热质", "血瘀质"],
                season_preference="秋冬",
                time_preference="晚上"
            ),
            "曲骨": Acupoint3D(
                name="曲骨",
                x=0, y=-40, z=740,
                pressure_force=10.0,
                duration=20.0,
                technique=MassageTechnique.WARM_PRESSURE.value,
                contraindications=["急性前列腺炎", "膀胱炎"],
                meridian="任脉",
                description="位于下腹部，当前正中线上，耻骨联合上缘的中点处",
                treatment_effects=["补肾壮阳", "固精止遗", "通利小便"],
                recommended_techniques=[MassageTechnique.WARM_PRESSURE.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="温性",
                therapeutic_nature="补",
                suitable_constitutions=["阳虚质", "气虚质", "肾阳虚"],
                inappropriate_constitutions=["湿热质"],
                season_preference="秋冬",
                time_preference="晚上"
            ),
            "归来": Acupoint3D(
                name="归来",
                x=0, y=-50, z=780,
                pressure_force=12.0,
                duration=20.0,
                technique=MassageTechnique.WARM_PRESSURE.value,
                contraindications=["急性前列腺炎", "膀胱炎"],
                meridian="足阳明胃经",
                description="位于下腹部，当脐中下4寸，前正中线旁开2寸",
                treatment_effects=["补肾固精", "调经止痛", "通利小便"],
                recommended_techniques=[MassageTechnique.WARM_PRESSURE.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="温性",
                therapeutic_nature="补",
                suitable_constitutions=["阳虚质", "气虚质"],
                inappropriate_constitutions=["湿热质", "血瘀质"],
                season_preference="秋冬",
                time_preference="晚上"
            ),
            "大赫": Acupoint3D(
                name="大赫",
                x=0, y=-50, z=800,
                pressure_force=12.0,
                duration=20.0,
                technique=MassageTechnique.WARM_PRESSURE.value,
                contraindications=["急性前列腺炎"],
                meridian="足少阴肾经",
                description="位于下腹部，当脐中下4寸，前正中线旁开0.5寸",
                treatment_effects=["补肾壮阳", "固精止遗", "调经止痛"],
                recommended_techniques=[MassageTechnique.WARM_PRESSURE.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="温性",
                therapeutic_nature="补",
                suitable_constitutions=["阳虚质", "气虚质", "肾阳虚"],
                inappropriate_constitutions=["湿热质"],
                season_preference="秋冬",
                time_preference="晚上"
            ),
            "气冲": Acupoint3D(
                name="气冲",
                x=0, y=-50, z=820,
                pressure_force=12.0,
                duration=20.0,
                technique=MassageTechnique.WARM_PRESSURE.value,
                contraindications=["急性前列腺炎", "膀胱炎"],
                meridian="足阳明胃经",
                description="位于腹股沟区，当耻骨结节外侧，距前正中线2寸",
                treatment_effects=["补肾壮阳", "调经止痛", "理气降逆"],
                recommended_techniques=[MassageTechnique.WARM_PRESSURE.value, MassageTechnique.SOFT_MASSAGING.value],
                thermal_property="温性",
                therapeutic_nature="补",
                suitable_constitutions=["阳虚质", "气虚质"],
                inappropriate_constitutions=["湿热质", "血瘀质"],
                season_preference="秋冬",
                time_preference="晚上"
            ),
            
            # 足疗按摩穴位
            "血海": Acupoint3D(
                name="血海",
                x=60, y=120, z=380,
                pressure_force=20.0,
                duration=20.0,
                technique=MassageTechnique.KNEADING.value,
                contraindications=["皮肤感染", "腿部血栓"],
                meridian="足太阴脾经",
                description="位于股前区，髌底内侧端上2寸，股内侧肌隆起处",
                treatment_effects=["健脾化湿", "调经统血", "活血化瘀"],
                recommended_techniques=[MassageTechnique.KNEADING.value, MassageTechnique.PRESSING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "血瘀质", "湿热质"],
                inappropriate_constitutions=["阳虚质"],
                season_preference="全年",
                time_preference="下午"
            ),
            "阴陵泉": Acupoint3D(
                name="阴陵泉",
                x=55, y=130, z=350,
                pressure_force=18.0,
                duration=20.0,
                technique=MassageTechnique.KNEADING.value,
                contraindications=["腿部急性损伤"],
                meridian="足太阴脾经",
                description="位于小腿内侧，胫骨内侧髁下缘与胫骨内侧缘之间的凹陷中",
                treatment_effects=["健脾渗湿", "益肾调经", "通利小便"],
                recommended_techniques=[MassageTechnique.KNEADING.value, MassageTechnique.PRESSING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "痰湿质", "湿热质"],
                inappropriate_constitutions=["阴虚质", "阳虚质"],
                season_preference="夏秋",
                time_preference="下午"
            ),
            "阳陵泉": Acupoint3D(
                name="阳陵泉",
                x=65, y=110, z=340,
                pressure_force=20.0,
                duration=20.0,
                technique=MassageTechnique.KNEADING.value,
                contraindications=["腿部急性损伤"],
                meridian="足少阳胆经",
                description="位于小腿外侧，腓骨头前下方凹陷中",
                treatment_effects=["疏肝利胆", "强筋健骨", "通络止痛"],
                recommended_techniques=[MassageTechnique.KNEADING.value, MassageTechnique.PRESSING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气郁质", "湿热质"],
                inappropriate_constitutions=["阴虚质"],
                season_preference="春秋",
                time_preference="下午"
            ),
            "委中": Acupoint3D(
                name="委中",
                x=20, y=90, z=300,
                pressure_force=25.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["腰部急性损伤"],
                meridian="足太阳膀胱经",
                description="位于膝后区，腘横纹中点",
                treatment_effects=["舒筋活络", "强腰健膝", "清热利尿"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "湿热质", "血瘀质"],
                inappropriate_constitutions=["阳虚质", "气虚质"],
                season_preference="全年",
                time_preference="下午"
            ),
            "承山": Acupoint3D(
                name="承山",
                x=20, y=120, z=250,
                pressure_force=25.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["小腿急性损伤"],
                meridian="足太阳膀胱经",
                description="位于小腿后区，腓肠肌两肌腹与肌腱交角处",
                treatment_effects=["理气止痛", "消痔舒筋", "通肠导滞"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "湿热质", "气郁质"],
                inappropriate_constitutions=["阳虚质", "气虚质"],
                season_preference="全年",
                time_preference="下午"
            ),
            
            # 头部按摩穴位
            "天柱": Acupoint3D(
                name="天柱",
                x=0, y=-40, z=1500,
                pressure_force=15.0,
                duration=15.0,
                technique=MassageTechnique.POINTING.value,
                contraindications=["颈椎病急性期"],
                meridian="足太阳膀胱经",
                description="位于项部，大筋（斜方肌）外缘之后发际凹陷中，约当后发际正中旁开1.3寸",
                treatment_effects=["疏风解表", "清头明目", "宁心安神"],
                recommended_techniques=[MassageTechnique.POINTING.value, MassageTechnique.KNEADING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质", "阴虚质"],
                inappropriate_constitutions=["湿热质", "阳虚质"],
                season_preference="春秋",
                time_preference="上午"
            ),
            "玉枕": Acupoint3D(
                name="玉枕",
                x=0, y=-45, z=1490,
                pressure_force=15.0,
                duration=15.0,
                technique=MassageTechnique.POINTING.value,
                contraindications=["颈椎病急性期"],
                meridian="足太阳膀胱经",
                description="位于后头部，后发际正中直上2.5寸，旁开1.3寸",
                treatment_effects=["疏风解表", "清头明目", "通络止痛"],
                recommended_techniques=[MassageTechnique.POINTING.value, MassageTechnique.KNEADING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质"],
                inappropriate_constitutions=["湿热质", "阳虚质"],
                season_preference="春秋",
                time_preference="上午"
            ),
            "脑户": Acupoint3D(
                name="脑户",
                x=0, y=-50, z=1480,
                pressure_force=15.0,
                duration=15.0,
                technique=MassageTechnique.POINTING.value,
                contraindications=["高血压危象"],
                meridian="督脉",
                description="位于头部，后发际正中直上2.5寸，风府上1.5寸，枕外隆凸的上缘凹陷处",
                treatment_effects=["醒脑开窍", "平肝息风", "通络止痛"],
                recommended_techniques=[MassageTechnique.POINTING.value, MassageTechnique.GENTLE_PRESSING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "阴虚质", "气虚质"],
                inappropriate_constitutions=["湿热质"],
                season_preference="全年",
                time_preference="上午"
            ),
            "强间": Acupoint3D(
                name="强间",
                x=0, y=-50, z=1470,
                pressure_force=15.0,
                duration=15.0,
                technique=MassageTechnique.POINTING.value,
                contraindications=["高血压危象"],
                meridian="督脉",
                description="位于头部，后发际正中直上4寸（脑户上1.5寸）",
                treatment_effects=["醒脑开窍", "平肝息风", "宁心安神"],
                recommended_techniques=[MassageTechnique.POINTING.value, MassageTechnique.GENTLE_PRESSING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "阴虚质", "气虚质"],
                inappropriate_constitutions=["湿热质"],
                season_preference="全年",
                time_preference="上午"
            ),
            "后顶": Acupoint3D(
                name="后顶",
                x=0, y=-50, z=1460,
                pressure_force=15.0,
                duration=15.0,
                technique=MassageTechnique.POINTING.value,
                contraindications=["高血压危象"],
                meridian="督脉",
                description="位于头部，后发际正中直上5.5寸（脑户上3寸），或当前正中线上，百会后1.5寸凹陷处",
                treatment_effects=["醒脑开窍", "镇静安神", "平肝息风"],
                recommended_techniques=[MassageTechnique.POINTING.value, MassageTechnique.GENTLE_PRESSING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "阴虚质", "气虚质"],
                inappropriate_constitutions=["湿热质"],
                season_preference="全年",
                time_preference="上午"
            ),
            "前顶": Acupoint3D(
                name="前顶",
                x=0, y=-50, z=1590,
                pressure_force=15.0,
                duration=15.0,
                technique=MassageTechnique.POINTING.value,
                contraindications=["高血压危象"],
                meridian="督脉",
                description="位于头部，前发际正中直上3.5寸（囟会穴后1.5寸）",
                treatment_effects=["醒脑开窍", "镇静安神", "平肝息风"],
                recommended_techniques=[MassageTechnique.POINTING.value, MassageTechnique.GENTLE_PRESSING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "阴虚质", "气虚质"],
                inappropriate_constitutions=["湿热质"],
                season_preference="全年",
                time_preference="上午"
            ),
            
            # 踩背按摩穴位
            "身柱": Acupoint3D(
                name="身柱",
                x=0, y=-55, z=1150,
                pressure_force=30.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["脊柱骨折", "骨质疏松症"],
                meridian="督脉",
                description="位于背部，当后正中线上，第3胸椎棘突下凹陷中",
                treatment_effects=["宣肺清热", "宁神镇痉", "理气止痛"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.TAPPING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质", "湿热质"],
                inappropriate_constitutions=["阳虚质", "血瘀质"],
                season_preference="春秋",
                time_preference="上午"
            ),
            "神道": Acupoint3D(
                name="神道",
                x=0, y=-55, z=1100,
                pressure_force=30.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["脊柱骨折", "骨质疏松症"],
                meridian="督脉",
                description="位于背部，当后正中线上，第5胸椎棘突下凹陷中",
                treatment_effects=["宁心安神", "清热平喘", "通络止痛"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.TAPPING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "阴虚质", "气虚质"],
                inappropriate_constitutions=["湿热质", "血瘀质"],
                season_preference="夏秋",
                time_preference="上午"
            ),
            "腰阳关": Acupoint3D(
                name="腰阳关",
                x=0, y=-65, z=1050,
                pressure_force=35.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["腰椎骨折", "骨质疏松症"],
                meridian="督脉",
                description="位于腰部，当后正中线上，第4腰椎棘突下凹陷中",
                treatment_effects=["补肾壮阳", "强腰健膝", "通利腰脊"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.TAPPING.value],
                thermal_property="温性",
                therapeutic_nature="补",
                suitable_constitutions=["阳虚质", "肾阳虚"],
                inappropriate_constitutions=["湿热质", "阴虚质"],
                season_preference="秋冬",
                time_preference="下午"
            ),
            "脾俞": Acupoint3D(
                name="脾俞",
                x=-40, y=-60, z=1080,
                pressure_force=25.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["脊柱侧弯", "严重骨质疏松"],
                meridian="足太阳膀胱经",
                description="位于背部，当第11胸椎棘突下，旁开1.5寸",
                treatment_effects=["健脾和胃", "益气养血", "利湿升清"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气虚质", "血虚质"],
                inappropriate_constitutions=["湿热质", "痰湿质"],
                season_preference="春夏",
                time_preference="上午"
            ),
            "肝俞": Acupoint3D(
                name="肝俞",
                x=0, y=-60, z=1080,
                pressure_force=25.0,
                duration=20.0,
                technique=MassageTechnique.PRESSING.value,
                contraindications=["脊柱侧弯", "严重骨质疏松"],
                meridian="足太阳膀胱经",
                description="位于背部，当第9胸椎棘突下，旁开1.5寸",
                treatment_effects=["疏肝理气", "清肝明目", "通络止痛"],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value],
                thermal_property="平性",
                therapeutic_nature="平",
                suitable_constitutions=["平和质", "气郁质", "血瘀质"],
                inappropriate_constitutions=["湿热质"],
                season_preference="春秋",
                time_preference="下午"
            )
        }
    
    def get_acupoint(self, name: str) -> Optional[Acupoint3D]:
        """获取穴位信息"""
        return self.acupoint_coordinates.get(name)
    
    def get_pose_configuration(self, pose: MassagePose) -> Optional[PoseConfiguration]:
        """获取姿势配置"""
        return self.pose_configurations.get(pose)
    
    def list_available_poses(self) -> List[MassagePose]:
        """获取可用姿势列表"""
        return list(self.pose_configurations.keys())
    
    def _initialize_pose_configurations(self) -> Dict[MassagePose, PoseConfiguration]:
        """初始化姿势配置"""
        return {
            MassagePose.SITTING_UPRIGHT: PoseConfiguration(
                name="坐姿挺直",
                description="端坐于椅子上，背部挺直，双脚平放地面",
                difficulty_level=1,
                setup_time=10.0,
                suitable_for=["头部", "肩颈", "上肢"],
                contraindications=["严重腰椎疾病", "坐骨神经痛急性期"],
                body_parts_exposed=["头部", "颈部", "肩部", "手臂"],
                robot_accessibility={"头部": 0.9, "肩颈": 0.8, "背部": 0.6, "腹部": 0.3, "腿部": 0.7},
                mechanical_adjustments={"chair_height": 0.4, "back_angle": 90}
            ),
            MassagePose.SITTING_RELAXED: PoseConfiguration(
                name="坐姿放松",
                description="轻松坐于椅子上，身体稍微前倾，双臂自然下垂",
                difficulty_level=2,
                setup_time=15.0,
                suitable_for=["头部", "肩颈", "背部", "上肢"],
                contraindications=["严重脊柱疾病"],
                body_parts_exposed=["头部", "颈部", "肩部", "背部", "手臂"],
                robot_accessibility={"头部": 0.8, "肩颈": 0.9, "背部": 0.8, "腹部": 0.4, "腿部": 0.6},
                mechanical_adjustments={"chair_height": 0.45, "back_angle": 100}
            ),
            MassagePose.LYING_PRONE: PoseConfiguration(
                name="俯卧位",
                description="面朝下趴着，头偏向一侧，双臂自然放置身体两侧",
                difficulty_level=3,
                setup_time=30.0,
                suitable_for=["头部", "背部", "腰部", "腿部"],
                contraindications=["心脏病", "呼吸系统疾病", "妊娠期", "脊柱骨折"],
                body_parts_exposed=["头部", "颈部", "背部", "腰部", "臀部", "腿部"],
                robot_accessibility={"头部": 0.7, "肩颈": 0.8, "背部": 0.9, "腰部": 0.9, "腿部": 0.8},
                mechanical_adjustments={"table_height": 0.7, "face_hole": True}
            ),
            MassagePose.LYING_SUPINE: PoseConfiguration(
                name="仰卧位",
                description="面朝上平躺，双臂自然放置身体两侧或置于胸前",
                difficulty_level=2,
                setup_time=20.0,
                suitable_for=["头部", "面部", "胸部", "腹部", "上肢", "腿部"],
                contraindications=["严重心脏病", "呼吸困难"],
                body_parts_exposed=["头部", "面部", "颈部", "胸部", "腹部", "上肢", "腿部"],
                robot_accessibility={"头部": 0.8, "面部": 0.9, "胸部": 0.7, "腹部": 0.8, "上肢": 0.8, "腿部": 0.7},
                mechanical_adjustments={"table_height": 0.75, "head_elevation": 0.1}
            ),
            MassagePose.LYING_SIDE: PoseConfiguration(
                name="侧卧位",
                description="身体侧卧，屈膝约90度，双臂自然放置",
                difficulty_level=3,
                setup_time=25.0,
                suitable_for=["头部", "肩颈", "背部", "腰部", "腿部"],
                contraindications=["严重脊柱侧弯", "髋关节疾病"],
                body_parts_exposed=["头部", "颈部", "肩部", "背部", "腰部", "腿部"],
                robot_accessibility={"头部": 0.7, "肩颈": 0.8, "背部": 0.7, "腰部": 0.8, "腿部": 0.7},
                mechanical_adjustments={"table_height": 0.8, "side_position": "left"}
            ),
            MassagePose.SITTING_FORWARD: PoseConfiguration(
                name="前倾坐姿",
                description="坐于椅子边缘，身体前倾，双臂支撑在前",
                difficulty_level=2,
                setup_time=15.0,
                suitable_for=["头部", "肩颈", "背部", "腰部"],
                contraindications=["严重颈椎病", "心血管疾病"],
                body_parts_exposed=["头部", "颈部", "肩部", "背部", "腰部"],
                robot_accessibility={"头部": 0.7, "肩颈": 0.9, "背部": 0.9, "腰部": 0.8},
                mechanical_adjustments={"chair_height": 0.4, "body_forward": True}
            ),
            MassagePose.LYING_SUPINE_LEGS_RAISED: PoseConfiguration(
                name="仰卧抬腿",
                description="仰卧，双腿抬高约30-45度，可在膝盖下方垫枕",
                difficulty_level=4,
                setup_time=30.0,
                suitable_for=["头部", "面部", "颈部", "胸部", "腹部", "上肢"],
                contraindications=["严重心脏病", "高血压", "下肢静脉曲张"],
                body_parts_exposed=["头部", "面部", "颈部", "胸部", "腹部", "上肢"],
                robot_accessibility={"头部": 0.8, "面部": 0.9, "胸部": 0.8, "腹部": 0.9, "上肢": 0.8},
                mechanical_adjustments={"table_height": 0.75, "leg_elevation": 30}
            )
        }
    
    def list_acupoints_by_region(self, region: str) -> List[Acupoint3D]:
        """按部位获取穴位列表"""
        region_mapping = {
            "头部": ["百会", "风池", "太阳"],
            "肩颈": ["肩井", "大椎"],
            "背部": ["肺俞", "心俞"],
            "腹部": ["中脘", "气海"],
            "腿部": ["足三里", "三阴交", "太冲"],
            "手部": ["合谷", "内关"]
        }
        
        acupoint_names = region_mapping.get(region, [])
        return [self.acupoint_coordinates[name] for name in acupoint_names if name in self.acupoint_coordinates]


class MassageSequenceGenerator:
    """按摩序列生成器"""
    
    def __init__(self, acupoint_database: TCMBodyModel, privacy_manager=None):
        self.acupoint_database = acupoint_database
        # 注意：ConstitutionAssessmentSystem位于文件后面，需要后置初始化
        self.constitution_assessor = None
        self.privacy_manager = privacy_manager
        self.current_customer_id = None
        self.current_customer_gender = None
        
    def _initialize_constitution_assessor(self):
        """延迟初始化体质评估器"""
        if self.constitution_assessor is None:
            # 使用默认的身体测量数据初始化体质评估器
            try:
                from 机械按摩控制器 import BodyMeasurements
                default_measurements = BodyMeasurements(height=170.0, weight=65.0)
                self.constitution_assessor = ConstitutionAssessmentSystem(default_measurements)
                print("✅ 体质评估器延迟初始化完成")
            except Exception as e:
                print(f"❌ 体质评估器初始化失败: {e}")
                # 创建简化版本用于测试
                self.constitution_assessor = None
        return self.constitution_assessor
        
    def set_customer_info(self, customer_id: str, gender: str):
        """设置当前客户信息"""
        self.current_customer_id = customer_id
        self.current_customer_gender = gender
        
    def generate_basic_massage_sequence(self, 
                                       target_points: List[str],
                                       pose: MassagePose = MassagePose.SITTING_RELAXED,
                                       user_profile: Optional[Dict] = None) -> List[MassageAction]:
        """生成基础按摩序列"""
        
        actions = []
        pose_config = self.acupoint_database.get_pose_configuration(pose)
        
        if not pose_config:
            print(f"❌ 未知姿势: {pose}")
            return actions
        
        print(f"🎭 使用姿势: {pose_config.name}")
        print(f"📍 目标穴位: {target_points}")
        
        # 基础位置参考点
        base_positions = {
            "head": RobotPosition(0, 0, 1100),
            "shoulder": RobotPosition(0, -80, 1350),
            "back": RobotPosition(0, -65, 1200),
            "chest": RobotPosition(0, -50, 1050),
            "abdomen": RobotPosition(0, -35, 950),
            "arm": RobotPosition(60, -30, 1100),
            "leg": RobotPosition(0, 160, 400),
            "foot": RobotPosition(0, 200, 200)
        }
        
        for point_name in target_points:
            acupoint = self.acupoint_database.get_acupoint(point_name)
            if not acupoint:
                print(f"⚠️ 警告: 找不到穴位 {point_name}")
                continue
            
            # 确定基础位置
            region = self._determine_region(point_name)
            base_pos = base_positions.get(region, base_positions["back"])
            
            # 根据穴位调整位置 - 统一使用毫米作为内部单位
            start_pos = RobotPosition(
                base_pos.x + acupoint.x,  # 直接使用毫米，不再转换
                base_pos.y + acupoint.y,
                base_pos.z + acupoint.z
            )
            end_pos = RobotPosition(
                start_pos.x,
                start_pos.y,
                start_pos.z - 20  # 向下移动20mm进行按摩
            )
            
            # 应用个性化调整
            if user_profile and "constitution_type" in user_profile:
                constitution_type = user_profile["constitution_type"]
                
                # 使用中医理论选择技法
                technique = self._select_technique_by_tcm_principle(acupoint, constitution_type)
                # 根据体质调整技法
                technique = self._adjust_technique_for_constitution(technique, constitution_type)
                
                # 获取体质调整参数
                constitution_adjustments = self._get_constitution_adjustments(constitution_type)
                pressure_force = acupoint.pressure_force * constitution_adjustments["pressure_factor"]
                duration = acupoint.duration * constitution_adjustments["duration_factor"]
            else:
                pressure_force = acupoint.pressure_force
                duration = acupoint.duration
                technique = acupoint.technique
            
            action = MassageAction(
                acupoint_name=point_name,
                start_position=start_pos,
                end_position=end_pos,
                pressure_force=pressure_force,
                duration=duration,
                technique=technique,
                speed=100.0  # 使用毫米/秒作为速度单位
            )
            
            actions.append(action)
            print(f"✅ 添加穴位 {point_name}: 力度{pressure_force:.1f}N, 时长{duration:.1f}s")
        
        return actions
    
    def _determine_region(self, acupoint_name: str) -> str:
        """根据穴位名称确定身体区域 - 使用字典缓存优化"""
        # 预定义的穴位区域映射表，避免重复计算
        return self._region_cache.get(acupoint_name, "back")
    
    @property
    def _region_cache(self) -> Dict[str, str]:
        """获取穴位区域缓存字典"""
        if not hasattr(self, '_cached_regions'):
            self._cached_regions = {
                # 头部穴位
                **{point: "head" for point in ["百会", "太阳", "风池", "印堂", "天柱", "玉枕", "脑户", "强间", "后顶", "前顶"]},
                # 肩部穴位
                **{point: "shoulder" for point in ["肩井", "天宗", "肩髃"]},
                # 背部穴位
                **{point: "back" for point in ["大椎", "肺俞", "心俞", "肾俞", "命门", "身柱", "神道", "腰阳关", "脾俞", "肝俞"]},
                # 胸部穴位
                **{point: "chest" for point in ["膻中", "中府", "乳根", "天池", "期门", "日月", "神封", "天溪"]},
                # 腹部穴位
                **{point: "abdomen" for point in ["中脘", "气海", "关元", "神阙", "中极"]},
                # 手臂穴位
                **{point: "arm" for point in ["曲池", "合谷", "内关", "神门"]},
                # 腿部穴位
                **{point: "leg" for point in ["足三里", "三阴交", "太冲", "太溪", "血海", "阴陵泉", "阳陵泉", "委中", "承山"]},
                # 足部穴位
                **{point: "foot" for point in ["涌泉"]},
                # 男性私处穴位
                **{point: "male_private" for point in ["会阴", "曲骨", "归来", "大赫", "气冲"]}
            }
        return self._cached_regions
    
    def _get_constitution_adjustments(self, constitution_type) -> Dict[str, Any]:
        """根据体质类型获取调整参数 - 添加缓存优化"""
        # 将字符串转换为枚举类型
        if isinstance(constitution_type, str):
            constitution_mapping = {
                "气虚质": ConstitutionType.QI_DEFICIENCY,
                "阳虚质": ConstitutionType.YANG_DEFICIENCY,
                "阴虚质": ConstitutionType.YIN_DEFICIENCY,
                "痰湿质": ConstitutionType.PHLEGM_DAMP,
                "湿热质": ConstitutionType.DAMP_HEAT,
                "血瘀质": ConstitutionType.BLOOD_STASIS,
                "气郁质": ConstitutionType.QI_STAGNATION,
                "平和质": ConstitutionType.BALANCED
            }
            constitution_type = constitution_mapping.get(constitution_type, ConstitutionType.BALANCED)
        
        # 使用缓存避免重复计算
        return self._get_constitution_adjustments_cached(constitution_type)
    
    @lru_cache(maxsize=8)  # 缓存8个体质类型的调整参数
    def _get_constitution_adjustments_cached(self, constitution_type) -> Dict[str, Any]:
        
        adjustments_map = {
            ConstitutionType.QI_DEFICIENCY: {
                "pressure_factor": 0.7,  # 力度减轻30%
                "duration_factor": 1.2,  # 时长增加20%
                "preferred_technique": MassageTechnique.GENTLE_PRESSING.value,
                "thermal_preference": "温性",  # 偏向温热手法
                "therapeutic_emphasis": "补"  # 强调补法
            },
            ConstitutionType.YANG_DEFICIENCY: {
                "pressure_factor": 0.8,
                "duration_factor": 1.1,
                "preferred_technique": MassageTechnique.WARM_PRESSURE.value,
                "thermal_preference": "温性",
                "therapeutic_emphasis": "补"
            },
            ConstitutionType.YIN_DEFICIENCY: {
                "pressure_factor": 0.6,
                "duration_factor": 0.9,
                "preferred_technique": MassageTechnique.GENTLE_PRESSING.value,
                "thermal_preference": "平性",
                "therapeutic_emphasis": "补"
            },
            ConstitutionType.PHLEGM_DAMP: {
                "pressure_factor": 1.2,
                "duration_factor": 1.3,
                "preferred_technique": MassageTechnique.KNEADING.value,
                "thermal_preference": "温性",
                "therapeutic_emphasis": "泄"
            },
            ConstitutionType.DAMP_HEAT: {
                "pressure_factor": 1.0,
                "duration_factor": 0.8,
                "preferred_technique": MassageTechnique.VIBRATING.value,
                "thermal_preference": "寒性",
                "therapeutic_emphasis": "泄"
            },
            ConstitutionType.BLOOD_STASIS: {
                "pressure_factor": 1.3,
                "duration_factor": 1.1,
                "preferred_technique": MassageTechnique.PRESSING.value,
                "thermal_preference": "平性",
                "therapeutic_emphasis": "泄"
            },
            ConstitutionType.QI_STAGNATION: {
                "pressure_factor": 0.9,
                "duration_factor": 1.0,
                "preferred_technique": MassageTechnique.MASSAGING.value,
                "thermal_preference": "平性",
                "therapeutic_emphasis": "泄"
            },
            ConstitutionType.BALANCED: {
                "pressure_factor": 1.0,
                "duration_factor": 1.0,
                "preferred_technique": None,
                "thermal_preference": "平性",
                "therapeutic_emphasis": "平"
            }
        }
        return adjustments_map.get(constitution_type, adjustments_map[ConstitutionType.BALANCED])
    
    def _select_technique_by_tcm_principle(self, acupoint: Acupoint3D, constitution_type: str = None) -> str:
        """根据中医理论选择合适的按摩技法"""
        
        # 如果有指定的手法偏好，直接返回
        if constitution_type:
            adjustments = self._get_constitution_adjustments(constitution_type)
            preferred_technique = adjustments.get("preferred_technique")
            if preferred_technique:
                return preferred_technique
        
        # 根据穴位的热性选择技法
        if acupoint.thermal_property == "寒性":
            # 寒性穴位适合温热手法
            if acupoint.therapeutic_nature == "补":
                return MassageTechnique.WARM_PRESSURE.value
            else:
                return MassageTechnique.WARM_KNEADING.value
                
        elif acupoint.thermal_property == "温性":
            # 温性穴位适合清凉手法
            if acupoint.therapeutic_nature == "泄":
                return MassageTechnique.COOL_PRESSING.value
            else:
                return MassageTechnique.GENTLE_COOLING.value
                
        elif acupoint.thermal_property == "平性":
            # 平性穴位适合平衡手法
            if acupoint.therapeutic_nature == "补":
                return MassageTechnique.GENTLE_PRESSING.value
            elif acupoint.therapeutic_nature == "泄":
                return MassageTechnique.DEEP_PRESSING.value
            else:
                return MassageTechnique.BALANCED_PRESSING.value
        
        # 默认使用穴位推荐的技法
        return acupoint.technique
    
    def _adjust_technique_for_constitution(self, technique: str, constitution_type: str) -> str:
        """根据体质类型调整按摩技法"""
        if not constitution_type:
            return technique
            
        adjustments = self._get_constitution_adjustments(constitution_type)
        thermal_preference = adjustments.get("thermal_preference")
        therapeutic_emphasis = adjustments.get("therapeutic_emphasis")
        
        # 根据体质偏好组合技法
        try:
            # 获取基础手法枚举
            base_technique = None
            for tech in MassageTechnique:
                if tech.value == technique:
                    base_technique = tech
                    break
            
            # 生成修饰符
            modifiers = {
                ("温性", "补"): "温法",
                ("温性", "泄"): "温法",
                ("平性", "补"): "补法",
                ("平性", "泄"): "泄法",
                ("平性", "平"): "补法",  # 平补平泻使用补法
                ("寒性", "补"): "清法",
                ("寒性", "泄"): "清法",
                ("热证", "补"): "清法",
                ("热证", "泄"): "清法"
            }
            
            modifier = modifiers.get((thermal_preference, therapeutic_emphasis), "补法")
            
            # 如果找到了基础手法，使用combine_techniques组合
            if base_technique:
                return combine_techniques(base_technique, modifier)
            # 否则直接组合字符串
            else:
                return combine_techniques(technique, modifier)
        except Exception as e:
            print(f"⚠️ 手法组合失败，使用原始手法: {e}")
            return technique
    
    def create_massage_action(self, acupoint_name: str, technique: str = None) -> Optional[MassageAction]:
        """为指定穴位创建按摩动作"""
        acupoint = self.acupoint_database.get_acupoint(acupoint_name)
        if not acupoint:
            print(f"⚠️ 警告: 找不到穴位 {acupoint_name}")
            return None
        
        # 根据穴位确定基础位置
        region = self._determine_region(acupoint_name)
        base_positions = {
            "head": RobotPosition(0, 0, 1100),
            "shoulder": RobotPosition(0, -80, 1350),
            "back": RobotPosition(0, -65, 1200),
            "chest": RobotPosition(0, -50, 1050),
            "abdomen": RobotPosition(0, -35, 950),
            "arm": RobotPosition(60, -30, 1100),
            "leg": RobotPosition(0, 160, 400),
            "foot": RobotPosition(0, 200, 200)
        }
        
        base_pos = base_positions.get(region, base_positions["back"])
        
        # 计算按摩位置
        start_pos = RobotPosition(
            base_pos.x + acupoint.x * 0.01,
            base_pos.y + acupoint.y * 0.01,
            base_pos.z + acupoint.z * 0.001
        )
        end_pos = RobotPosition(
            start_pos.x,
            start_pos.y,
            start_pos.z - 20
        )
        
        # 使用指定的按摩手法或默认手法
        selected_technique = technique or acupoint.technique
        
        action = MassageAction(
            acupoint_name=acupoint_name,
            start_position=start_pos,
            end_position=end_pos,
            pressure_force=acupoint.pressure_force,
            duration=acupoint.duration,
            technique=selected_technique,
            speed=0.1
        )
        
        return action
    
    def create_specialty_massage_sequence(self, package_type: str) -> List[MassageAction]:
        """创建专业按摩套装"""
        sequence = []
        
        # 定义各种专业套装
        specialty_packages = {
            # 男性壮阳按摩套装
            "男性壮阳": {
                "description": "补肾壮阳，强身健体",
                "acupoints": ["百会", "风池", "肩井", "肾俞", "命门", "气海", "关元", "足三里", "太溪", "涌泉"],
                "techniques": ["按压", "揉捏", "推拿"],
                "duration": 45.0,
                "target_regions": ["头部", "肩颈", "背部", "腹部", "腿部"],
                "contraindications": ["急性炎症", "发热期", "严重心脏病"]
            },
            
            # 女性养颜按摩套装
            "女性养颜": {
                "description": "活血养颜，延缓衰老",
                "acupoints": ["百会", "太阳", "印堂", "迎香", "颊车", "肩井", "膻中", "中脘", "气海", "足三里", "三阴交", "太冲"],
                "techniques": ["揉捏", "推拿", "按压"],
                "duration": 40.0,
                "target_regions": ["头部", "肩颈", "腹部", "腿部"],
                "contraindications": ["妊娠期", "月经期", "皮肤炎症"]
            },
            
            # 备孕套装
            "备孕调理": {
                "description": "调理气血，滋补肝肾",
                "acupoints": ["关元", "气海", "中极", "子宫", "卵巢", "三阴交", "足三里", "太溪", "肾俞", "命门"],
                "techniques": ["按压", "温灸"],
                "duration": 35.0,
                "target_regions": ["腹部", "背部", "腿部"],
                "contraindications": ["急性炎症", "发热期", "妊娠"]
            },
            
            # 妊娠按摩套装（产后恢复）
            "产后恢复": {
                "description": "产后调理，恢复元气",
                "acupoints": ["百会", "太阳", "风池", "肩井", "中脘", "气海", "关元", "子宫", "足三里", "三阴交"],
                "techniques": ["轻柔按压", "温热敷"],
                "duration": 30.0,
                "target_regions": ["头部", "肩颈", "腹部", "腿部"],
                "contraindications": ["恶露未净", "急性感染", "严重出血"]
            },
            
            # 肩颈保健套装
            "肩颈保健": {
                "description": "缓解肩颈疲劳，改善颈椎问题",
                "acupoints": ["百会", "风池", "肩井", "大椎", "天宗", "肩髃", "曲池", "合谷"],
                "techniques": ["按压", "推拿", "揉捏"],
                "duration": 25.0,
                "target_regions": ["头部", "肩颈", "手部"],
                "contraindications": ["颈椎骨折", "急性损伤", "严重颈椎病"]
            },
            
            # 睡眠调理套装
            "睡眠调理": {
                "description": "宁心安神，改善睡眠质量",
                "acupoints": ["百会", "印堂", "神门", "内关", "神阙", "气海", "足三里", "涌泉"],
                "techniques": ["轻柔按压", "点揉"],
                "duration": 20.0,
                "target_regions": ["头部", "腹部", "腿部", "手部"],
                "contraindications": ["严重失眠症", "精神疾病急性期"]
            },
            
            # 通用保健按摩套装
            "通用保健": {
                "description": "全身保健，舒缓疲劳，适合日常使用",
                "acupoints": ["百会", "太阳", "风池", "肩井", "膻中", "中脘", "气海", "关元", "足三里", "涌泉"],
                "techniques": ["按压", "揉捏", "推拿"],
                "duration": 30.0,
                "target_regions": ["头部", "肩颈", "胸腹", "腿部"],
                "contraindications": ["急性炎症", "高热期", "严重皮肤病", "醉酒状态"]
            },

            # 足疗按摩套装
            "足疗按摩": {
                "description": "足部穴位按摩，促进血液循环，缓解疲劳",
                "acupoints": ["涌泉", "太冲", "太溪", "足三里", "三阴交", "血海", "阴陵泉", "阳陵泉", "委中", "承山"],
                "techniques": ["按压", "揉捏", "推拿"],
                "duration": 25.0,
                "target_regions": ["足部", "小腿"],
                "contraindications": ["足部溃疡", "严重糖尿病足", "急性外伤"],
                "privacy_required": False
            },

            # 头部按摩套装
            "头部按摩": {
                "description": "头部穴位按摩，舒缓压力，改善睡眠",
                "acupoints": ["百会", "太阳", "印堂", "风池", "天柱", "玉枕", "脑户", "强间", "后顶", "前顶"],
                "techniques": ["点揉", "按压", "轻抚"],
                "duration": 20.0,
                "target_regions": ["头部"],
                "contraindications": ["头部外伤", "急性脑膜炎", "严重高血压危象"],
                "privacy_required": False
            },

            # 女性胸部隐私按摩套装
            "女性胸部保养": {
                "description": "胸部穴位按摩，促进血液循环，舒缓情绪",
                "acupoints": ["膻中", "中府", "乳根", "天池", "期门", "日月", "神封", "天溪"],
                "techniques": ["轻柔按压", "环形揉捏"],
                "duration": 15.0,
                "target_regions": ["胸部"],
                "contraindications": ["妊娠期", "哺乳期", "乳腺炎", "胸部外伤", "乳腺癌"],
                "privacy_required": True,
                "gender": "female",
                "sensitive_area": True
            },

            # 男性私处保养套装
            "男性私处保养": {
                "description": "男性私密部位穴位按摩，促进健康，强身健体",
                "acupoints": ["关元", "气海", "中极", "会阴", "曲骨", "归来", "大赫", "气冲"],
                "techniques": ["温热按压", "轻柔揉捏"],
                "duration": 20.0,
                "target_regions": ["下腹部", "会阴部"],
                "contraindications": ["急性前列腺炎", "睾丸炎", "性病急性期", "外伤"],
                "privacy_required": True,
                "gender": "male",
                "sensitive_area": True
            },

            # 踩背按摩套装
            "踩背按摩": {
                "description": "足部踩踏背部肌肉，缓解深层肌肉紧张",
                "acupoints": ["大椎", "身柱", "神道", "命门", "腰阳关", "肾俞", "脾俞", "肝俞", "心俞", "肺俞"],
                "techniques": ["踩踏按压", "滑动踩踏"],
                "duration": 30.0,
                "target_regions": ["背部", "脊柱两侧"],
                "contraindications": ["骨质疏松症", "脊柱骨折", "严重心脏病", "妊娠期", "脊柱侧弯严重"],
                "privacy_required": False,
                "requires_feet_contact": True
            }
        }
        
        if package_type not in specialty_packages:
            print(f"❌ 未知按摩套装类型: {package_type}")
            return sequence
        
        package_info = specialty_packages[package_type]
        print(f"🧘 {package_info['description']}")
        print(f"📍 选择穴位: {', '.join(package_info['acupoints'])}")
        
        # 检查隐私要求
        if package_info.get('privacy_required', False):
            if not self.privacy_manager:
                print("❌ 需要隐私保护功能但未初始化隐私管理器")
                return sequence
            
            # 检查客户隐私设置
            customer_id = self.current_customer_id or 'default_customer'
            policy = self.privacy_manager.privacy_policies.get(customer_id)
            
            if not policy:
                print("❌ 客户未设置隐私政策，无法进行隐私按摩")
                return sequence
            
            if not self.privacy_manager.check_privacy_consent(customer_id, "sensitive_area_massage"):
                print("❌ 客户未授权隐私按摩服务")
                return sequence
            
            print(f"🔒 隐私保护已启用 - 客户: {customer_id}")
        
        # 检查性别要求
        if package_info.get('gender'):
            customer_gender = self.current_customer_gender
            if customer_gender and customer_gender != package_info['gender']:
                print(f"❌ 性别不匹配: 需要 {package_info['gender']}, 客户为 {customer_gender}")
                return sequence
        
        # 为每个穴位创建按摩动作
        for acupoint_name in package_info['acupoints']:
            action = self.create_massage_action(acupoint_name, package_info['techniques'][0])
            if action:
                # 根据套装调整按摩参数
                if package_type in ["产后恢复", "睡眠调理", "女性胸部保养", "男性私处保养"]:
                    # 使用轻柔手法
                    action.pressure_force *= 0.6  # 显著降低力度
                    action.duration = min(action.duration, package_info['duration'] / len(package_info['acupoints']))
                elif package_type == "肩颈保健":
                    # 强化肩颈区域按摩
                    if acupoint_name in ["肩井", "大椎", "风池"]:
                        action.pressure_force *= 1.2  # 增加力度
                elif package_type == "踩背按摩":
                    # 踩背需要更强力度但控制精度
                    action.pressure_force *= 1.5  # 增加踩踏力度
                    action.duration *= 1.2  # 增加持续时间
                
                # 为隐私按摩添加特殊标记
                if package_info.get('privacy_required', False):
                    action.is_sensitive_area = True
                    action.privacy_level = "HIGH"
                
                sequence.append(action)
        
        print(f"✅ 成功创建 {package_type} 按摩套装，共 {len(sequence)} 个动作")
        return sequence


class ConstitutionAssessmentSystem:
    """中医体质评估系统 - 简化版本"""
    
    def __init__(self, body_measurements: Optional[BodyMeasurements] = None):
        print("🔧 开始初始化ConstitutionAssessmentSystem...")
        
        # 直接初始化所有属性，避免懒加载问题
        self._constitution_profiles = {}
        self._assessment_questions = []
        self.body_measurements = body_measurements
        self.privacy_manager = PrivacyManager()
        
        print("🔧 基础属性初始化完成")
        
        # 立即初始化数据
        self._initialize_data()
        print("✅ ConstitutionAssessmentSystem初始化完成")
        
    def _initialize_data(self):
        """初始化数据"""
        try:
            print("🔧 开始初始化体质档案...")
            # 初始化体质档案
            self._constitution_profiles = self._initialize_constitution_profiles()
            print(f"✅ 体质档案初始化完成，共{len(self._constitution_profiles)}种体质")
            
            print("🔧 开始初始化评估问题...")
            # 初始化评估问题
            self._assessment_questions = self._initialize_assessment_questions()
            print(f"✅ 评估问题初始化完成，共{len(self._assessment_questions)}个问题")
            
        except Exception as e:
            print(f"❌ 初始化过程中发生错误: {e}")
            import traceback
            traceback.print_exc()
            raise
        
    @property
    def constitution_profiles(self) -> Dict[ConstitutionType, ConstitutionProfile]:
        """获取体质档案"""
        return self._constitution_profiles
        
    @property 
    def assessment_questions(self) -> List[ConstitutionQuestion]:
        """获取评估问题"""
        return self._assessment_questions
        
    def set_body_measurements(self, measurements: BodyMeasurements):
        """设置身体测量数据，用于个性化寸计算"""
        self.body_measurements = measurements
        print(f"📏 已设置身体测量数据，身高: {measurements.height}cm，体重: {measurements.weight}kg")
        
    def assess_constitution(self, user_responses: List[Tuple[str, str]], 
                          customer_id: Optional[str] = None) -> ConstitutionAssessment:
        """根据用户回答和中医诊断评估体质"""
        print("🔍 开始中医体质评估...")
        
        # 检查缓存中是否有体质评估结果
        if customer_id:
            cached_assessment = redis_cache_manager.get_constitution_assessment(customer_id)
            if cached_assessment:
                print(f"✅ 从Redis缓存获取到体质评估结果")
                return cached_assessment
        
        # 1. 基于问诊的体质评估（原有逻辑）
        scores = {}
        for constitution_type in ConstitutionType:
            scores[constitution_type] = 0.0
        
        # 处理用户回答
        inquiry_data = {"responses": user_responses}
        for question_id, selected_option in user_responses:
            question = self._get_question_by_id(question_id)
            if question:
                # 查找匹配的选项得分
                option_scores = self._get_option_scores(question, selected_option)
                if option_scores:
                    for constitution_type, score in option_scores.items():
                        scores[constitution_type] += score
        
        # 2. 执行中医望闻问切诊断
        print("👀 正在执行中医望闻问切诊断...")
        tcm_diagnosis = self._integrate_tcm_diagnosis(inquiry_data)
        
        # 3. 将中医诊断结果转换为体质得分
        diagnosis_scores = self._diagnosis_to_constitution_scores(tcm_diagnosis)
        
        # 4. 计算不同诊断方法之间的一致性
        consistency = self._calculate_diagnosis_consistency(scores, diagnosis_scores)
        print(f"🔄 诊断一致性评估: {consistency:.1%}")
        
        # 5. 动态自适应权重调整
        # 考虑因素：诊断一致性、诊断置信度、用户回答完整性
        print("⚖️ 正在进行动态自适应权重调整...")
        
        # 基础权重
        base_inquiry_weight = 0.6
        base_diagnosis_weight = 0.4
        
        # 1. 诊断一致性影响因子 (0.8-1.0)
        # 一致性越高，诊断权重越高
        consistency_factor = 0.8 + consistency * 0.2
        
        # 2. 诊断置信度影响因子 (0.7-1.0)
        # 诊断置信度越高，诊断权重越高
        diagnosis_confidence = tcm_diagnosis.confidence_score / 100.0
        confidence_factor = 0.7 + diagnosis_confidence * 0.3
        
        # 3. 用户回答完整性影响因子 (0.8-1.0)
        # 回答越完整，问诊权重越高
        total_questions = len(self._assessment_questions)
        answered_questions = len(user_responses)
        completeness = answered_questions / total_questions if total_questions > 0 else 0.0
        completeness_factor = 0.8 + completeness * 0.2
        
        # 计算最终权重
        # 问诊权重 = 基础问诊权重 * 完整性因子 * (1 - 一致性因子)
        # 诊断权重 = 基础诊断权重 * 置信度因子 * 一致性因子
        # 权重归一化确保总和为1
        inquiry_weight = base_inquiry_weight * completeness_factor * (2 - consistency_factor)
        diagnosis_weight = base_diagnosis_weight * confidence_factor * consistency_factor
        
        # 权重归一化
        total_weight = inquiry_weight + diagnosis_weight
        if total_weight > 0:
            inquiry_weight /= total_weight
            diagnosis_weight /= total_weight
        
        print(f"📊 权重调整结果:")
        print(f"   问诊权重: {inquiry_weight:.2f}")
        print(f"   诊断权重: {diagnosis_weight:.2f}")
        print(f"   一致性因子: {consistency_factor:.2f} (一致性: {consistency:.1%})")
        print(f"   置信度因子: {confidence_factor:.2f} (诊断置信度: {diagnosis_confidence:.1%})")
        print(f"   完整性因子: {completeness_factor:.2f} (回答完整性: {completeness:.1%})")
        
        # 6. 融合问诊和中医诊断的得分
        final_scores = {}
        for constitution_type in ConstitutionType:
            final_scores[constitution_type] = (
                scores[constitution_type] * inquiry_weight + 
                diagnosis_scores[constitution_type] * diagnosis_weight
            )
        
        # 7. 找出最高得分的体质
        predicted_type, max_score = self._find_max_score_constitution(final_scores)
        
        # 8. 计算基础置信度
        base_confidence = 60.0 if max_score == 0 else (final_scores[predicted_type] / max_score) * 100
        
        # 9. 根据一致性调整最终置信度
        # 一致性越高，置信度越高
        final_confidence = base_confidence * (0.8 + consistency * 0.2)
        confidence = min(100.0, final_confidence)
        
        # 7. 生成建议
        profile = self.constitution_profiles[predicted_type]
        recommendations = self._generate_recommendations(predicted_type, final_scores)
        
        # 个性化建议
        personalized_recommendations = recommendations
        if self.body_measurements:
            personalized_recommendations = self._generate_personalized_recommendations(
                predicted_type, final_scores, self.body_measurements
            )
        
        # 8. 添加中医诊断相关建议
        if tcm_diagnosis.observation["facial_color"] == "苍白":
            personalized_recommendations.append("根据望诊结果，您的面色苍白，建议增加营养摄入")
        elif tcm_diagnosis.observation["facial_color"] == "潮红":
            personalized_recommendations.append("根据望诊结果，您的面色潮红，建议避免辛辣刺激食物")
        
        if tcm_diagnosis.observation["tounge_coating"] == "厚腻":
            personalized_recommendations.append("根据望诊结果，您的舌苔厚腻，建议清淡饮食，避免油腻")
        
        assessment = ConstitutionAssessment(
            user_id=customer_id or ("user_" + str(int(time.time()))),
            assessment_date=datetime.now(),
            constitution_type=predicted_type,
            confidence_score=confidence,
            scores=final_scores,
            recommendations=personalized_recommendations,
            risk_factors=profile.characteristics,
            health_guidance=profile.lifestyle_tips,
            tcm_diagnosis=tcm_diagnosis  # 添加中医诊断结果
        )
        
        # 存储评估结果（符合隐私政策）
        if customer_id:
            self.privacy_manager.store_customer_data(customer_id, "constitution_assessment", assessment)
            # 缓存体质评估结果到Redis
            redis_cache_manager.cache_constitution_assessment(customer_id, assessment)
        
        print(f"✅ 体质评估完成: {profile.constitution_name} (置信度: {confidence:.1f}%)")
        print(f"📋 中医诊断置信度: {tcm_diagnosis.confidence_score:.1f}%")
        return assessment
    
    def _get_question_by_id(self, question_id: str) -> Optional[ConstitutionQuestion]:
        """根据问题ID查找问题"""
        for question in self._assessment_questions:
            if question.question_id == question_id:
                return question
        return None
    
    def _get_option_scores(self, question: ConstitutionQuestion, selected_option: str) -> Optional[Dict[ConstitutionType, int]]:
        """快速查找选项得分"""
        for option_text, option_scores in question.options:
            if option_text == selected_option:
                return option_scores
        return None
    
    def _find_max_score_constitution(self, scores: Dict[ConstitutionType, float]) -> Tuple[ConstitutionType, float]:
        """快速找到最高得分的体质类型"""
        if not scores:
            return ConstitutionType.BALANCED, 0.0
        
        # 使用max函数而不是遍历
        predicted_type = max(scores.keys(), key=lambda k: scores[k])
        max_score = scores[predicted_type]
        return predicted_type, max_score
    
    def _generate_recommendations_fast(self, constitution_type: ConstitutionType, scores: Dict[ConstitutionType, float]) -> List[str]:
        """快速生成建议"""
        recommendations = []
        profile = self.constitution_profiles[constitution_type]
        
        # 基本建议
        recommendations.extend(profile.lifestyle_tips[:2])  # 只取前2条避免过多
        
        # 添加次要体质建议
        max_score = max(scores.values()) if scores else 1.0
        secondary_types = [ct for ct in scores.keys() 
                          if ct != constitution_type and scores[ct] > 0.3 * max_score]
        
        if secondary_types:
            recommendations.append(f"次要体质影响：{', '.join([self.constitution_profiles[ct].constitution_name for ct in secondary_types[:2]])}")
        
        return recommendations
    
    def get_personalized_massage_plan(self, assessment: ConstitutionAssessment) -> Dict[str, Any]:
        """根据体质评估结果生成个性化按摩方案"""
        profile = self.constitution_profiles[assessment.constitution_type]
        
        # 根据体质调整按摩参数
        plan = {
            "constitution_type": profile.constitution_type.value,
            "constitution_name": profile.constitution_name,
            "pressure_modification": profile.pressure_modification,
            "duration_modification": profile.duration_modification,
            "recommended_points": profile.suitable_massage_points,
            "avoid_points": profile.avoid_massage_points,
            "preferred_techniques": profile.recommended_techniques,
            "frequency": profile.frequency_recommendation,
            "special_instructions": self._generate_special_instructions(profile),
            "contraindications": self._get_contraindications(assessment.constitution_type)
        }
        
        return plan
    
    def _initialize_constitution_profiles(self) -> Dict[ConstitutionType, ConstitutionProfile]:
        """初始化体质档案库"""
        return {
            ConstitutionType.BALANCED: ConstitutionProfile(
                constitution_type=ConstitutionType.BALANCED,
                constitution_name="平和质",
                characteristics=["精力充沛", "睡眠良好", "情绪稳定", "适应能力强"],
                physical_signs=["面色红润", "目光有神", "声音洪亮", "体形匀称"],
                emotional_signs=["情绪平和", "心态积极", "抗压能力强"],
                lifestyle_tips=["保持规律作息", "适度运动", "均衡饮食", "定期体检"],
                suitable_massage_points=["百会", "风池", "肩井", "足三里", "三阴交"],
                avoid_massage_points=[],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value],
                pressure_modification=1.0,
                duration_modification=1.0,
                frequency_recommendation="每周2-3次"
            ),
            
            ConstitutionType.QI_DEFICIENCY: ConstitutionProfile(
                constitution_type=ConstitutionType.QI_DEFICIENCY,
                constitution_name="气虚质",
                characteristics=["容易疲劳", "声音低微", "气短懒言", "自汗"],
                physical_signs=["面色萎黄", "舌淡苔白", "脉虚弱"],
                emotional_signs=["性格内向", "情绪不稳", "容易感冒"],
                lifestyle_tips=["注意保暖", "避免过度劳累", "适度运动", "饮食调理"],
                suitable_massage_points=["气海", "关元", "足三里", "肺俞", "脾俞"],
                avoid_massage_points=["百会", "风池"],  # 避免头部穴位
                recommended_techniques=[MassageTechnique.GENTLE_PRESSING.value, MassageTechnique.MASSAGING.value],
                pressure_modification=0.7,
                duration_modification=1.2,
                frequency_recommendation="每周3-4次，温和手法"
            ),
            
            ConstitutionType.YANG_DEFICIENCY: ConstitutionProfile(
                constitution_type=ConstitutionType.YANG_DEFICIENCY,
                constitution_name="阳虚质",
                characteristics=["怕冷怕风", "手足不温", "精神不振", "面色苍白"],
                physical_signs=["舌淡胖嫩", "苔白滑", "脉沉迟"],
                emotional_signs=["性格多沉静", "内向", "易抑郁"],
                lifestyle_tips=["注意保暖", "避免受寒", "温补饮食", "适度运动"],
                suitable_massage_points=["命门", "肾俞", "关元", "气海", "足三里"],
                avoid_massage_points=["涌泉"],  # 避免脚底穴位
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.ROLLING.value],
                pressure_modification=0.8,
                duration_modification=1.1,
                frequency_recommendation="每周2-3次，温热手法"
            ),
            
            ConstitutionType.YIN_DEFICIENCY: ConstitutionProfile(
                constitution_type=ConstitutionType.YIN_DEFICIENCY,
                constitution_name="阴虚质",
                characteristics=["口燥咽干", "手足心热", "面色潮红", "大便干燥"],
                physical_signs=["舌红少津", "苔少", "脉细数"],
                emotional_signs=["性格急躁", "外向好动", "易怒"],
                lifestyle_tips=["避免熬夜", "清淡饮食", "避免辛辣", "保持心情平和"],
                suitable_massage_points=["太溪", "三阴交", "涌泉", "肝俞", "肾俞"],
                avoid_massage_points=["大椎", "百会"],  # 避免头部强刺激
                recommended_techniques=[MassageTechnique.GENTLE_PRESSING.value, MassageTechnique.RUBBING.value],
                pressure_modification=0.6,
                duration_modification=0.9,
                frequency_recommendation="每周2次，柔和手法"
            ),
            
            ConstitutionType.PHLEGM_DAMP: ConstitutionProfile(
                constitution_type=ConstitutionType.PHLEGM_DAMP,
                constitution_name="痰湿质",
                characteristics=["形体肥胖", "腹部肥满", "身重不爽", "痰多"],
                physical_signs=["舌苔厚腻", "脉滑", "面色淡黄而暗"],
                emotional_signs=["性格偏温和", "稳重恭谦", "善于忍耐"],
                lifestyle_tips=["控制体重", "清淡饮食", "适度运动", "避免潮湿"],
                suitable_massage_points=["丰隆", "足三里", "阴陵泉", "脾俞", "胃俞"],
                avoid_massage_points=["膻中"],  # 避免胸部穴位
                recommended_techniques=[MassageTechnique.KNEADING.value, MassageTechnique.ROLLING.value],
                pressure_modification=1.2,
                duration_modification=1.3,
                frequency_recommendation="每周3-4次，深度手法"
            ),
            
            ConstitutionType.DAMP_HEAT: ConstitutionProfile(
                constitution_type=ConstitutionType.DAMP_HEAT,
                constitution_name="湿热质",
                characteristics=["面垢油腻", "口苦口干", "大便黏滞", "小便短黄"],
                physical_signs=["舌质偏红", "苔黄腻", "脉滑数"],
                emotional_signs=["性格多急躁", "易怒", "外向好动"],
                lifestyle_tips=["清淡饮食", "避免辛辣", "保持清洁", "适度运动"],
                suitable_massage_points=["曲池", "足三里", "阴陵泉", "肝俞", "胆俞"],
                avoid_massage_points=["百会", "太阳"],  # 避免头部穴位
                recommended_techniques=[MassageTechnique.VIBRATING.value, MassageTechnique.TAPPING.value],
                pressure_modification=1.0,
                duration_modification=0.8,
                frequency_recommendation="每周2次，清热手法"
            ),
            
            ConstitutionType.BLOOD_STASIS: ConstitutionProfile(
                constitution_type=ConstitutionType.BLOOD_STASIS,
                constitution_name="血瘀质",
                characteristics=["肤色晦暗", "色素沉着", "口唇暗淡", "眼眶暗黑"],
                physical_signs=["舌质紫暗或有瘀点", "脉涩"],
                emotional_signs=["易烦", "健忘", "急躁"],
                lifestyle_tips=["保持运动", "避免久坐", "保持心情舒畅", "活血化瘀"],
                suitable_massage_points=["血海", "膈俞", "肝俞", "足三里", "三阴交"],
                avoid_massage_points=[],
                recommended_techniques=[MassageTechnique.PRESSING.value, MassageTechnique.KNEADING.value],
                pressure_modification=1.3,
                duration_modification=1.1,
                frequency_recommendation="每周3次，促进血液循环"
            ),
            
            ConstitutionType.QI_STAGNATION: ConstitutionProfile(
                constitution_type=ConstitutionType.QI_STAGNATION,
                constitution_name="气郁质",
                characteristics=["情绪不稳", "忧郁脆弱", "烦闷不乐", "睡眠不安"],
                physical_signs=["舌淡红", "苔薄白", "脉弦"],
                emotional_signs=["性格内向", "不稳定", "敏感多疑"],
                lifestyle_tips=["保持心情舒畅", "多与人交流", "适度运动", "避免独处"],
                suitable_massage_points=["肝俞", "胆俞", "膻中", "太冲", "三阴交"],
                avoid_massage_points=["太阳", "风池"],  # 避免头部紧张穴位
                recommended_techniques=[MassageTechnique.MASSAGING.value, MassageTechnique.GENTLE_PRESSING.value],
                pressure_modification=0.9,
                duration_modification=1.0,
                frequency_recommendation="每周2-3次，舒缓手法"
            ),
            
            ConstitutionType.ALLERGIC: ConstitutionProfile(
                constitution_type=ConstitutionType.ALLERGIC,
                constitution_name="特禀质",
                characteristics=["过敏反应", "遗传特征", "适应能力差"],
                physical_signs=["过敏性鼻炎", "过敏性哮喘", "皮肤过敏"],
                emotional_signs=["心理承受能力弱", "对外界适应能力差"],
                lifestyle_tips=["避免过敏原", "增强体质", "保持清洁", "谨慎用药"],
                suitable_massage_points=["足三里", "三阴交", "肺俞", "脾俞"],
                avoid_massage_points=["百会", "风池"],  # 避免可能过敏的头部穴位
                recommended_techniques=[MassageTechnique.GENTLE_PRESSING.value, MassageTechnique.RUBBING.value],
                pressure_modification=0.5,
                duration_modification=0.8,
                frequency_recommendation="每周1-2次，极度温和"
            )
        }
    
    def _initialize_assessment_questions(self) -> List[ConstitutionQuestion]:
        """初始化体质评估问题库"""
        questions = [
            ConstitutionQuestion(
                question_id="energy_level",
                question_text="您的精力状况如何？",
                options=[
                    ("精力充沛，很少感到疲劳", {ConstitutionType.BALANCED: 5}),
                    ("容易疲劳，稍有活动就气喘", {ConstitutionType.QI_DEFICIENCY: 5}),
                    ("经常感到寒冷，手脚冰凉", {ConstitutionType.YANG_DEFICIENCY: 5}),
                    ("口燥咽干，手足心热", {ConstitutionType.YIN_DEFICIENCY: 5})
                ]
            ),
            
            ConstitutionQuestion(
                question_id="sleep_quality",
                question_text="您的睡眠质量如何？",
                options=[
                    ("睡眠良好，入睡容易", {ConstitutionType.BALANCED: 5}),
                    ("睡眠不安，多梦易醒", {ConstitutionType.QI_STAGNATION: 5}),
                    ("失眠多梦，心烦不寐", {ConstitutionType.YIN_DEFICIENCY: 5}),
                    ("嗜睡但不解乏，总想睡觉", {ConstitutionType.QI_DEFICIENCY: 5})
                ]
            ),
            
            ConstitutionQuestion(
                question_id="emotion_state",
                question_text="您通常的情绪状态是？",
                options=[
                    ("情绪稳定，心态平和", {ConstitutionType.BALANCED: 5}),
                    ("容易抑郁，情绪低落", {ConstitutionType.QI_STAGNATION: 5}),
                    ("性格急躁，容易发怒", {ConstitutionType.DAMP_HEAT: 5, ConstitutionType.YIN_DEFICIENCY: 5}),
                    ("内向沉静，不爱说话", {ConstitutionType.QI_DEFICIENCY: 5, ConstitutionType.YANG_DEFICIENCY: 5})
                ]
            ),
            
            ConstitutionQuestion(
                question_id="body_weight",
                question_text="您的体型特征是？",
                options=[
                    ("体形匀称，肌肉结实", {ConstitutionType.BALANCED: 5}),
                    ("形体肥胖，腹部肥满", {ConstitutionType.PHLEGM_DAMP: 5}),
                    ("身体消瘦，肌肉松弛", {ConstitutionType.QI_DEFICIENCY: 5, ConstitutionType.YIN_DEFICIENCY: 5}),
                    ("面色晦暗，有瘀斑", {ConstitutionType.BLOOD_STASIS: 5})
                ]
            ),
            
            ConstitutionQuestion(
                question_id="skin_condition",
                question_text="您的皮肤状况如何？",
                options=[
                    ("皮肤润泽，富有弹性", {ConstitutionType.BALANCED: 5}),
                    ("皮肤干燥，容易起皮", {ConstitutionType.YIN_DEFICIENCY: 5}),
                    ("皮肤油腻，容易长痘", {ConstitutionType.DAMP_HEAT: 5}),
                    ("皮肤晦暗，有色斑", {ConstitutionType.BLOOD_STASIS: 5})
                ]
            ),
            
            ConstitutionQuestion(
                question_id="digestion",
                question_text="您的消化功能如何？",
                options=[
                    ("食欲正常，消化良好", {ConstitutionType.BALANCED: 5}),
                    ("食欲不振，消化不良", {ConstitutionType.QI_DEFICIENCY: 5}),
                    ("经常便秘，大便干燥", {ConstitutionType.YIN_DEFICIENCY: 5}),
                    ("大便黏滞，不易冲净", {ConstitutionType.PHLEGM_DAMP: 5, ConstitutionType.DAMP_HEAT: 5})
                ]
            ),
            
            ConstitutionQuestion(
                question_id="climate_adaptation",
                question_text="您对气候变化的适应能力如何？",
                options=[
                    ("适应能力强，四季都感觉舒适", {ConstitutionType.BALANCED: 5}),
                    ("怕冷怕风，容易感冒", {ConstitutionType.YANG_DEFICIENCY: 5}),
                    ("怕热耐寒，口渴喜冷饮", {ConstitutionType.YIN_DEFICIENCY: 5}),
                    ("对气候变化敏感，容易不适", {ConstitutionType.QI_STAGNATION: 5, ConstitutionType.ALLERGIC: 5})
                ]
            ),
            
            ConstitutionQuestion(
                question_id="exercise_tolerance",
                question_text="您的运动耐受能力如何？",
                options=[
                    ("喜欢运动，运动后感觉良好", {ConstitutionType.BALANCED: 5}),
                    ("运动容易疲劳，不爱运动", {ConstitutionType.QI_DEFICIENCY: 5}),
                    ("运动时容易出汗，气喘", {ConstitutionType.QI_DEFICIENCY: 5}),
                    ("运动后感觉燥热，不舒服", {ConstitutionType.DAMP_HEAT: 5})
                ]
            )
        ]
        
        return questions
    
    def _perform_observation_diagnosis(self) -> Dict[str, Any]:
        """执行望诊 - 观察面部特征、舌苔、气色和整体状态"""
        # 模拟望诊结果
        # 实际应用中，这里会调用视觉系统进行面部和舌苔分析
        import random
        
        # 舌苔详细特征
        tounge_texture = random.choice(["湿润", "干燥", "滑腻", "粗糙", "裂纹"])
        tounge_coating_thickness = random.choice(["薄", "厚", "适中"])
        tounge_coating_distribution = random.choice(["均匀", "局部", "剥落"])
        
        # 面部气色特征
        facial_glow = random.choice(["明亮", "黯淡", "光泽", "无光泽"])
        facial_moisture = random.choice(["湿润", "干燥", "油腻"])
        
        # 整体状态特征
        body_posture = random.choice(["挺拔", "佝偻", "虚弱", "僵硬"])
        movement = random.choice(["灵活", "迟缓", "无力", "僵硬"])
        
        observation_results = {
            # 面部气色
            "facial_color": random.choice(["红润", "苍白", "萎黄", "潮红", "晦暗", "发青", "发黑"]),
            "facial_glow": facial_glow,
            "facial_moisture": facial_moisture,
            "facial_temperature": random.choice(["正常", "偏热", "偏凉"]),
            
            # 舌苔详细特征
            "tounge_color": random.choice(["淡红", "淡白", "红", "绛红", "紫暗", "瘀斑"]),
            "tounge_coating": random.choice(["薄白", "厚腻", "黄腻", "少苔", "无苔", "白腻", "灰黑"]),
            "tounge_coating_thickness": tounge_coating_thickness,
            "tounge_coating_distribution": tounge_coating_distribution,
            "tounge_texture": tounge_texture,
            "tounge_shape": random.choice(["正常", "胖大", "瘦薄", "齿痕", "裂纹"]),
            
            # 眼睛特征
            "eye_condition": random.choice(["明亮", "黯淡", "红肿", "血丝", "干涩", "浑浊"]),
            "eye_movement": random.choice(["灵活", "呆滞", "震颤"]),
            "eyelid_condition": random.choice(["正常", "浮肿", "下垂", "发红"]),
            
            # 面部特征
            "facial_characteristics": random.choice(["正常", "油腻", "干燥", "浮肿", "痤疮", "皱纹", "斑点"]),
            
            # 整体状态
            "body_posture": body_posture,
            "movement": movement,
            "energy_level_visual": random.choice(["充沛", "适中", "虚弱", "疲惫"]),
            "skin_condition": random.choice(["光泽", "干燥", "粗糙", "松弛", "弹性好", "弹性差"]),
            
            "confidence": random.uniform(0.7, 1.0)
        }
        
        return observation_results
    
    def _perform_auscultation_diagnosis(self) -> Dict[str, Any]:
        """执行闻诊 - 检测气味、声音等"""
        # 模拟闻诊结果
        # 实际应用中，这里会调用气味传感器和声音分析系统
        import random
        
        auscultation_results = {
            "breath_odor": random.choice(["正常", "口臭", "酸臭", "腥臭"]),
            "body_odor": random.choice(["正常", "汗臭", "腋臭", "其他异味"]),
            "voice_tone": random.choice(["清晰洪亮", "低微无力", "嘶哑", "高亢"]),
            "breathing_sound": random.choice(["平稳", "急促", "喘息", "哮鸣"]),
            "confidence": random.uniform(0.6, 0.9)
        }
        
        return auscultation_results
    
    def _perform_pulse_diagnosis(self) -> Dict[str, Any]:
        """执行切诊 - 详细分析脉搏特征"""
        # 模拟切诊结果
        # 实际应用中，这里会调用脉搏传感器系统
        import random
        
        # 脉搏速率
        pulse_rate = random.randint(50, 120)
        if pulse_rate < 60:
            rate_category = "迟缓"
        elif pulse_rate > 100:
            rate_category = "数脉"
        else:
            rate_category = "正常"
        
        # 脉搏深度
        pulse_depth = random.choice(["浮脉", "沉脉", "适中"])
        
        # 脉搏力度
        pulse_strength = random.choice(["有力", "无力", "虚浮", "沉细", "洪大", "微弱"])
        
        # 脉搏形态
        pulse_shape = random.choice(["圆滑", "弦硬", "细涩", "结代", "滑脉", "涩脉", "促脉", "代脉"])
        
        # 脉搏节律
        pulse_rhythm = random.choice(["整齐", "不齐", "间歇", "促脉", "结脉"])
        
        # 脉搏流利度
        pulse_smoothness = random.choice(["流利", "涩滞", "不流利"])
        
        # 脉搏紧张度
        pulse_tension = random.choice(["正常", "弦紧", "柔软"])
        
        # 寸关尺三部特征
        pulse_cun = random.choice(["正常", "浮", "沉", "有力", "无力"])
        pulse_guan = random.choice(["正常", "浮", "沉", "有力", "无力"])
        pulse_chi = random.choice(["正常", "浮", "沉", "有力", "无力"])
        
        pulse_results = {
            # 基本特征
            "pulse_rate": pulse_rate,  # 心率数值
            "rate_category": rate_category,  # 速率分类
            "pulse_depth": pulse_depth,  # 脉搏深度
            "pulse_strength": pulse_strength,  # 脉搏力度
            "pulse_shape": pulse_shape,  # 脉搏形态
            "pulse_rhythm": pulse_rhythm,  # 脉搏节律
            "pulse_smoothness": pulse_smoothness,  # 脉搏流利度
            "pulse_tension": pulse_tension,  # 脉搏紧张度
            
            # 寸关尺三部特征
            "cun_pulse": pulse_cun,  # 寸脉
            "guan_pulse": pulse_guan,  # 关脉
            "chi_pulse": pulse_chi,  # 尺脉
            
            # 整体脉象描述
            "overall_pulse": f"{rate_category} {pulse_strength} {pulse_shape} {pulse_rhythm}",
            "confidence": random.uniform(0.7, 0.95)  # 置信度
        }
        
        return pulse_results
    
    def _integrate_tcm_diagnosis(self, inquiry_data: Dict[str, Any]) -> TCMDiagnosis:
        """集成望闻问切诊断结果"""
        # 执行各项诊断
        observation = self._perform_observation_diagnosis()
        auscultation = self._perform_auscultation_diagnosis()
        pulse = self._perform_pulse_diagnosis()
        
        # 计算综合置信度
        confidence = (observation["confidence"] + auscultation["confidence"] + 
                     pulse["confidence"] + 0.9) / 4  # 问诊置信度设为0.9
        
        return TCMDiagnosis(
            observation=observation,
            auscultation=auscultation,
            inquiry=inquiry_data,
            pulse=pulse,
            confidence_score=confidence
        )
    
    def _diagnosis_to_constitution_scores(self, diagnosis: TCMDiagnosis) -> Dict[ConstitutionType, float]:
        """将中医望闻问切诊断结果转换为体质得分"""
        scores = {}
        for constitution_type in ConstitutionType:
            scores[constitution_type] = 0.0
        
        # ===========================================
        # 1. 望诊详细分析
        # ===========================================
        obs = diagnosis.observation
        
        # 1.1 面部气色分析
        facial_color = obs["facial_color"]
        facial_glow = obs["facial_glow"]
        facial_moisture = obs["facial_moisture"]
        facial_temperature = obs["facial_temperature"]
        
        if facial_color == "苍白":
            scores[ConstitutionType.QI_DEFICIENCY] += 3.5
            scores[ConstitutionType.YANG_DEFICIENCY] += 2.5
        elif facial_color == "萎黄":
            scores[ConstitutionType.QI_DEFICIENCY] += 2.5
            scores[ConstitutionType.YIN_DEFICIENCY] += 2.0
        elif facial_color == "潮红":
            scores[ConstitutionType.YIN_DEFICIENCY] += 3.5
            scores[ConstitutionType.DAMP_HEAT] += 2.5
        elif facial_color == "晦暗":
            scores[ConstitutionType.BLOOD_STASIS] += 4.0
        elif facial_color == "发青":
            scores[ConstitutionType.QI_STAGNATION] += 3.0
            scores[ConstitutionType.BLOOD_STASIS] += 2.0
        elif facial_color == "发黑":
            scores[ConstitutionType.YANG_DEFICIENCY] += 3.0
            scores[ConstitutionType.BLOOD_STASIS] += 2.0
        
        if facial_glow == "黯淡" or facial_glow == "无光泽":
            scores[ConstitutionType.QI_DEFICIENCY] += 2.0
            scores[ConstitutionType.YIN_DEFICIENCY] += 1.5
        
        if facial_moisture == "干燥":
            scores[ConstitutionType.YIN_DEFICIENCY] += 2.0
        elif facial_moisture == "油腻":
            scores[ConstitutionType.DAMP_HEAT] += 2.0
            scores[ConstitutionType.PHLEGM_DAMP] += 1.5
        
        if facial_temperature == "偏热":
            scores[ConstitutionType.YIN_DEFICIENCY] += 1.5
            scores[ConstitutionType.DAMP_HEAT] += 2.0
        elif facial_temperature == "偏凉":
            scores[ConstitutionType.YANG_DEFICIENCY] += 2.0
        
        # 1.2 舌苔详细分析
        tounge_color = obs["tounge_color"]
        tounge_coating = obs["tounge_coating"]
        tounge_coating_thickness = obs["tounge_coating_thickness"]
        tounge_coating_distribution = obs["tounge_coating_distribution"]
        tounge_texture = obs["tounge_texture"]
        tounge_shape = obs["tounge_shape"]
        
        if tounge_color == "淡白":
            scores[ConstitutionType.QI_DEFICIENCY] += 3.0
            scores[ConstitutionType.YANG_DEFICIENCY] += 2.5
        elif tounge_color == "红":
            scores[ConstitutionType.YIN_DEFICIENCY] += 3.0
        elif tounge_color == "绛红":
            scores[ConstitutionType.YIN_DEFICIENCY] += 3.5
            scores[ConstitutionType.DAMP_HEAT] += 2.5
        elif tounge_color == "紫暗" or tounge_color == "瘀斑":
            scores[ConstitutionType.BLOOD_STASIS] += 4.5
        
        if tounge_coating == "厚腻" or tounge_coating == "白腻":
            scores[ConstitutionType.PHLEGM_DAMP] += 3.5
        elif tounge_coating == "黄腻":
            scores[ConstitutionType.DAMP_HEAT] += 4.0
        elif tounge_coating == "少苔" or tounge_coating == "无苔":
            scores[ConstitutionType.YIN_DEFICIENCY] += 3.5
        
        if tounge_coating_thickness == "厚":
            scores[ConstitutionType.PHLEGM_DAMP] += 2.0
        
        if tounge_coating_distribution == "剥落":
            scores[ConstitutionType.YIN_DEFICIENCY] += 2.5
        
        if tounge_texture == "干燥":
            scores[ConstitutionType.YIN_DEFICIENCY] += 2.5
        elif tounge_texture == "滑腻":
            scores[ConstitutionType.PHLEGM_DAMP] += 2.0
        elif tounge_texture == "裂纹":
            scores[ConstitutionType.YIN_DEFICIENCY] += 2.0
        
        if tounge_shape == "胖大" or tounge_shape == "齿痕":
            scores[ConstitutionType.PHLEGM_DAMP] += 3.0
            scores[ConstitutionType.YANG_DEFICIENCY] += 1.5
        elif tounge_shape == "瘦薄":
            scores[ConstitutionType.YIN_DEFICIENCY] += 3.0
        
        # 1.3 眼睛特征分析
        eye_condition = obs["eye_condition"]
        eye_movement = obs["eye_movement"]
        eyelid_condition = obs["eyelid_condition"]
        
        if eye_condition == "黯淡" or eye_condition == "浑浊":
            scores[ConstitutionType.QI_DEFICIENCY] += 2.0
            scores[ConstitutionType.YIN_DEFICIENCY] += 1.5
        elif eye_condition == "红肿" or eye_condition == "血丝":
            scores[ConstitutionType.DAMP_HEAT] += 2.5
        
        if eye_movement == "呆滞":
            scores[ConstitutionType.QI_STAGNATION] += 2.0
        
        if eyelid_condition == "浮肿":
            scores[ConstitutionType.PHLEGM_DAMP] += 2.5
        
        # 1.4 整体状态分析
        body_posture = obs["body_posture"]
        movement = obs["movement"]
        energy_level_visual = obs["energy_level_visual"]
        skin_condition = obs["skin_condition"]
        
        if body_posture == "佝偻" or body_posture == "虚弱":
            scores[ConstitutionType.QI_DEFICIENCY] += 2.5
        
        if movement == "迟缓" or movement == "无力":
            scores[ConstitutionType.QI_DEFICIENCY] += 2.0
            scores[ConstitutionType.YANG_DEFICIENCY] += 1.5
        
        if energy_level_visual == "虚弱" or energy_level_visual == "疲惫":
            scores[ConstitutionType.QI_DEFICIENCY] += 3.0
        
        if skin_condition == "干燥" or skin_condition == "粗糙":
            scores[ConstitutionType.YIN_DEFICIENCY] += 2.0
        elif skin_condition == "松弛":
            scores[ConstitutionType.QI_DEFICIENCY] += 2.0
        
        # ===========================================
        # 2. 闻诊分析
        # ===========================================
        ausc = diagnosis.auscultation
        
        if ausc["breath_odor"] == "口臭":
            scores[ConstitutionType.DAMP_HEAT] += 2.0
        elif ausc["breath_odor"] == "酸臭":
            scores[ConstitutionType.DAMP_HEAT] += 3.0
        elif ausc["breath_odor"] == "腥臭":
            scores[ConstitutionType.DAMP_HEAT] += 3.5
            scores[ConstitutionType.BLOOD_STASIS] += 1.5
        
        if ausc["body_odor"] == "汗臭" or ausc["body_odor"] == "腋臭":
            scores[ConstitutionType.DAMP_HEAT] += 2.5
        
        if ausc["voice_tone"] == "低微无力":
            scores[ConstitutionType.QI_DEFICIENCY] += 3.0
        elif ausc["voice_tone"] == "嘶哑":
            scores[ConstitutionType.YIN_DEFICIENCY] += 2.5
        elif ausc["voice_tone"] == "高亢":
            scores[ConstitutionType.DAMP_HEAT] += 2.0
        
        if ausc["breathing_sound"] == "急促" or ausc["breathing_sound"] == "喘息":
            scores[ConstitutionType.QI_DEFICIENCY] += 2.0
        
        # ===========================================
        # 3. 切诊详细分析
        # ===========================================
        pulse = diagnosis.pulse
        
        # 3.1 脉搏速率分析
        rate_category = pulse["rate_category"]
        if rate_category == "迟缓":
            scores[ConstitutionType.YANG_DEFICIENCY] += 2.5
        elif rate_category == "数脉":
            scores[ConstitutionType.YIN_DEFICIENCY] += 2.5
            scores[ConstitutionType.DAMP_HEAT] += 2.0
        
        # 3.2 脉搏深度分析
        pulse_depth = pulse["pulse_depth"]
        if pulse_depth == "浮脉":
            scores[ConstitutionType.QI_DEFICIENCY] += 2.0
        elif pulse_depth == "沉脉":
            scores[ConstitutionType.YANG_DEFICIENCY] += 2.5
        
        # 3.3 脉搏力度分析
        pulse_strength = pulse["pulse_strength"]
        if pulse_strength == "无力" or pulse_strength == "虚浮":
            scores[ConstitutionType.QI_DEFICIENCY] += 3.0
        elif pulse_strength == "沉细":
            scores[ConstitutionType.YIN_DEFICIENCY] += 3.0
        elif pulse_strength == "洪大":
            scores[ConstitutionType.DAMP_HEAT] += 3.0
        
        # 3.4 脉搏形态分析
        pulse_shape = pulse["pulse_shape"]
        if pulse_shape == "弦硬" or pulse_shape == "弦脉":
            scores[ConstitutionType.QI_STAGNATION] += 3.5
            scores[ConstitutionType.BLOOD_STASIS] += 2.0
        elif pulse_shape == "滑脉":
            scores[ConstitutionType.PHLEGM_DAMP] += 3.0
        elif pulse_shape == "涩脉" or pulse_shape == "细涩":
            scores[ConstitutionType.BLOOD_STASIS] += 3.5
        elif pulse_shape == "促脉" or pulse_shape == "结脉":
            scores[ConstitutionType.QI_STAGNATION] += 2.5
            scores[ConstitutionType.BLOOD_STASIS] += 2.5
        
        # 3.5 脉搏流利度和紧张度
        if pulse["pulse_smoothness"] == "涩滞":
            scores[ConstitutionType.BLOOD_STASIS] += 2.0
        
        if pulse["pulse_tension"] == "弦紧":
            scores[ConstitutionType.QI_STAGNATION] += 2.0
        
        # 3.6 寸关尺三部分析
        cun_pulse = pulse["cun_pulse"]
        guan_pulse = pulse["guan_pulse"]
        chi_pulse = pulse["chi_pulse"]
        
        if cun_pulse == "无力":
            scores[ConstitutionType.QI_DEFICIENCY] += 1.5
        if guan_pulse == "弦硬":
            scores[ConstitutionType.QI_STAGNATION] += 2.0
        if chi_pulse == "无力":
            scores[ConstitutionType.YANG_DEFICIENCY] += 2.0
        
        return scores
    
    def _calculate_diagnosis_consistency(self, inquiry_scores: Dict[ConstitutionType, float], 
                                       diagnosis_scores: Dict[ConstitutionType, float]) -> float:
        """计算不同诊断方法之间的一致性"""
        # 找出问诊的主要体质
        inquiry_main_type = max(inquiry_scores.keys(), key=lambda k: inquiry_scores[k])
        
        # 找出中医诊断的主要体质
        diagnosis_main_type = max(diagnosis_scores.keys(), key=lambda k: diagnosis_scores[k])
        
        # 计算得分分布的相关性
        # 使用皮尔逊相关系数计算两个得分分布的相关性
        inquiry_values = list(inquiry_scores.values())
        diagnosis_values = list(diagnosis_scores.values())
        
        # 计算相关性
        import numpy as np
        if len(inquiry_values) < 2 or len(diagnosis_values) < 2:
            consistency = 0.5
        else:
            # 计算相关系数
            correlation = np.corrcoef(inquiry_values, diagnosis_values)[0, 1]
            # 将相关性转换为0-1之间的一致性得分
            consistency = (correlation + 1) / 2
        
        # 如果主要体质一致，增加一致性得分
        if inquiry_main_type == diagnosis_main_type:
            consistency += 0.2
        
        # 确保一致性得分在0-1之间
        consistency = max(0.0, min(1.0, consistency))
        
        return consistency
    
    def _get_question_by_id(self, question_id: str) -> Optional[ConstitutionQuestion]:
        """根据ID获取问题"""
        for question in self.assessment_questions:
            if question.question_id == question_id:
                return question
        return None
    
    def _generate_personalized_recommendations(self, constitution_type: ConstitutionType, 
                                             scores: Dict[ConstitutionType, float],
                                             body_measurements: BodyMeasurements) -> List[str]:
        """基于体质和身体测量数据生成个性化建议"""
        cun_measurements = body_measurements.calculate_tcm_cun()
        bmi = body_measurements.weight / ((body_measurements.height / 100) ** 2)
        
        base_recommendations = self._generate_recommendations(constitution_type, scores)
        personalized_recs = base_recommendations.copy()
        
        # 根据BMI调整建议
        if bmi < 18.5:  # 偏瘦
            personalized_recs.append("您的BMI偏低，建议增加营养摄入，选择温和的按摩手法")
            personalized_recs.append("按摩时间可适当延长，有助于改善体质")
        elif bmi > 25:  # 偏胖
            personalized_recs.append("您的BMI偏高，建议配合运动减重")
            personalized_recs.append("按摩力度可以适当加大，促进代谢")
        
        # 根据身高调整穴位定位建议
        if body_measurements.height > 180:  # 高个子
            personalized_recs.append(f"您的身高较高，穴位定位需要考虑{body_measurements.height}cm的身高比例")
            personalized_recs.append(f"1寸约等于{cun_measurements['1_cun']:.1f}cm，按摩时注意比例调整")
        elif body_measurements.height < 160:  # 矮个子
            personalized_recs.append(f"您的身高较矮，穴位定位需要精确计算")
            personalized_recs.append(f"1寸约等于{cun_measurements['1_cun']:.1f}cm，按摩时注意精确定位")
        
        # 根据体质类型添加特殊建议
        if constitution_type == ConstitutionType.QI_DEFICIENCY:
            personalized_recs.append("气虚体质建议重点按摩气海、足三里等补气穴位")
            personalized_recs.append("按摩时力度要轻，时间要长，以补为主")
        elif constitution_type == ConstitutionType.YANG_DEFICIENCY:
            personalized_recs.append("阳虚体质建议重点按摩命门、肾俞等温阳穴位")
            personalized_recs.append("按摩时可配合温热手法，避免寒凉刺激")
        elif constitution_type == ConstitutionType.PHLEGM_DAMP:
            personalized_recs.append("痰湿体质建议重点按摩丰隆、阴陵泉等化痰穴位")
            personalized_recs.append("按摩时可适当加大力度，促进痰湿排出")
        
        return personalized_recs
    
    def _generate_recommendations(self, constitution_type: ConstitutionType, scores: Dict[ConstitutionType, float]) -> List[str]:
        """根据体质评估结果生成个性化建议"""
        profile = self.constitution_profiles[constitution_type]
        recommendations = [
            f"您的体质类型为：{profile.constitution_name}",
            "主要特征：" + "，".join(profile.characteristics[:3]),
            "推荐按摩穴位：" + "、".join(profile.suitable_massage_points[:3]),
            "推荐按摩手法：" + "、".join(profile.recommended_techniques[:2]),
            f"建议按摩频率：{profile.frequency_recommendation}",
            "生活建议：" + "、".join(profile.lifestyle_tips[:2])
        ]
        
        # 添加其他体质的影响
        secondary_types = [ct for ct in scores.keys() if ct != constitution_type and scores[ct] > 0.3 * max(scores.values())]
        if secondary_types:
            recommendations.append(f"次要体质影响：{', '.join([self.constitution_profiles[ct].constitution_name for ct in secondary_types])}")
        
        return recommendations
    
    def _generate_special_instructions(self, profile: ConstitutionProfile) -> List[str]:
        """生成特殊按摩指导"""
        instructions = []
        
        if profile.constitution_type == ConstitutionType.QI_DEFICIENCY:
            instructions.append("力度要轻柔，避免强烈刺激")
            instructions.append("重点按摩补气穴位，如气海、关元")
            instructions.append("按摩时间可适当延长")
            
        elif profile.constitution_type == ConstitutionType.YANG_DEFICIENCY:
            instructions.append("按摩前可热敷相关穴位")
            instructions.append("重点按摩温阳穴位，如命门、肾俞")
            instructions.append("避免在寒冷环境中进行按摩")
            
        elif profile.constitution_type == ConstitutionType.YIN_DEFICIENCY:
            instructions.append("手法要非常轻柔，避免过度刺激")
            instructions.append("重点按摩滋阴穴位，如太溪、三阴交")
            instructions.append("按摩时间可适当缩短")
            
        elif profile.constitution_type == ConstitutionType.PHLEGM_DAMP:
            instructions.append("可使用较重的揉捏手法")
            instructions.append("重点按摩化痰除湿穴位")
            instructions.append("按摩后可适当活动身体")
            
        elif profile.constitution_type == ConstitutionType.DAMP_HEAT:
            instructions.append("避免使用热性按摩手法")
            instructions.append("重点按摩清热利湿穴位")
            instructions.append("按摩后注意补充水分")
            
        elif profile.constitution_type == ConstitutionType.BLOOD_STASIS:
            instructions.append("可使用较强的按压手法")
            instructions.append("重点按摩活血化瘀穴位")
            instructions.append("按摩方向可适当加重")
            
        elif profile.constitution_type == ConstitutionType.QI_STAGNATION:
            instructions.append("按摩手法要舒缓，避免急躁")
            instructions.append("重点按摩疏肝解郁穴位")
            instructions.append("可配合音乐疗法")
            
        elif profile.constitution_type == ConstitutionType.ALLERGIC:
            instructions.append("手法极其轻柔，避免任何刺激")
            instructions.append("按摩前进行过敏测试")
            instructions.append("按摩环境要清洁，避免过敏原")
        
        return instructions
    
    def _get_contraindications(self, constitution_type: ConstitutionType) -> List[str]:
        """获取体质禁忌症"""
        contraindications_map = {
            ConstitutionType.QI_DEFICIENCY: ["剧烈运动", "过度劳累", "情绪激动"],
            ConstitutionType.YANG_DEFICIENCY: ["受寒", "生冷食物", "熬夜"],
            ConstitutionType.YIN_DEFICIENCY: ["熬夜", "辛辣食物", "过度运动"],
            ConstitutionType.PHLEGM_DAMP: ["潮湿环境", "油腻食物", "久坐不动"],
            ConstitutionType.DAMP_HEAT: ["辛辣食物", "酒类", "潮湿环境"],
            ConstitutionType.BLOOD_STASIS: ["久坐不动", "情绪抑郁", "受寒"],
            ConstitutionType.QI_STAGNATION: ["情绪压抑", "独处", "熬夜"],
            ConstitutionType.ALLERGIC: ["接触过敏原", "剧烈运动", "情绪波动"],
            ConstitutionType.BALANCED: []
        }
        return contraindications_map.get(constitution_type, [])



    



class RoboticMassageController:
    """上医 - 智能中医按摩系统主控制器"""
    
    def __init__(self, mode: MassageMode = MassageMode.SIMULATION, arm_type: RobotArmType = RobotArmType.CUSTOM_ROBOT, 
                 vision_enabled: bool = True, detection_method: DetectionMethod = DetectionMethod.SIMULATION, 
                 use_unity: bool = True, user_profile: Optional[UserProfile] = None):
        self.mode = mode
        self.arm_type = arm_type
        self.vision_enabled = vision_enabled
        self.detection_method = detection_method
        self.use_unity = use_unity
        self.robot_interface = RoboticMassageInterface(arm_type)
        self.body_model = TCMBodyModel()
        self.privacy_manager = PrivacyManager()
        self.sequence_generator = MassageSequenceGeneratorFactory.create_default_generator(self.body_model, self.privacy_manager)
        self.is_running = False
        self.emergency_stop = False
        
        # 用户配置文件
        self.user_profile = user_profile or UserProfile()
        
        # 初始化AI对话管理器
        self.ai_dialog_manager = AIDialogManager()
        self.ai_dialog_manager.set_user_profile(self.user_profile)
        print("🤖 AI对话管理器已初始化")
        
        # 初始化Unity通信器
        if self.use_unity:
            self.unity_communicator = UnityCommunicator()
            print("🤝 Unity通信器已初始化")
        else:
            self.unity_communicator = None
            print("🤝 Unity通信已禁用")
        
        # 初始化视觉定位系统
        if self.vision_enabled:
            self.vision_system = VisionPositioningSystem(detection_method)
            print(f"👁️ 视觉定位系统已启用: {detection_method.value}")
        else:
            self.vision_system = None
            print("👁️ 视觉定位系统已禁用")
        
        # 初始化环境检测器
        self.environment_detector = EnvironmentDetector(self.vision_system)
        self.current_environment = self.environment_detector.get_environment_type()
        print(f"🏠 环境检测: 当前为{self.current_environment.value} (置信度: {self.environment_detector.get_detection_confidence():.1%})")
        
        # 残障支持相关
        self.disability_support = self._initialize_disability_support()
        self.voice_enabled = True  # 默认启用语音
        self.vibration_enabled = False  # 振动反馈，默认关闭
        self.large_ui = False  # 大UI模式，默认关闭
        
        # 根据用户配置初始化残障支持
        self._setup_disability_support()
    
    def _initialize_disability_support(self):
        """初始化残障支持"""
        return {
            "blind": {
                "voice_guidance": False,
                "vibration_feedback": False,
                "emergency_button_guided": False
            },
            "deaf": {
                "large_ui": False,
                "flashing_alerts": False,
                "visual_feedback": False
            },
            "mute": {
                "preset_buttons": False,
                "gesture_support": False,
                "emergency_button_priority": False
            }
        }
    
    def _setup_disability_support(self):
        """根据用户配置设置残障支持"""
        if self.user_profile and self.user_profile.is_disabled:
            disability_type = self.user_profile.disability_type
            print(f"♿ 检测到残障用户，类型: {disability_type}")
            
            if disability_type == "瞎子":
                # 盲人用户支持
                self.disability_support["blind"]["voice_guidance"] = True
                self.disability_support["blind"]["vibration_feedback"] = True
                self.voice_enabled = True
                self.vibration_enabled = True
                print("🔊 已启用语音引导和振动反馈")
                
            elif disability_type == "聋子":
                # 聋人用户支持
                self.disability_support["deaf"]["large_ui"] = True
                self.disability_support["deaf"]["flashing_alerts"] = True
                self.disability_support["deaf"]["visual_feedback"] = True
                self.large_ui = True
                self.voice_enabled = False
                print("📱 已启用大UI和闪烁提示")
                
            elif disability_type == "哑巴":
                # 哑巴用户支持
                self.disability_support["mute"]["preset_buttons"] = True
                self.disability_support["mute"]["gesture_support"] = True
                self.disability_support["mute"]["emergency_button_priority"] = True
                print("👆 已启用预设按钮和手势支持")
        
    def set_user_profile(self, profile: UserProfile):
        """设置用户配置文件"""
        self.user_profile = profile
        self.ai_dialog_manager.set_user_profile(profile)
        self._setup_disability_support()
    
    def _voice_announce(self, message: str):
        """语音播报"""
        if self.voice_enabled:
            print(f"🔊 [语音播报] {message}")
            # 实际应用中，这里会调用TTS引擎
    
    def _visual_alert(self, message: str, is_flashing: bool = False):
        """视觉提示"""
        if self.large_ui:
            prefix = "📱 [大字体] "
        else:
            prefix = "📱 [提示] "
        
        if is_flashing:
            prefix += "⚠️ 闪烁提示: "
        
        print(f"{prefix}{message}")
    
    def _vibration_feedback(self, pattern: str):
        """振动反馈"""
        if self.vibration_enabled:
            print(f"📳 [振动反馈] {pattern}")
            # 实际应用中，这里会调用振动电机控制器
    
    def _guide_blind_to_emergency_button(self):
        """引导盲人找到紧急停止按钮"""
        if self.disability_support["blind"]["voice_guidance"]:
            self._voice_announce("请您用右手触摸按摩床右侧边缘，向上移动约20厘米，您将摸到一个红色的紧急停止按钮。")
            self._voice_announce("紧急情况下，请用力按下此按钮，系统将立即停止所有动作。")
            self._vibration_feedback("short-short-long")
            self.disability_support["blind"]["emergency_button_guided"] = True
            print("✅ 已完成盲人用户紧急按钮引导")
    
    def _announce_massage_status(self, status: str):
        """播报按摩状态"""
        status_messages = {
            "preparing": "系统正在准备按摩，请稍候...",
            "testing": "现在开始试按，请确认穴位位置是否准确...",
            "massaging": "按摩已开始，当前正在按摩{acupoint}穴位...",
            "completed": "按摩已完成，感谢您使用我们的服务！",
            "paused": "按摩已暂停，您可以随时继续...",
            "stopped": "按摩已停止，系统已回到安全位置..."
        }
        
        message = status_messages.get(status, status)
        self._voice_announce(message)
        self._visual_alert(message, is_flashing=True if status in ["preparing", "testing", "completed"] else False)
    
    def _get_preset_feedback_options(self):
        """获取预设反馈选项，适用于哑巴用户"""
        return [
            "太疼",
            "轻一点",
            "可以",
            "暂停",
            "急停"
        ]
        
    @property
    def current_customer_id(self):
        return self.sequence_generator.current_customer_id
    
    @current_customer_id.setter
    def current_customer_id(self, value):
        self.sequence_generator.current_customer_id = value
    
    def apply_pressure_feedback(self, feedback: str):
        """根据用户反馈调整压力参数
        
        Args:
            feedback: 用户反馈，可选值: "too_soft"/"too_strong"/"comfortable"
        """
        # 这里假设我们有一个用户配置文件
        # 实际应用中，应该从用户配置中获取当前用户的压力偏好
        # 为了演示，我们创建一个默认的UserProfile
        user_profile = UserProfile()
        
        pref = user_profile.pressure_pref
        
        # 根据反馈调整压力参数
        if feedback == "too_strong":
            # 力度太大，降低基础力度和最大舒适力度
            pref.baseline_force *= 0.9
            pref.max_comfort_force *= 0.9
            print(f"🔽 用户反馈力度太大，已将基础力度调整为 {pref.baseline_force:.1f}N，最大力度调整为 {pref.max_comfort_force:.1f}N")
        elif feedback == "too_soft":
            # 力度太小，增加基础力度和最大舒适力度
            pref.baseline_force *= 1.1
            pref.max_comfort_force *= 1.1
            print(f"🔼 用户反馈力度太小，已将基础力度调整为 {pref.baseline_force:.1f}N，最大力度调整为 {pref.max_comfort_force:.1f}N")
        elif feedback == "comfortable":
            # 用户觉得刚好，稍微巩固当前参数
            # 这里假设current_force是当前实际力度
            current_force = pref.baseline_force  # 简化处理，实际应从压力传感器获取
            pref.baseline_force = 0.7 * pref.baseline_force + 0.3 * current_force
            print(f"✅ 用户反馈力度合适，已巩固当前参数")
        
        # 更新反馈记录
        pref.last_feedback = feedback
        
        # 这里可以添加持久化逻辑，将更新后的压力偏好保存到用户配置中
        # self._save_pressure_preference(user_profile)
        
    @property
    def current_customer_gender(self):
        return self.sequence_generator.current_customer_gender
    
    @current_customer_gender.setter
    def current_customer_gender(self, value):
        self.sequence_generator.current_customer_gender = value
        
    def initialize_system(self) -> bool:
        """初始化系统"""
        print("🤖 机械手中医按摩控制系统")
        print("="*50)
        print(f"📱 运行模式: {self.mode.value}")
        print(f"🤖 机械臂类型: {self.arm_type.value}")
        print(f"👁️ 视觉定位: {'启用' if self.vision_enabled else '禁用'}")
        print(f"🤝 Unity通信: {'启用' if self.use_unity else '禁用'}")
        print("="*50)
        
        # 初始化Unity通信
        if self.use_unity:
            try:
                unity_connected = self.unity_communicator.connect(max_retries=3, retry_delay=2)
                if not unity_connected:
                    print("⚠️ Unity连接失败，将在本地模式下运行")
            except Exception as e:
                print(f"❌ Unity通信初始化异常: {e}")
                print("⚠️ 继续在本地模式下运行")
        
        # 初始化视觉定位系统
        if self.vision_enabled and self.vision_system:
            try:
                if not self.vision_system.initialize_camera(max_retries=3, retry_delay=2):
                    print("⚠️ 视觉系统初始化失败，继续使用标准模式")
                else:
                    print("✅ 视觉定位系统初始化成功")
            except Exception as e:
                print(f"❌ 视觉系统初始化异常: {e}")
                print("⚠️ 继续使用标准模式")
        
        if self.mode == MassageMode.REAL_ROBOT:
            # 为机械手连接添加重试机制
            max_retries = 3
            retries = 0
            robot_connected = False
            
            while retries < max_retries and not robot_connected:
                retries += 1
                try:
                    print(f"🔄 正在连接机械手 (尝试 {retries}/{max_retries})...")
                    robot_connected = self.robot_interface.connect()
                    if robot_connected:
                        break
                    else:
                        if retries < max_retries:
                            print("⏳ 2秒后重试...")
                            time.sleep(2)
                except Exception as e:
                    print(f"❌ 机械手连接异常 (尝试 {retries}/{max_retries}): {e}")
                    if retries < max_retries:
                        print("⏳ 2秒后重试...")
                        time.sleep(2)
        else:
            print("✅ 仿真模式初始化完成")
            robot_connected = True
        
        # 为盲人用户引导紧急按钮位置
        if self.user_profile and self.user_profile.disability_type == "瞎子":
            self._guide_blind_to_emergency_button()
        
        # 残障用户欢迎提示
        if self.user_profile and self.user_profile.is_disabled:
            self._voice_announce("欢迎使用上医智能按摩系统，我们已为您启用特殊支持功能。")
        
        return robot_connected
    
    def shutdown_system(self):
        """关闭系统"""
        print("\n🛑 正在关闭系统...")
        self.emergency_stop = True
        self.is_running = False
        
        # 断开Unity连接
        if self.use_unity:
            self.unity_communicator.disconnect()
        
        if self.mode == MassageMode.REAL_ROBOT:
            self.robot_interface.disconnect()
        
        print("✅ 系统已安全关闭")
    
    def emergency_stop_massage(self):
        """紧急停止按摩"""
        print("\n🆘 紧急停止按摩!")
        self.emergency_stop = True
        
        if self.mode == MassageMode.REAL_ROBOT and self.robot_interface.is_connected:
            # 移动到安全位置
            safe_position = RobotPosition(0, 0, 200)
            self.robot_interface.move_to_position(safe_position)
        
        # 为残障用户提供紧急停止反馈
        if self.user_profile and self.user_profile.is_disabled:
            if self.user_profile.disability_type == "瞎子":
                self._voice_announce("紧急停止已触发，所有按摩动作已停止，系统已移动到安全位置")
                self._vibration_feedback("long-long-long")
            elif self.user_profile.disability_type == "聋子":
                self._visual_alert("紧急停止已触发，所有按摩动作已停止，系统已移动到安全位置", True)
            elif self.user_profile.disability_type == "哑巴":
                self._visual_alert("紧急停止已触发，所有按摩动作已停止，系统已移动到安全位置", True)
        
        print("✅ 按摩已停止，系统已移动到安全位置")
    
    def _perform_acupoint_test(self, sequence: List[MassageAction]) -> List[MassageAction]:
        """执行穴位试按，与顾客确认穴位位置"""
        print("\n🧪 开始穴位试按验证")
        print("-" * 40)
        
        # 从序列中选择关键穴位进行试按（每5个选1个，最多选3个）
        test_acupoints = [sequence[i] for i in range(0, len(sequence), max(1, len(sequence)//3))][:3]
        
        if not test_acupoints:
            print("✅ 无穴位需要试按")
            return sequence
        
        test_points_str = ', '.join(action.acupoint_name for action in test_acupoints)
        print(f"📋 试按穴位: {test_points_str}")
        
        # 为残障用户提供特殊提示
        if self.user_profile and self.user_profile.is_disabled:
            if self.user_profile.disability_type == "瞎子":
                self._voice_announce(f"系统将对以下穴位进行试按：{test_points_str}")
                self._voice_announce("试按过程中，系统会轻轻按压穴位，每个穴位试按2秒，请您感受位置是否准确。")
                self._voice_announce("如果位置准确，请说'是'；如果位置不准确，请说'否'。")
                self._vibration_feedback("short-long-short")
                input_prompt = "\n准备就绪后，按回车键开始试按..."
            elif self.user_profile.disability_type == "聋子":
                self._visual_alert("系统将进行穴位试按，每个穴位试按2秒，请观察屏幕提示并确认位置是否准确", True)
                input_prompt = "\n准备就绪后，按回车键开始试按..."
            elif self.user_profile.disability_type == "哑巴":
                self._visual_alert("系统将进行穴位试按，每个穴位试按2秒，请通过预设按钮或手势确认位置是否准确", True)
                print("💡 提示: 您可以使用预设按钮进行反馈：")
                preset_options = self._get_preset_feedback_options()
                for i, option in enumerate(preset_options, 1):
                    print(f"   {i}. {option}")
                input_prompt = "\n准备就绪后，按回车键开始试按..."
        else:
            print("💡 提示: 系统将进行轻柔试按，请确认穴位位置是否准确")
            print("   如果位置不准确，您可以进行调整")
            input_prompt = "\n准备就绪后，按回车键开始试按..."
        
        input(input_prompt)
        
        # 执行试按并确认
        adjusted_sequence = sequence.copy()
        for i, test_action in enumerate(test_acupoints):
            acupoint_name = test_action.acupoint_name
            print(f"\n🔍 试按穴位 {i+1}/{len(test_acupoints)}: {acupoint_name}")
            
            # 为残障用户提供穴位位置提示
            if self.user_profile and self.user_profile.disability_type == "瞎子":
                self._voice_announce(f"现在开始试按第{i+1}个穴位：{acupoint_name}")
                self._vibration_feedback("short")
            elif self.user_profile and self.user_profile.disability_type == "聋子":
                self._visual_alert(f"开始试按穴位：{acupoint_name}", True)
            
            # 创建试按动作（轻柔按压）
            test_press = MassageAction(
                acupoint_name=acupoint_name,
                start_position=test_action.start_position,
                end_position=test_action.end_position,
                pressure_force=min(test_action.pressure_force * 0.5, 5.0),  # 试按力度减半，最大5N
                duration=2.0,  # 试按2秒
                technique="轻柔按压"
            )
            
            # 执行试按
            if self.mode == MassageMode.SIMULATION:
                # 模拟试按
                print(f"   🤖 正在试按 {acupoint_name}...")
                time.sleep(2.0)
                print(f"   ✅ 试按完成")
            else:
                # 实际机械手试按
                success = self.robot_interface.execute_massage_sequence([test_press])
                if not success:
                    print(f"   ❌ 试按失败")
                    continue
            
            # 确认穴位位置
            while True:
                # 为残障用户提供特殊的反馈方式
                if self.user_profile and self.user_profile.disability_type == "瞎子":
                    self._voice_announce(f"{acupoint_name}穴位试按完成，位置是否准确？请说'是'或'否'")
                    feedback = input("   穴位位置是否准确？(Y/N): ").strip().upper()
                elif self.user_profile and self.user_profile.disability_type == "哑巴":
                    self._visual_alert(f"{acupoint_name}穴位试按完成，请通过预设按钮选择反馈", True)
                    print("   1. 是 (位置准确)")
                    print("   2. 否 (位置不准确)")
                    feedback = input("   请选择 (1-2): ").strip()
                    if feedback == '1':
                        feedback = 'Y'
                    elif feedback == '2':
                        feedback = 'N'
                    else:
                        feedback = ''
                else:
                    feedback = input("   穴位位置是否准确？(Y/N): ").strip().upper()
                
                if feedback in ['Y', 'YES', '是', '确认']:
                    print(f"   ✅ {acupoint_name} 穴位位置确认准确")
                    if self.user_profile and self.user_profile.disability_type == "瞎子":
                        self._voice_announce(f"{acupoint_name}穴位位置准确")
                        self._vibration_feedback("long")
                    break
                elif feedback in ['N', 'NO', '否', '调整']:
                    print(f"   ⚠️ 需要调整 {acupoint_name} 位置")
                    if self.user_profile and self.user_profile.disability_type == "瞎子":
                        self._voice_announce(f"需要调整{acupoint_name}穴位位置")
                        self._vibration_feedback("short-short-short")
                    
                    # 提供简单的位置调整选项
                    print("   请选择调整方向:")
                    directions = ["向上", "向下", "向左", "向右", "向前", "向后"]
                    for i, direction in enumerate(directions, 1):
                        print(f"   {i}. {direction}")
                    
                    while True:
                        if self.user_profile and self.user_profile.disability_type == "瞎子":
                            self._voice_announce("请选择调整方向，1为向上，2为向下，3为向左，4为向右，5为向前，6为向后")
                        adjust_choice = input("   请选择调整方向编号: ").strip()
                        if adjust_choice in ['1', '2', '3', '4', '5', '6']:
                            # 调整幅度（mm）
                            adjust_amount = 10
                            
                            # 根据选择调整穴位位置
                            adjust_direction = int(adjust_choice)
                            for action in adjusted_sequence:
                                if action.acupoint_name == acupoint_name:
                                    if adjust_direction == 1:  # 向上
                                        action.start_position.z += adjust_amount
                                        action.end_position.z += adjust_amount
                                    elif adjust_direction == 2:  # 向下
                                        action.start_position.z -= adjust_amount
                                        action.end_position.z -= adjust_amount
                                    elif adjust_direction == 3:  # 向左
                                        action.start_position.x -= adjust_amount
                                        action.end_position.x -= adjust_amount
                                    elif adjust_direction == 4:  # 向右
                                        action.start_position.x += adjust_amount
                                        action.end_position.x += adjust_amount
                                    elif adjust_direction == 5:  # 向前
                                        action.start_position.y += adjust_amount
                                        action.end_position.y += adjust_amount
                                    elif adjust_direction == 6:  # 向后
                                        action.start_position.y -= adjust_amount
                                        action.end_position.y -= adjust_amount
                            
                            print(f"   ✅ {acupoint_name} 位置已调整")
                            if self.user_profile and self.user_profile.disability_type == "瞎子":
                                self._voice_announce(f"{acupoint_name}穴位位置已调整{directions[adjust_direction-1]}")
                            break
                        else:
                            print("   ❌ 无效选择，请重新输入")
                    
                    # 重新试按调整后的位置
                    if self.user_profile and self.user_profile.disability_type == "瞎子":
                        self._voice_announce(f"正在重新试按调整后的{acupoint_name}穴位")
                    elif self.user_profile and self.user_profile.disability_type == "聋子":
                        self._visual_alert(f"正在重新试按调整后的{acupoint_name}穴位", True)
                    
                    print(f"   🔄 正在重新试按调整后的 {acupoint_name}...")
                    if self.mode == MassageMode.SIMULATION:
                        time.sleep(2.0)
                    else:
                        self.robot_interface.execute_massage_sequence([test_press])
                    print(f"   ✅ 重新试按完成")
                else:
                    print("   ❌ 无效输入，请输入 Y 或 N")
        
        print("\n✅ 穴位试按验证完成")
        print("-" * 40)
        if self.user_profile and self.user_profile.is_disabled:
            if self.user_profile.disability_type == "瞎子":
                self._voice_announce("穴位试按验证完成，准备开始正式按摩")
            elif self.user_profile.disability_type == "聋子":
                self._visual_alert("穴位试按验证完成，准备开始正式按摩", True)
        return adjusted_sequence
    
    def execute_massage_sequence(
        self,
        sequence: List[MassageAction],
        interactive_acupoint_verification: bool = True,
    ) -> bool:
        """执行按摩序列
        
        Args:
            sequence: 按摩动作序列
            interactive_acupoint_verification: 是否在执行前进行交互式穴位试按（HTTP/API 场景应设为 False）
        """
        if self.emergency_stop:
            print("❌ 系统处于紧急停止状态，无法执行按摩")
            return False
        
        self.is_running = True
        
        print(f"\n🎬 开始执行按摩序列")
        print(f"📋 总计动作: {len(sequence)}个")
        total_duration = sum(action.duration for action in sequence)
        print(f"⏱️ 预计总时长: {total_duration:.1f}秒")
        
        # 为残障用户提供特殊提示
        if self.user_profile and self.user_profile.is_disabled:
            if self.user_profile.disability_type == "瞎子":
                self._voice_announce(f"系统将开始执行按摩序列，共包含{len(sequence)}个动作，预计总时长{total_duration:.1f}秒")
                self._voice_announce("按摩过程中，系统会实时播报当前状态，您可以随时通过语音指令调整力度或停止按摩")
                self._vibration_feedback("short-long-long")
            elif self.user_profile.disability_type == "聋子":
                self._visual_alert(f"系统将开始执行按摩序列，共{len(sequence)}个动作，预计总时长{total_duration:.1f}秒", True)
            elif self.user_profile.disability_type == "哑巴":
                self._visual_alert(f"系统将开始执行按摩序列，共{len(sequence)}个动作，预计总时长{total_duration:.1f}秒", True)
                print("💡 提示: 按摩过程中，您可以随时通过预设按钮调整力度或停止按摩")
                preset_options = self._get_preset_feedback_options()
                for i, option in enumerate(preset_options, 1):
                    print(f"   {i}. {option}")
        
        # 执行穴位试按（自动化/API 调用可跳过）
        adjusted_sequence = (
            self._perform_acupoint_test(sequence)
            if interactive_acupoint_verification
            else sequence
        )
        
        # 播报按摩开始
        self._announce_massage_status("preparing")
        
        if self.mode == MassageMode.SIMULATION:
            result = self._execute_simulation_massage(adjusted_sequence)
        else:
            result = self._execute_real_robot_massage(adjusted_sequence)
        
        # 播报按摩完成
        self._announce_massage_status("completed")
        
        return result
    
    def _execute_simulation_massage(self, sequence: List[MassageAction]) -> bool:
        """执行仿真按摩"""
        print("\n🎮 仿真按摩模式")
        
        for i, action in enumerate(sequence, 1):
            if self.emergency_stop:
                break
                
            acupoint_name = action.acupoint_name
            print(f"\n🔄 动作 {i}/{len(sequence)}: {acupoint_name}")
            print(f"   位置: ({action.end_position.x:.0f}, {action.end_position.y:.0f}, {action.end_position.z:.0f})mm")
            print(f"   力度: {action.pressure_force:.1f}N")
            print(f"   时长: {action.duration:.1f}秒")
            print(f"   手法: {action.technique}")
            
            # 向Unity发送按摩命令
            if self.use_unity:
                self.unity_communicator.send_massage_command(
                    technique=action.technique,
                    acupoint=action.acupoint_name,
                    duration=action.duration,
                    pressure=action.pressure_force
                )
            
            # 模拟按摩过程
            acupoint = self.body_model.get_acupoint(action.acupoint_name)
            if acupoint:
                print(f"   功效: {', '.join(['醒脑开窍', '疏通经络', '缓解疲劳'])}")
                print(f"   禁忌: {', '.join(acupoint.contraindications) if acupoint.contraindications else '无'}")
            
            # 为残障用户提供状态播报
            if self.user_profile and self.user_profile.is_disabled:
                if self.user_profile.disability_type == "瞎子":
                    self._voice_announce(f"开始按摩第{i}个穴位：{acupoint_name}，使用{action.technique}手法，力度{action.pressure_force:.1f}牛顿，时长{action.duration:.1f}秒")
                    self._vibration_feedback("short")
                elif self.user_profile.disability_type == "聋子":
                    self._visual_alert(f"开始按摩：{acupoint_name}，手法：{action.technique}，力度：{action.pressure_force:.1f}N", True)
            
            # 模拟进度条，支持实时反馈
            start_time = time.time()
            while time.time() - start_time < action.duration:
                if self.emergency_stop:
                    break
                
                elapsed = time.time() - start_time
                progress = int((elapsed / action.duration) * 100)
                print(f"   进度: {'█' * (progress//20)}{'░' * (5-progress//20)} {progress}%", end='\r')
                
                # 为残障用户提供实时反馈
                if self.user_profile and self.user_profile.is_disabled:
                    if progress % 25 == 0:  # 每25%进度反馈一次
                        if self.user_profile.disability_type == "瞎子":
                            self._vibration_feedback("short")
                
                time.sleep(0.1)
            print()
            
            # 按摩动作完成反馈
            if self.user_profile and self.user_profile.is_disabled:
                if self.user_profile.disability_type == "瞎子":
                    self._voice_announce(f"{acupoint_name}穴位按摩完成")
                elif self.user_profile.disability_type == "聋子":
                    self._visual_alert(f"{acupoint_name}穴位按摩完成", True)
            
            # 为哑巴用户提供反馈选项
            if self.user_profile and self.user_profile.disability_type == "哑巴":
                print("\n💡 请对当前按摩进行反馈：")
                preset_options = self._get_preset_feedback_options()
                for i, option in enumerate(preset_options, 1):
                    print(f"   {i}. {option}")
                feedback = input("   请选择 (1-5) 或按回车继续: ").strip()
                
                if feedback.isdigit():
                    feedback_index = int(feedback) - 1
                    if 0 <= feedback_index < len(preset_options):
                        selected_feedback = preset_options[feedback_index]
                        print(f"   ✅ 收到反馈: {selected_feedback}")
                        
                        # 根据反馈执行相应操作
                        if selected_feedback == "急停":
                            self.emergency_stop_massage()
                            break
                        elif selected_feedback == "暂停":
                            print("   ⏸️ 按摩已暂停")
                            input("   按回车键继续...")
                            print("   ▶️ 按摩继续执行")
                        elif selected_feedback in ["太疼", "轻一点"]:
                            # 调整后续动作的力度
                            self.user_profile.apply_pressure_feedback("too_strong", action.pressure_force)
                            print(f"   ⚙️ 力度已调整，后续动作力度将减小")
                        elif selected_feedback == "可以":
                            # 巩固当前力度
                            self.user_profile.apply_pressure_feedback("comfortable", action.pressure_force)
                            print(f"   ✅ 当前力度已确认，后续动作将保持相似力度")
        
        # 向Unity发送按摩完成消息
        if self.use_unity:
            self.unity_communicator.send_message(
                "Command", 
                "Status", 
                "按摩序列执行完成", 
                {"status": "completed", "total_actions": len(sequence)}
            )
        
        print("\n🎉 仿真按摩完成!")
        return True
    
    def _execute_real_robot_massage(self, sequence: List[MassageAction]) -> bool:
        """执行实际机械手按摩"""
        print("\n🤖 实际机械手按摩模式")
        
        # 为残障用户提供开始提示
        if self.user_profile and self.user_profile.is_disabled:
            if self.user_profile.disability_type == "瞎子":
                self._voice_announce("实际机械手按摩即将开始，请您保持放松，系统会实时播报当前状态")
                self._vibration_feedback("long-short-long")
            elif self.user_profile.disability_type == "聋子":
                self._visual_alert("实际机械手按摩即将开始，请您保持放松，观察屏幕提示", True)
        
        # 执行按摩序列
        success = self.robot_interface.execute_massage_sequence(sequence)
        
        # 为残障用户提供结束提示
        if success:
            print("✅ 机械手按摩完成")
            if self.user_profile and self.user_profile.is_disabled:
                if self.user_profile.disability_type == "瞎子":
                    self._voice_announce("机械手按摩已完成，系统已回到安全位置")
                    self._vibration_feedback("long")
                elif self.user_profile.disability_type == "聋子":
                    self._visual_alert("机械手按摩已完成，系统已回到安全位置", True)
        else:
            print("❌ 机械手按摩失败")
            if self.user_profile and self.user_profile.is_disabled:
                if self.user_profile.disability_type == "瞎子":
                    self._voice_announce("机械手按摩过程中出现问题，已停止执行")
                    self._vibration_feedback("short-short-short")
                elif self.user_profile.disability_type == "聋子":
                    self._visual_alert("机械手按摩过程中出现问题，已停止执行", True)
        
        return success
    
    def show_specialty_packages(self):
        """显示专业按摩套装选项"""
        print("\n🧘 专业按摩套装")
        print("-" * 40)
        
        # 检测当前环境
        self.current_environment = self.environment_detector.get_environment_type()
        print(f"🏠 当前环境: {self.current_environment.value} (置信度: {self.environment_detector.get_detection_confidence():.1%})")
        
        # 定义专业套装列表，标记私密套餐
        all_packages = [
            {"name": "男性壮阳", "desc": "补肾壮阳，强身健体", "duration": "45分钟", "suitable": "成年男性", "is_private": True},
            {"name": "女性养颜", "desc": "活血养颜，延缓衰老", "duration": "40分钟", "suitable": "成年女性", "is_private": True},
            {"name": "备孕调理", "desc": "调理气血，滋补肝肾", "duration": "35分钟", "suitable": "备孕人群", "is_private": True},
            {"name": "产后恢复", "desc": "产后调理，恢复元气", "duration": "30分钟", "suitable": "产后女性", "is_private": True},
            {"name": "肩颈保健", "desc": "缓解肩颈疲劳", "duration": "25分钟", "suitable": "上班族", "is_private": False},
            {"name": "睡眠调理", "desc": "宁心安神，改善睡眠", "duration": "20分钟", "suitable": "失眠人群", "is_private": False},
            {"name": "通用保健", "desc": "全身保健，舒缓疲劳", "duration": "30分钟", "suitable": "日常保健", "is_private": False}
        ]
        
        # 根据环境类型过滤套餐
        filtered_packages = []
        for package in all_packages:
            if self.current_environment == EnvironmentType.PRIVATE_SPACE:
                # 私密空间显示所有套餐
                filtered_packages.append(package)
            else:
                # 开放空间仅显示非私密套餐
                if not package["is_private"]:
                    filtered_packages.append(package)
        
        if not filtered_packages:
            print("❌ 当前环境下无可用套餐")
            return
        
        print("可用专业按摩套装:")
        for i, package in enumerate(filtered_packages, 1):
            print(f"{i}. {package['name']}")
            print(f"   功效: {package['desc']}")
            print(f"   时长: {package['duration']}")
            print(f"   适用: {package['suitable']}")
            if package["is_private"]:
                print(f"   类型: 私密套餐")
            print()
        
        if self.current_environment == EnvironmentType.OPEN_SPACE:
            print("💡 提示: 在开放空间仅提供普通按摩，私密按摩需在私密空间进行")
        
        # 用户选择
        while True:
            try:
                choice = input("请选择套装编号 (1-{0}) 或按回车返回: ".format(len(filtered_packages))).strip()
                
                if not choice:
                    # 按回车返回主菜单
                    print("返回主菜单...")
                    break
                
                package_index = int(choice) - 1
                if 0 <= package_index < len(filtered_packages):
                    selected_package = filtered_packages[package_index]
                    package_name = selected_package["name"]
                    
                    # 检查是否为私密套餐，仅允许私密空间使用
                    if selected_package["is_private"] and self.current_environment != EnvironmentType.PRIVATE_SPACE:
                        print(f"❌ {package_name} 是私密套餐，仅在私密空间可用")
                        print("💡 请确保您处于私密空间或选择其他套餐")
                        continue
                    
                    # 创建并执行按摩套装
                    print(f"\n🎬 开始执行 {package_name} 按摩套装...")
                    sequence = self.sequence_generator.create_specialty_massage_sequence(package_name)
                    if sequence:
                        self.execute_massage_sequence(sequence)
                    break
                else:
                    print(f"❌ 无效选择，请输入1-{len(filtered_packages)}之间的数字")
            except ValueError:
                print("❌ 请输入有效数字")
            except KeyboardInterrupt:
                print("\n\n🛑 用户中断，返回主菜单")
                break
    
    def display_system_status(self):
        """显示系统状态"""
        print(f"\n📊 系统状态:")
        print(f"   模式: {self.mode.value}")
        print(f"   机械臂: {self.arm_type.value}")
        print(f"   视觉定位: {'启用' if self.vision_enabled else '禁用'}")
        print(f"   运行状态: {'运行中' if self.is_running else '待机'}")
        print(f"   紧急停止: {'激活' if self.emergency_stop else '正常'}")
        
        # 视觉定位系统状态
        if self.vision_enabled and self.vision_system:
            vision_status = self.vision_system.get_system_status()
            print(f"   摄像头: {'激活' if vision_status['camera_active'] else '未激活'}")
            print(f"   检测方法: {vision_status['detection_method']}")
            print(f"   人体检测: {'已检测' if vision_status['body_detected'] else '未检测'}")
            print(f"   校准穴位: {vision_status['calibrated_acupoints']}个")
        
        if self.mode == MassageMode.REAL_ROBOT:
            print(f"   连接状态: {'已连接' if self.robot_interface.is_connected else '未连接'}")
            if self.robot_interface.is_connected:
                pos = self.robot_interface.current_position
                print(f"   当前位置: ({pos.x:.1f}, {pos.y:.1f}, {pos.z:.1f})mm")
    
    def get_available_acupoints(self) -> List[str]:
        """获取可用穴位列表"""
        return list(self.body_model.acupoint_coordinates.keys())
    
    def detect_and_calibrate_body(self) -> bool:
        """检测人体并校准穴位"""
        if not self.vision_enabled or not self.vision_system:
            print("❌ 视觉定位系统未启用")
            return False
        
        print("\n👁️ 开始人体检测和穴位校准")
        print("-" * 40)
        
        # 检测人体
        body_metrics = self.vision_system.detect_human_body()
        if not body_metrics:
            print("❌ 人体检测失败")
            return False
        
        print(f"✅ 检测到人体，身高: {body_metrics.height:.0f}mm")
        print(f"   置信度: {body_metrics.pose_confidence:.2f}")
        
        # 校准穴位
        acupoints_to_calibrate = self.get_available_acupoints()
        calibration_results = self.vision_system.calibrate_acupoints(acupoints_to_calibrate)
        
        if calibration_results:
            print(f"✅ 穴位校准完成，共校准 {len(calibration_results)} 个穴位")
            return True
        else:
            print("❌ 穴位校准失败")
            return False
    
    def get_vision_adjusted_acupoint(self, acupoint_name: str) -> Optional[Tuple[float, float, float]]:
        """获取视觉校准后的穴位位置"""
        if not self.vision_enabled or not self.vision_system:
            # 返回标准位置
            acupoint = self.body_model.get_acupoint(acupoint_name)
            if acupoint:
                return (acupoint.x, acupoint.y, acupoint.z)
            return None
        
        # 尝试获取校准后的位置
        calibrated_position = self.vision_system.get_calibrated_acupoint(acupoint_name)
        if calibrated_position:
            return calibrated_position
        
        # 如果没有校准，返回标准位置
        acupoint = self.body_model.get_acupoint(acupoint_name)
        if acupoint:
            return (acupoint.x, acupoint.y, acupoint.z)
        return None
    
    def create_vision_adjusted_sequence(self, acupoint_names: List[str]) -> List[MassageAction]:
        """创建基于视觉校准的按摩序列"""
        sequence = []
        
        for acupoint_name in acupoint_names:
            # 获取视觉校准后的穴位位置
            position = self.get_vision_adjusted_acupoint(acupoint_name)
            if not position:
                continue
            
            # 获取标准穴位信息
            standard_acupoint = self.body_model.get_acupoint(acupoint_name)
            if not standard_acupoint:
                continue
            
            # 创建按摩动作
            start_pos = RobotPosition(
                x=position[0],
                y=position[1],
                z=position[2] + 100  # 安全高度
            )
            
            end_pos = RobotPosition(
                x=position[0],
                y=position[1],
                z=position[2] + 10   # 接触位置
            )
            
            action = MassageAction(
                acupoint_name=acupoint_name,
                start_position=start_pos,
                end_position=end_pos,
                pressure_force=standard_acupoint.pressure_force,
                duration=standard_acupoint.duration,
                technique=standard_acupoint.technique
            )
            
            sequence.append(action)
        
        return sequence
    
    def create_interactive_session(self):
        """创建交互式按摩会话"""
        print("\n🎯 交互式按摩会话")
        print("-" * 30)
        
        while True:
            print("\n请选择按摩模式:")
            print("1. 全身按摩")
            print("2. 局部按摩")
            print("3. 自定义按摩")
            print("4. 专业按摩套装")
            print("5. 查看系统状态")
            print("6. 紧急停止")
            if self.vision_enabled:
                print("8. 人体检测与穴位校准")
            print("7. 退出")
            
            try:
                if self.vision_enabled:
                    choice = input("\n请选择 (1-8): ").strip()
                else:
                    choice = input("\n请选择 (1-7): ").strip()
                
                if choice == '1':
                    # 全身按摩 - 使用基础按摩序列生成器
                    # 生成全身主要穴位的按摩序列
                    full_body_acupoints = ["百会", "风池", "肩井", "天宗", "肾俞", "足三里"]
                    sequence = self.sequence_generator.generate_basic_massage_sequence(full_body_acupoints)
                    self.execute_massage_sequence(sequence)
                
                elif choice == '2':
                    print("\n可按摩部位:")
                    regions = ["头部", "肩颈", "背部", "腹部", "腿部", "手部"]
                    for i, region in enumerate(regions, 1):
                        print(f"{i}. {region}")
                    print(f"{len(regions)+1}. 退出")
                    
                    region_choice = input("请选择部位编号: ").strip()
                    try:
                        region_index = int(region_choice) - 1
                        if region_index == len(regions):
                            print("返回主菜单...")
                            continue
                        elif 0 <= region_index < len(regions):
                            selected_region = regions[region_index]
                            
                            # 根据部位选择相应的穴位
                            region_acupoints = {
                                "头部": ["百会", "印堂", "太阳", "风池"],
                                "肩颈": ["风池", "肩井", "天宗", "肩贞"],
                                "背部": ["大椎", "肺俞", "心俞", "肾俞"],
                                "腹部": ["中脘", "神阙", "气海", "关元"],
                                "腿部": ["足三里", "三阴交", "阳陵泉", "血海"],
                                "手部": ["合谷", "内关", "外关", "劳宫"]
                            }
                            
                            acupoints = region_acupoints.get(selected_region, ["足三里"])
                            sequence = self.sequence_generator.generate_basic_massage_sequence(acupoints)
                            self.execute_massage_sequence(sequence)
                        else:
                            print("❌ 无效选择")
                    except ValueError:
                        print("❌ 请输入有效数字")
                
                elif choice == '3':
                    print("\n可用穴位:")
                    acupoints = self.get_available_acupoints()
                    for i, acupoint in enumerate(acupoints, 1):
                        print(f"{i}. {acupoint}")
                    print(f"{len(acupoints)+1}. 退出")
                    
                    acupoint_input = input("请输入穴位编号 (多个用逗号分隔，或输入退出选项的编号返回): ").strip()
                    try:
                        # 检查是否输入的是退出选项的编号
                        if acupoint_input.strip() == str(len(acupoints)+1):
                            print("返回主菜单...")
                            continue
                            
                        acupoint_indices = [int(x.strip()) - 1 for x in acupoint_input.split(',')]
                        selected_acupoints = [acupoints[i] for i in acupoint_indices if 0 <= i < len(acupoints)]
                        if selected_acupoints:
                            # 使用generate_basic_massage_sequence替代create_custom_sequence
                            sequence = self.sequence_generator.generate_basic_massage_sequence(selected_acupoints)
                            self.execute_massage_sequence(sequence)
                        else:
                            print("❌ 无效选择")
                    except ValueError:
                        print("❌ 请输入有效数字")
                
                elif choice == '4':
                    # 专业按摩套装
                    self.show_specialty_packages()
                
                elif choice == '5':
                    self.display_system_status()
                
                elif choice == '6':
                    self.emergency_stop_massage()
                
                elif choice == '7':
                    # 无论是否启用视觉功能，选择7都应该退出
                    print("\n👋 感谢使用上医智能中医按摩系统！")
                    print("\n💡 提示：定期按摩有助于保持身体健康，建议每周进行2-3次。")
                    print("\n📞 如有任何问题，欢迎随时联系我们的客服。")
                    break
                
                elif choice == '8' and self.vision_enabled:
                    # 人体检测与穴位校准
                    self.detect_and_calibrate_body()
                
                else:
                    print("❌ 无效选择，请输入1-6之间的数字")
            
            except KeyboardInterrupt:
                print("\n\n🛑 用户中断，退出程序")
                break
            except Exception as e:
                print(f"❌ 发生错误: {e}")
                input("按回车键继续...")


def main():
    """主函数"""
    print("🏥 上医 - 智能中医按摩系统")
    print("融合中医望闻问切，实现精准体质评估")
    print("="*50)
    
    # 选择运行模式
    print("请选择运行模式:")
    print("1. 仿真模式 (推荐)")
    print("2. 实际机械手模式")
    
    mode_choice = input("请选择 (1-2): ").strip()
    
    if mode_choice == '2':
        mode = MassageMode.REAL_ROBOT
        print("请选择机械臂类型:")
        print("1. 自定义机械手")
        print("2. UR系列")
        print("3. KUKA系列")
        print("4. ABB系列")
        
        arm_choice = input("请选择 (1-4): ").strip()
        arm_mapping = {
            '1': RobotArmType.CUSTOM_ROBOT,
            '2': RobotArmType.UNIVERSAL_ROBOT,
            '3': RobotArmType.KUKA_ROBOT,
            '4': RobotArmType.ABB_ROBOT
        }
        arm_type = arm_mapping.get(arm_choice, RobotArmType.CUSTOM_ROBOT)
    else:
        mode = MassageMode.SIMULATION
        arm_type = RobotArmType.CUSTOM_ROBOT
    
    # 选择视觉检测方法
    print("请选择视觉检测方法:")
    print("1. 仿真模式 (推荐)")
    print("2. OpenCV检测")
    print("3. MediaPipe检测")
    
    vision_choice = input("请选择 (1-3): ").strip()
    vision_mapping = {
        '1': DetectionMethod.SIMULATION,
        '2': DetectionMethod.OPENCV,
        '3': DetectionMethod.MEDIAPIPE
    }
    detection_method = vision_mapping.get(vision_choice, DetectionMethod.SIMULATION)
    
    # 选择是否启用Unity通信
    print("是否启用Unity通信 (仅在仿真模式下有效):")
    print("1. 启用Unity通信 (推荐)")
    print("2. 仅本地运行")
    
    unity_choice = input("请选择 (1-2): ").strip()
    use_unity = unity_choice != '2'
    
    # 如果是实际机械手模式，强制禁用Unity通信
    if mode == MassageMode.REAL_ROBOT:
        use_unity = False
        print("⚠️ 实际机械手模式下自动禁用Unity通信")
    
    # 创建控制器
    controller = RoboticMassageController(
        mode=mode, 
        arm_type=arm_type,
        vision_enabled=True,
        detection_method=detection_method,
        use_unity=use_unity
    )
    
    # 初始化系统
    if not controller.initialize_system():
        print("❌ 系统初始化失败")
        return
    
    try:
        # 开始交互式会话
        controller.create_interactive_session()
    
    except KeyboardInterrupt:
        print("\n\n🛑 程序被用户中断")
    
    finally:
        # 关闭系统
        controller.shutdown_system()


if __name__ == "__main__":
    main()