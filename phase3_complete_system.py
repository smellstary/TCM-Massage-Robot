#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医诊断按摩系统 - 第三阶段
移动端应用 + AI助手 + 硬件集成 + 多模态诊断
"""

import json
import time
import base64
import io
import threading
import queue
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime
import random

# ============================================================
# 第一部分：移动端应用支持（PWA）
# ============================================================

class PWAManager:
    """PWA（渐进式Web应用）管理器"""
    
    def __init__(self):
        self.service_worker_enabled = True
        self.offline_enabled = True
        self.push_enabled = False
    
    def generate_manifest(self) -> Dict:
        """生成PWA清单"""
        return {
            "name": "中医诊断按摩系统",
            "short_name": "中医按摩",
            "description": "基于AI的中医体质诊断与按摩推荐",
            "start_url": "/",
            "display": "standalone",
            "background_color": "#667eea",
            "theme_color": "#667eea",
            "orientation": "portrait",
            "icons": [
                {
                    "src": "/icon-192.png",
                    "sizes": "192x192",
                    "type": "image/png"
                },
                {
                    "src": "/icon-512.png",
                    "sizes": "512x512",
                    "type": "image/png"
                }
            ],
            "categories": ["health", "medical", "lifestyle"],
            "lang": "zh-CN"
        }
    
    def generate_service_worker(self) -> str:
        """生成Service Worker代码"""
        return """
const CACHE_NAME = 'tcm-massage-v1';
const urlsToCache = [
    '/',
    '/index.html',
    '/styles.css',
    '/app.js'
];

self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => cache.addAll(urlsToCache))
    );
});

self.addEventListener('fetch', event => {
    event.respondWith(
        caches.match(event.request)
            .then(response => {
                if (response) {
                    return response;
                }
                return fetch(event.request);
            })
    );
});

self.addEventListener('sync', event => {
    if (event.tag === 'sync-data') {
        event.waitUntil(syncData());
    }
});
"""
    
    def generate_offline_page(self) -> str:
        """生成离线页面"""
        return """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>离线 - 中医诊断按摩系统</title>
    <style>
        body {
            font-family: 'Microsoft YaHei', sans-serif;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            text-align: center;
            padding: 50px 20px;
        }
        .icon { font-size: 80px; margin-bottom: 30px; }
        h1 { margin-bottom: 20px; }
        p { opacity: 0.9; }
    </style>
</head>
<body>
    <div class="icon">📡</div>
    <h1>当前处于离线状态</h1>
    <p>请检查您的网络连接，稍后重试</p>
    <p style="margin-top: 30px;">已保存的数据仍可查看</p>
</body>
</html>
"""


# ============================================================
# 第二部分：AI对话助手
# ============================================================

class AIMessageType(Enum):
    """AI消息类型"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    DIAGNOSIS = "diagnosis"
    RECOMMENDATION = "recommendation"


@dataclass
class AIMessage:
    """AI消息"""
    type: AIMessageType
    content: str
    timestamp: datetime = None
    metadata: Dict = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.metadata is None:
            self.metadata = {}


class TCMAIAssistant:
    """中医AI对话助手"""
    
    def __init__(self):
        self.conversation_history: List[AIMessage] = []
        self.context_window = 10
        self.knowledge_base = self._load_knowledge_base()
        
        # 预设问答对
        self.qa_pairs = {
            "怕冷": {
                "answer": "怕冷通常与阳虚体质有关。建议多吃温热性食物如羊肉、生姜、桂圆，避免生冷饮食。可以进行温灸按摩，重点按摩背部督脉和肾经穴位。",
                "related_symptoms": ["手脚冰凉", "乏力", "腹泻"],
                "recommendations": {
                    "massage": ["温灸", "补法", "揉按"],
                    "acupoints": ["关元", "命门", "肾俞"],
                    "dietary": ["羊肉", "生姜", "桂圆", "红枣"]
                }
            },
            "失眠": {
                "answer": "失眠多与阴虚或气郁体质相关。建议睡前避免刺激性饮料，保持规律作息。可以按摩安神穴位如神门、百会等。",
                "related_symptoms": ["烦躁", "怕热", "情绪低落"],
                "recommendations": {
                    "massage": ["轻摩", "安神推拿"],
                    "acupoints": ["神门", "百会", "安眠"],
                    "dietary": ["酸枣仁", "百合", "莲子"]
                }
            },
            "肥胖": {
                "answer": "肥胖多与痰湿体质有关。建议控制饮食，加强运动，按摩重点在化痰祛湿。",
                "related_symptoms": ["痰多", "腹胀", "身体沉重"],
                "recommendations": {
                    "massage": ["泄法", "化痰推拿", "揉按"],
                    "acupoints": ["中脘", "天枢", "丰隆", "阴陵泉"],
                    "dietary": ["冬瓜", "薏米", "红豆", "荷叶"]
                }
            }
        }
        
        # 体质知识库
        self.constitution_knowledge = {
            "平和质": "阴阳气血调和的体质，养生宜阴阳平衡，饮食有节，起居有常。",
            "阳虚质": "阳气不足，畏寒怕冷，养生宜温补阳气，避寒保暖，多晒太阳。",
            "阴虚质": "阴液不足，口干咽燥，养生宜滋阴润燥，少食辛辣，保证睡眠。",
            "痰湿质": "痰湿内蕴，体型肥胖，养生宜化痰祛湿，饮食清淡，加强运动。",
            "湿热质": "湿热内蕴，面部油腻，养生宜清热利湿，饮食清淡，戒烟酒。",
            "气虚质": "元气不足，疲乏无力，养生宜益气健脾，避免劳累，适量运动。",
            "血瘀质": "血液瘀滞，面色晦暗，养生宜活血化瘀，适量运动，保持心情舒畅。",
            "气郁质": "气机郁滞，情志抑郁，养生宜疏肝理气，多社交，调畅情志。"
        }
    
    def _load_knowledge_base(self) -> Dict:
        """加载知识库"""
        return {
            "general_advice": "中医强调治未病，预防为主。建议根据自身体质特点，选择合适的养生方法。",
            "emergency_warning": "如果症状严重或持续，建议及时就医，本系统仅供参考。",
            "massage_safety": "按摩时力度适中，如有不适请立即停止。孕妇、体弱者需谨慎。",
            "dietary_note": "饮食调理应根据季节和个人体质灵活调整，特殊情况请咨询专业中医师。"
        }
    
    def chat(self, user_message: str, patient_id: str = None, 
             current_constitution: str = None) -> AIMessage:
        """对话接口"""
        # 添加用户消息
        user_msg = AIMessage(
            type=AIMessageType.USER,
            content=user_message,
            metadata={"patient_id": patient_id}
        )
        self.conversation_history.append(user_msg)
        
        # 生成AI响应
        response_content = self._generate_response(
            user_message,
            current_constitution
        )
        
        assistant_msg = AIMessage(
            type=AIMessageType.ASSISTANT,
            content=response_content,
            metadata={"patient_id": patient_id}
        )
        self.conversation_history.append(assistant_msg)
        
        # 保持上下文窗口
        if len(self.conversation_history) > self.context_window * 2:
            self.conversation_history = self.conversation_history[-self.context_window * 2:]
        
        return assistant_msg
    
    def _generate_response(self, user_message: str, 
                          current_constitution: str = None) -> str:
        """生成AI响应"""
        user_lower = user_message.lower()
        
        # 问候语
        if any(g in user_lower for g in ["你好", "hello", "hi", "您好"]):
            return "您好！我是中医诊断按摩系统的AI助手😊 我可以帮您：\n" \
                   "• 分析体质类型\n" \
                   "• 提供按摩建议\n" \
                   "• 回答养生问题\n" \
                   "• 给出饮食调理方案\n\n" \
                   "请告诉我您的症状或问题~"
        
        # 体质查询
        if "体质" in user_message:
            if current_constitution:
                knowledge = self.constitution_knowledge.get(
                    current_constitution,
                    "体质信息暂未获取"
                )
                return f"根据您的信息，您的体质是【{current_constitution}】：\n\n{knowledge}\n\n" \
                       f"想了解更多关于这种体质的调理方法吗？"
            else:
                return "您还没有进行体质诊断。\n" \
                       "请先描述您的症状，我可以帮您分析体质类型哦~"
        
        # 症状相关问答
        for symptom, qa_data in self.qa_pairs.items():
            if symptom in user_message:
                answer = qa_data["answer"]
                recs = qa_data["recommendations"]
                
                response = f"关于【{symptom}】的问题：\n\n{answer}\n\n"
                response += "💆 按摩建议：\n"
                response += f"• 手法：{', '.join(recs['massage'])}\n"
                response += f"• 穴位：{', '.join(recs['acupoints'])}\n\n"
                response += "🥗 饮食建议：\n"
                response += f"• {', '.join(recs['dietary'])}\n\n"
                response += "💡 小贴士：" + self.knowledge_base["massage_safety"]
                
                return response
        
        # 饮食建议
        if any(word in user_lower for word in ["饮食", "吃", "食物", "食谱"]):
            if current_constitution:
                recs = self._get_dietary_recommendations(current_constitution)
                return f"【{current_constitution}】的饮食建议：\n\n" \
                       f"✅ 宜食：{', '.join(recs['good'])}\n\n" \
                       f"❌ 忌食：{', '.join(recs['avoid'])}\n\n" \
                       f"💡 {self.knowledge_base['dietary_note']}"
            else:
                return "请先完成体质诊断，我可以给您更精准的饮食建议~"
        
        # 按摩问题
        if any(word in user_lower for word in ["按摩", "推拿", "穴位"]):
            if current_constitution:
                recs = self._get_massage_recommendations(current_constitution)
                return f"【{current_constitution}】的按摩建议：\n\n" \
                       f"💆 推荐手法：{', '.join(recs['techniques'])}\n\n" \
                       f"📍 重点穴位：{', '.join(recs['acupoints'])}\n\n" \
                       f"⏱️ 建议时长：{recs['duration']}\n\n" \
                       f"💡 {self.knowledge_base['massage_safety']}"
            else:
                return "请先告诉我您的症状或完成体质诊断，我可以给您个性化的按摩建议~"
        
        # 情绪问题
        if any(word in user_lower for word in ["焦虑", "抑郁", "心情", "压力大"]):
            return "情志调理对健康非常重要😊\n\n" \
                   "建议：\n" \
                   "• 听轻音乐放松\n" \
                   "• 进行深呼吸练习\n" \
                   "• 适当运动宣泄\n" \
                   "• 按摩太冲、膻中等穴位\n\n" \
                   "如果情绪问题持续，建议咨询心理专业人士。"
        
        # 通用建议
        return f"我理解您的问题。{self.knowledge_base['general_advice']}\n\n" \
               "您可以：\n" \
               "• 描述您的具体症状\n" \
               "• 询问关于某种体质的问题\n" \
               "• 了解饮食或按摩建议\n\n" \
               "请告诉我更多，我可以给您更有针对性的建议~"
    
    def _get_dietary_recommendations(self, constitution: str) -> Dict:
        """获取饮食建议"""
        dietary_map = {
            "平和质": {
                "good": ["五谷杂粮", "新鲜蔬果", "饮食有节"],
                "avoid": ["偏食", "暴饮暴食"]
            },
            "阳虚质": {
                "good": ["羊肉", "牛肉", "韭菜", "生姜", "桂圆", "红枣"],
                "avoid": ["生冷", "冰品", "寒凉食物"]
            },
            "阴虚质": {
                "good": ["银耳", "百合", "莲子", "梨", "鸭肉", "甲鱼"],
                "avoid": ["辛辣", "煎炸", "烟酒"]
            },
            "痰湿质": {
                "good": ["冬瓜", "薏米", "红豆", "荷叶", "白萝卜", "陈皮"],
                "avoid": ["甜食", "油腻", "生冷"]
            },
            "湿热质": {
                "good": ["苦瓜", "苦菊", "绿豆", "薏米", "莲子", "荷叶"],
                "avoid": ["辛辣", "煎炸", "烟酒", "甜食"]
            },
            "气虚质": {
                "good": ["黄芪", "党参", "山药", "大枣", "鸡肉", "牛肉"],
                "avoid": ["过度劳累", "生冷", "耗气食物"]
            },
            "血瘀质": {
                "good": ["山楂", "黑木耳", "洋葱", "红酒", "玫瑰花茶", "桃仁"],
                "avoid": ["寒凉", "油腻", "生冷"]
            },
            "气郁质": {
                "good": ["玫瑰花", "茉莉花", "橘皮", "香橼", "佛手", "韭菜"],
                "avoid": ["抑郁", "沉闷", "刺激食物"]
            }
        }
        return dietary_map.get(constitution, dietary_map["平和质"])
    
    def _get_massage_recommendations(self, constitution: str) -> Dict:
        """获取按摩建议"""
        massage_map = {
            "平和质": {
                "techniques": ["揉按", "推拿", "平补平泄"],
                "acupoints": ["足三里", "关元", "气海"],
                "duration": "30-45分钟/次"
            },
            "阳虚质": {
                "techniques": ["补法", "温灸", "揉按"],
                "acupoints": ["肾俞", "命门", "关元", "足三里"],
                "duration": "40-60分钟/次"
            },
            "阴虚质": {
                "techniques": ["轻摩", "滋阴揉按", "平补平泄"],
                "acupoints": ["太溪", "三阴交", "涌泉", "肾俞"],
                "duration": "30-45分钟/次"
            },
            "痰湿质": {
                "techniques": ["泄法", "化痰推拿", "揉按"],
                "acupoints": ["中脘", "天枢", "丰隆", "阴陵泉"],
                "duration": "45-60分钟/次"
            },
            "湿热质": {
                "techniques": ["泄法", "清热叩击", "轻揉"],
                "acupoints": ["肝俞", "胆俞", "曲池", "合谷"],
                "duration": "30-45分钟/次"
            },
            "气虚质": {
                "techniques": ["补法", "益气点按", "轻揉"],
                "acupoints": ["脾俞", "胃俞", "气海", "足三里"],
                "duration": "40-50分钟/次"
            },
            "血瘀质": {
                "techniques": ["泄法", "活血推拿", "揉按"],
                "acupoints": ["膈俞", "肝俞", "血海", "三阴交"],
                "duration": "45-60分钟/次"
            },
            "气郁质": {
                "techniques": ["疏肝理气", "揉按", "推拿"],
                "acupoints": ["太冲", "膻中", "肝俞", "期门"],
                "duration": "40-50分钟/次"
            }
        }
        return massage_map.get(constitution, massage_map["平和质"])
    
    def get_conversation_history(self) -> List[Dict]:
        """获取对话历史"""
        return [
            {
                "type": msg.type.value,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
                "metadata": msg.metadata
            }
            for msg in self.conversation_history
        ]
    
    def clear_history(self):
        """清除对话历史"""
        self.conversation_history = []


# ============================================================
# 第三部分：硬件设备集成
# ============================================================

class DeviceStatus(Enum):
    """设备状态"""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"
    RUNNING = "running"
    PAUSED = "paused"


@dataclass
class MassagerConfig:
    """按摩器配置"""
    device_id: str
    device_name: str
    pressure_range: Tuple[float, float] = (0.0, 1.0)
    speed_range: Tuple[int, int] = (1, 10)
    supported_techniques: List[str] = None
    
    def __post_init__(self):
        if self.supported_techniques is None:
            self.supported_techniques = [
                "按压", "揉捏", "推拿", "叩击", 
                "振动", "滚法", "温灸"
            ]


@dataclass
class MassageSession:
    """按摩会话"""
    session_id: str
    patient_id: str
    program_name: str
    start_time: datetime
    end_time: Optional[datetime]
    status: str
    acupoints: List[str]
    duration: int
    pressure: float
    completed_steps: int
    total_steps: int


class MassagerInterface:
    """按摩器硬件接口"""
    
    def __init__(self):
        self.connected_device: Optional[MassagerConfig] = None
        self.status = DeviceStatus.DISCONNECTED
        self.current_session: Optional[MassageSession] = None
        self.command_queue = queue.Queue()
        self.response_callbacks: Dict[str, callable] = {}
        self.monitoring_thread: Optional[threading.Thread] = None
        self.is_monitoring = False
        
        # 模拟设备列表
        self.available_devices = [
            MassagerConfig(
                device_id="MASSAGER_001",
                device_name="智能按摩椅 Pro",
                pressure_range=(0.0, 1.0),
                speed_range=(1, 10),
                supported_techniques=["按压", "揉捏", "推拿", "叩击", "振动", "温灸"]
            ),
            MassagerConfig(
                device_id="MASSAGER_002",
                device_name="便携式按摩仪 Mini",
                pressure_range=(0.0, 0.8),
                speed_range=(1, 5),
                supported_techniques=["按压", "振动", "温灸"]
            )
        ]
    
    def scan_devices(self) -> List[Dict]:
        """扫描可用设备"""
        # 模拟设备扫描
        devices = []
        for device in self.available_devices:
            devices.append({
                "device_id": device.device_id,
                "device_name": device.device_name,
                "status": "available",
                "supported_techniques": device.supported_techniques
            })
        return devices
    
    def connect(self, device_id: str) -> Dict:
        """连接设备"""
        try:
            self.status = DeviceStatus.CONNECTING
            
            # 模拟连接延迟
            time.sleep(0.5)
            
            # 查找设备
            device = None
            for d in self.available_devices:
                if d.device_id == device_id:
                    device = d
                    break
            
            if not device:
                self.status = DeviceStatus.ERROR
                return {
                    "success": False,
                    "error": "设备未找到"
                }
            
            # 连接成功
            self.connected_device = device
            self.status = DeviceStatus.CONNECTED
            
            return {
                "success": True,
                "device": {
                    "device_id": device.device_id,
                    "device_name": device.device_name,
                    "pressure_range": device.pressure_range,
                    "speed_range": device.speed_range,
                    "supported_techniques": device.supported_techniques
                }
            }
            
        except Exception as e:
            self.status = DeviceStatus.ERROR
            return {
                "success": False,
                "error": str(e)
            }
    
    def disconnect(self) -> Dict:
        """断开连接"""
        if self.current_session and self.status == DeviceStatus.RUNNING:
            self.stop()
        
        self.connected_device = None
        self.status = DeviceStatus.DISCONNECTED
        
        return {
            "success": True,
            "message": "设备已断开连接"
        }
    
    def start_massage(self, program: Dict, patient_id: str) -> Dict:
        """启动按摩程序"""
        if self.status != DeviceStatus.CONNECTED:
            return {
                "success": False,
                "error": "设备未连接"
            }
        
        try:
            # 创建按摩会话
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            self.current_session = MassageSession(
                session_id=session_id,
                patient_id=patient_id,
                program_name=program.get("name", "自定义按摩"),
                start_time=datetime.now(),
                end_time=None,
                status="running",
                acupoints=program.get("acupoints", []),
                duration=program.get("duration", 0),
                pressure=program.get("pressure", 0.5),
                completed_steps=0,
                total_steps=program.get("steps", 5)
            )
            
            self.status = DeviceStatus.RUNNING
            
            # 启动监控线程
            self._start_monitoring()
            
            return {
                "success": True,
                "session_id": session_id,
                "message": "按摩已开始"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def pause(self) -> Dict:
        """暂停按摩"""
        if self.status != DeviceStatus.RUNNING:
            return {
                "success": False,
                "error": "按摩未在运行"
            }
        
        self.status = DeviceStatus.PAUSED
        if self.current_session:
            self.current_session.status = "paused"
        
        return {
            "success": True,
            "message": "按摩已暂停"
        }
    
    def resume(self) -> Dict:
        """继续按摩"""
        if self.status != DeviceStatus.PAUSED:
            return {
                "success": False,
                "error": "按摩未暂停"
            }
        
        self.status = DeviceStatus.RUNNING
        if self.current_session:
            self.current_session.status = "running"
        
        return {
            "success": True,
            "message": "按摩已继续"
        }
    
    def stop(self) -> Dict:
        """停止按摩"""
        self._stop_monitoring()
        
        if self.current_session:
            self.current_session.end_time = datetime.now()
            self.current_session.status = "stopped"
        
        self.status = DeviceStatus.CONNECTED
        
        return {
            "success": True,
            "session": asdict(self.current_session) if self.current_session else None,
            "message": "按摩已停止"
        }
    
    def adjust_pressure(self, pressure: float) -> Dict:
        """调节压力"""
        if self.status == DeviceStatus.DISCONNECTED:
            return {
                "success": False,
                "error": "设备未连接"
            }
        
        if not self.connected_device:
            return {
                "success": False,
                "error": "设备未初始化"
            }
        
        # 限制范围
        min_p, max_p = self.connected_device.pressure_range
        pressure = max(min_p, min(max_p, pressure))
        
        if self.current_session:
            self.current_session.pressure = pressure
        
        return {
            "success": True,
            "pressure": pressure,
            "message": f"压力已调整为 {pressure:.1f}"
        }
    
    def get_device_status(self) -> Dict:
        """获取设备状态"""
        return {
            "status": self.status.value,
            "device": {
                "device_id": self.connected_device.device_id if self.connected_device else None,
                "device_name": self.connected_device.device_name if self.connected_device else None
            },
            "session": asdict(self.current_session) if self.current_session else None
        }
    
    def _start_monitoring(self):
        """启动监控"""
        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(target=self._monitor_loop)
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()
    
    def _stop_monitoring(self):
        """停止监控"""
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=1)
    
    def _monitor_loop(self):
        """监控循环"""
        while self.is_monitoring and self.status == DeviceStatus.RUNNING:
            if self.current_session:
                # 模拟步骤进度
                time.sleep(2)
                if self.current_session.completed_steps < self.current_session.total_steps:
                    self.current_session.completed_steps += 1
            else:
                break


# ============================================================
# 第四部分：多模态诊断系统
# ============================================================

class DiagnosisMode(Enum):
    """诊断模式"""
    SYMPTOM_ONLY = "symptom_only"
    TONGUE_ONLY = "tongue_only"
    FACE_ONLY = "face_only"
    MULTIMODAL = "multimodal"


@dataclass
class TongueDiagnosisResult:
    """舌诊结果"""
    tongue_color: str  # 淡白舌、红舌、紫舌等
    tongue_coating: str  # 薄白苔、黄腻苔等
    tongue_shape: str  # 胖大舌、齿痕舌等
    moisture: str  # 润苔、燥苔
    confidence: float
    description: str


@dataclass
class FaceDiagnosisResult:
    """面诊结果"""
    complexion: str  # 红润、苍白、晦暗等
    facial_features: Dict[str, float]  # 眼部、唇部等特征
    skin_condition: str  # 油腻、干燥等
    face_color_zones: Dict[str, str]  # 各区域颜色
    confidence: float
    description: str


@dataclass
class MultimodalDiagnosis:
    """多模态综合诊断"""
    symptom_result: Dict  # 症状诊断结果
    tongue_result: Optional[TongueDiagnosisResult]
    face_result: Optional[FaceDiagnosisResult]
    final_constitution: str
    confidence: float
    recommendations: Dict
    diagnosis_mode: DiagnosisMode


class MultimodalDiagnosisSystem:
    """多模态诊断系统"""
    
    def __init__(self):
        self.diagnosis_mode = DiagnosisMode.SYMPTOM_ONLY
        
        # 舌诊规则
        self.tongue_rules = {
            "淡白": {
                "color": "淡白舌",
                "indicates": ["阳虚", "血虚"],
                "description": "舌色淡白，常见于阳虚或血虚体质"
            },
            "红": {
                "color": "红舌",
                "indicates": ["阴虚", "热证"],
                "description": "舌色偏红，常见于阴虚或热证"
            },
            "紫": {
                "color": "紫舌",
                "indicates": ["血瘀", "寒凝"],
                "description": "舌色偏紫，常见于血瘀或寒凝体质"
            },
            "淡红": {
                "color": "淡红舌",
                "indicates": ["平和"],
                "description": "舌色淡红，常见于平和体质"
            }
        }
        
        self.coating_rules = {
            "薄白": {
                "coating": "薄白苔",
                "indicates": ["正常", "表证"],
                "description": "舌苔薄白，提示身体基本正常"
            },
            "黄": {
                "coating": "黄苔",
                "indicates": ["热证", "湿热"],
                "description": "舌苔发黄，提示热证或湿热"
            },
            "腻": {
                "coating": "腻苔",
                "indicates": ["痰湿", "湿浊"],
                "description": "舌苔厚腻，提示痰湿或湿浊"
            },
            "少": {
                "coating": "少苔",
                "indicates": ["阴虚", "胃阴不足"],
                "description": "舌苔少或无苔，提示阴虚"
            }
        }
        
        # 面诊规则
        self.face_rules = {
            "红润": {
                "complexion": "面色红润",
                "indicates": ["平和", "气血充足"],
                "description": "面色红润有光泽，提示体质较好"
            },
            "苍白": {
                "complexion": "面色苍白",
                "indicates": ["血虚", "阳虚"],
                "description": "面色苍白无华，提示血虚或阳虚"
            },
            "晦暗": {
                "complexion": "面色晦暗",
                "indicates": ["血瘀", "气滞"],
                "description": "面色晦暗无光，提示血瘀或气滞"
            },
            "潮红": {
                "complexion": "面色潮红",
                "indicates": ["阴虚", "热证"],
                "description": "面色潮红，提示阴虚或内热"
            }
        }
    
    def analyze_tongue(self, tongue_image_data: str = None, 
                      tongue_info: Dict = None) -> TongueDiagnosisResult:
        """舌诊分析"""
        # 模拟舌诊分析
        # 实际应用中，这里应该接入图像识别模型
        
        if tongue_info:
            tongue_color = tongue_info.get("color", "淡红")
            tongue_coating = tongue_info.get("coating", "薄白")
            tongue_shape = tongue_info.get("shape", "正常")
            moisture = tongue_info.get("moisture", "润")
        else:
            # 随机生成模拟结果
            colors = ["淡白", "红", "紫", "淡红"]
            coatings = ["薄白", "黄", "腻", "少"]
            tongue_color = random.choice(colors)
            tongue_coating = random.choice(coatings)
            tongue_shape = "正常"
            moisture = "润"
        
        # 查询规则
        color_rule = self.tongue_rules.get(tongue_color, self.tongue_rules["淡红"])
        coating_rule = self.coating_rules.get(tongue_coating, self.coating_rules["薄白"])
        
        # 综合判断
        indicates = list(set(color_rule["indicates"] + coating_rule["indicates"]))
        
        description = f"{color_rule['description']} {coating_rule['description']}"
        
        return TongueDiagnosisResult(
            tongue_color=color_rule["color"],
            tongue_coating=coating_rule["coating"],
            tongue_shape=tongue_shape,
            moisture=moisture,
            confidence=0.85,
            description=description
        )
    
    def analyze_face(self, face_image_data: str = None,
                   face_info: Dict = None) -> FaceDiagnosisResult:
        """面诊分析"""
        # 模拟面诊分析
        # 实际应用中，这里应该接入图像识别模型
        
        if face_info:
            complexion = face_info.get("complexion", "红润")
        else:
            complexions = ["红润", "苍白", "晦暗", "潮红"]
            complexion = random.choice(complexions)
        
        face_rule = self.face_rules.get(complexion, self.face_rules["红润"])
        
        return FaceDiagnosisResult(
            complexion=face_rule["complexion"],
            facial_features={
                "眼部": random.uniform(0.7, 1.0),
                "唇部": random.uniform(0.7, 1.0),
                "面色": random.uniform(0.7, 1.0)
            },
            skin_condition="正常" if complexion == "红润" else "需调理",
            face_color_zones={
                "额头": "正常",
                "面颊": face_rule["complexion"],
                "下巴": "正常"
            },
            confidence=0.80,
            description=face_rule["description"]
        )
    
    def comprehensive_diagnosis(
        self,
        symptoms: List[str] = None,
        tongue_info: Dict = None,
        face_info: Dict = None
    ) -> MultimodalDiagnosis:
        """综合诊断"""
        symptoms = symptoms or []
        
        # 症状诊断
        from phase2_ml_visualization import MLConstitutionClassifier
        ml_classifier = MLConstitutionClassifier()
        symptom_result = ml_classifier.predict_constitution(symptoms)
        
        # 舌诊和面诊
        tongue_result = None
        face_result = None
        
        if tongue_info:
            tongue_result = self.analyze_tongue(tongue_info=tongue_info)
            self.diagnosis_mode = DiagnosisMode.TONGUE_ONLY
        
        if face_info:
            face_result = self.analyze_face(face_info=face_info)
            self.diagnosis_mode = DiagnosisMode.FACE_ONLY
        
        if tongue_info and face_info:
            self.diagnosis_mode = DiagnosisMode.MULTIMODAL
        
        # 综合判断
        final_constitution = self._fuse_results(
            symptom_result,
            tongue_result,
            face_result
        )
        
        # 生成建议
        from phase2_ml_visualization import EnhancedMLDiagnosis
        ml_diagnosis = EnhancedMLDiagnosis()
        recommendations = ml_diagnosis.recommendations.get(
            final_constitution,
            ml_diagnosis.recommendations["平和质"]
        )
        
        # 计算置信度
        confidences = [symptom_result.get("confidence", 0.5)]
        if tongue_result:
            confidences.append(tongue_result.confidence)
        if face_result:
            confidences.append(face_result.confidence)
        
        final_confidence = sum(confidences) / len(confidences)
        
        return MultimodalDiagnosis(
            symptom_result=symptom_result,
            tongue_result=tongue_result,
            face_result=face_result,
            final_constitution=final_constitution,
            confidence=final_confidence,
            recommendations=recommendations,
            diagnosis_mode=self.diagnosis_mode
        )
    
    def _fuse_results(self, symptom_result: Dict,
                     tongue_result: Optional[TongueDiagnosisResult],
                     face_result: Optional[FaceDiagnosisResult]) -> str:
        """融合多模态结果"""
        # 简化的融合逻辑
        # 实际应用中应该使用更复杂的权重分配和融合算法
        
        symptom_constitution = symptom_result.get("primary_constitution", "平和质")
        
        if self.diagnosis_mode == DiagnosisMode.SYMPTOM_ONLY:
            return symptom_constitution
        
        # 考虑舌诊结果
        if tongue_result:
            tongue_indicates = []
            for color_key, color_rule in self.tongue_rules.items():
                if color_rule["color"] == tongue_result.tongue_color:
                    tongue_indicates.extend(color_rule["indicates"])
            for coating_key, coating_rule in self.coating_rules.items():
                if coating_rule["coating"] == tongue_result.tongue_coating:
                    tongue_indicates.extend(coating_rule["indicates"])
            
            # 体质映射
            constitution_map = {
                "阳虚": "阳虚质",
                "阴虚": "阴虚质",
                "血虚": "阴虚质",
                "血瘀": "血瘀质",
                "热证": "湿热质",
                "湿热": "湿热质",
                "痰湿": "痰湿质",
                "平和": "平和质"
            }
            
            for indicate in tongue_indicates:
                if indicate in constitution_map:
                    return constitution_map[indicate]
        
        # 考虑面诊结果
        if face_result:
            face_indicates = []
            for complexion_key, face_rule in self.face_rules.items():
                if face_rule["complexion"] == face_result.complexion:
                    face_indicates.extend(face_rule["indicates"])
            
            constitution_map = {
                "阳虚": "阳虚质",
                "阴虚": "阴虚质",
                "血虚": "阴虚质",
                "血瘀": "血瘀质",
                "气滞": "气郁质",
                "气血充足": "平和质",
                "热证": "湿热质",
                "平和": "平和质"
            }
            
            for indicate in face_indicates:
                if indicate in constitution_map:
                    return constitution_map[indicate]
        
        return symptom_constitution


# ============================================================
# 第五部分：第三阶段集成系统
# ============================================================

class Phase3IntegratedSystem:
    """第三阶段集成系统"""
    
    def __init__(self):
        # 各子系统
        self.pwa_manager = PWAManager()
        self.ai_assistant = TCMAIAssistant()
        self.massager_interface = MassagerInterface()
        self.multimodal_diagnosis = MultimodalDiagnosisSystem()
        
        # 移动端支持
        self.is_mobile = False
        self.device_info = {}
    
    def initialize(self, device_type: str = "desktop") -> Dict:
        """初始化系统"""
        self.is_mobile = device_type in ["mobile", "tablet"]
        
        return {
            "success": True,
            "version": "3.0.0",
            "features": {
                "pwa": True,
                "ai_assistant": True,
                "hardware_integration": True,
                "multimodal_diagnosis": True
            },
            "device_type": device_type,
            "is_mobile": self.is_mobile
        }
    
    def get_system_capabilities(self) -> Dict:
        """获取系统能力"""
        return {
            "version": "3.0.0",
            "modules": {
                "pwa": {
                    "enabled": True,
                    "offline_support": True,
                    "service_worker": True
                },
                "ai_assistant": {
                    "enabled": True,
                    "conversational": True,
                    "knowledge_base": len(self.ai_assistant.qa_pairs)
                },
                "hardware": {
                    "enabled": True,
                    "device_connected": self.massager_interface.status.value,
                    "supported_devices": len(self.massager_interface.available_devices)
                },
                "multimodal": {
                    "enabled": True,
                    "tongue_diagnosis": True,
                    "face_diagnosis": True,
                    "symptom_diagnosis": True
                }
            }
        }


# ============================================================
# 第六部分：演示程序
# ============================================================

def run_phase3_demo():
    """运行第三阶段演示"""
    print("=" * 70)
    print("    中医诊断按摩系统 - 第三阶段演示")
    print("    移动端 + AI助手 + 硬件集成 + 多模态诊断")
    print("=" * 70)
    
    # 初始化系统
    system = Phase3IntegratedSystem()
    result = system.initialize("mobile")
    
    print(f"\n✅ 系统初始化完成")
    print(f"   版本: {result['version']}")
    print(f"   设备类型: {result['device_type']}")
    print(f"   移动端: {'是' if result['is_mobile'] else '否'}")
    
    # 显示系统能力
    print("\n" + "=" * 70)
    print("系统能力:")
    print("=" * 70)
    
    capabilities = system.get_system_capabilities()
    for module, info in capabilities['modules'].items():
        print(f"\n📦 {module.upper()}:")
        if isinstance(info, dict):
            for key, value in info.items():
                status = "✅" if value else "❌"
                print(f"   {status} {key}: {value}")
    
    # 测试AI助手
    print("\n" + "=" * 70)
    print("测试1: AI对话助手")
    print("=" * 70)
    
    ai = system.ai_assistant
    
    print("\n👤 用户: 你好，我想了解一下怕冷怎么办")
    response = ai.chat("你好，我想了解一下怕冷怎么办", current_constitution="阳虚质")
    print(f"\n🤖 AI助手:\n{response.content}")
    
    print("\n" + "-" * 70)
    
    print("\n👤 用户: 我的体质适合吃什么？")
    response = ai.chat("我的体质适合吃什么？", current_constitution="阳虚质")
    print(f"\n🤖 AI助手:\n{response.content}")
    
    # 测试硬件集成
    print("\n" + "=" * 70)
    print("测试2: 硬件设备集成")
    print("=" * 70)
    
    massager = system.massager_interface
    
    # 扫描设备
    print("\n📡 扫描可用设备...")
    devices = massager.scan_devices()
    for device in devices:
        print(f"   • {device['device_name']} ({device['device_id']})")
    
    # 连接设备
    print(f"\n🔌 连接设备: {devices[0]['device_name']}...")
    connect_result = massager.connect(devices[0]['device_id'])
    print(f"   结果: {'成功' if connect_result['success'] else '失败'}")
    
    if connect_result['success']:
        # 启动按摩
        print("\n💆 启动按摩程序...")
        massage_program = {
            "name": "温阳补气按摩",
            "duration": 1200,
            "steps": 5,
            "acupoints": ["关元", "命门", "肾俞"],
            "pressure": 0.6
        }
        start_result = massager.start_massage(massage_program, "demo_user")
        print(f"   会话ID: {start_result.get('session_id')}")
        
        # 获取状态
        print("\n📊 设备状态:")
        status = massager.get_device_status()
        print(f"   状态: {status['status']}")
        if status['session']:
            print(f"   进度: {status['session']['completed_steps']}/{status['session']['total_steps']}")
        
        # 调节压力
        print("\n⚙️ 调节按摩压力...")
        adjust_result = massager.adjust_pressure(0.8)
        print(f"   {adjust_result.get('message')}")
        
        # 停止
        print("\n🛑 停止按摩...")
        stop_result = massager.stop()
        print(f"   状态: {stop_result['message']}")
        
        # 断开
        print("\n🔌 断开设备连接...")
        disconnect_result = massager.disconnect()
        print(f"   状态: {disconnect_result['message']}")
    
    # 测试多模态诊断
    print("\n" + "=" * 70)
    print("测试3: 多模态诊断系统")
    print("=" * 70)
    
    multimodal = system.multimodal_diagnosis
    
    # 纯症状诊断
    print("\n📝 症状诊断...")
    result = multimodal.comprehensive_diagnosis(
        symptoms=["怕冷", "乏力", "手脚冰凉"]
    )
    print(f"   体质: {result.final_constitution}")
    print(f"   置信度: {result.confidence:.2%}")
    print(f"   模式: {result.diagnosis_mode.value}")
    
    # 舌诊+症状诊断
    print("\n👅 舌诊+症状诊断...")
    result = multimodal.comprehensive_diagnosis(
        symptoms=["怕冷", "乏力"],
        tongue_info={"color": "淡白", "coating": "薄白"}
    )
    print(f"   体质: {result.final_constitution}")
    print(f"   舌色: {result.tongue_result.tongue_color if result.tongue_result else 'N/A'}")
    print(f"   舌苔: {result.tongue_result.tongue_coating if result.tongue_result else 'N/A'}")
    
    # 完整多模态诊断
    print("\n🩺 完整多模态诊断...")
    result = multimodal.comprehensive_diagnosis(
        symptoms=["怕冷", "乏力", "失眠"],
        tongue_info={"color": "淡白", "coating": "薄白"},
        face_info={"complexion": "苍白"}
    )
    print(f"   最终体质: {result.final_constitution}")
    print(f"   总置信度: {result.confidence:.2%}")
    print(f"   诊断模式: {result.diagnosis_mode.value}")
    print(f"\n   💆 按摩建议: {', '.join(result.recommendations.get('massage_techniques', []))}")
    print(f"   🥗 饮食建议: {', '.join(result.recommendations.get('dietary', [])[:3])}")
    
    # 测试PWA
    print("\n" + "=" * 70)
    print("测试4: PWA支持")
    print("=" * 70)
    
    pwa = system.pwa_manager
    manifest = pwa.generate_manifest()
    
    print("\n📱 PWA清单:")
    for key, value in manifest.items():
        print(f"   • {key}: {value}")
    
    print("\n✅ Service Worker: 已生成")
    print("✅ 离线页面: 已生成")
    
    print("\n" + "=" * 70)
    print("✅ 第三阶段演示完成!")
    print("=" * 70)


if __name__ == "__main__":
    run_phase3_demo()
