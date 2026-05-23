#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音指导模块
Voice Guidance Module

为按摩学习系统提供语音提示和指导功能
"""

import time
import json
import os
import re
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum


class VoiceGender(Enum):
    """语音性别"""
    MALE = "male"
    FEMALE = "female"
    CHILD = "child"


class VoiceSpeed(Enum):
    """语音速度"""
    SLOW = 0.8
    NORMAL = 1.0
    FAST = 1.2


@dataclass
class VoiceProfile:
    """用户语音配置"""
    gender: VoiceGender = VoiceGender.FEMALE
    speed: VoiceSpeed = VoiceSpeed.NORMAL
    volume: float = 0.8  # 0.0-1.0
    language: str = "zh-CN"
    enable_prompts: bool = True
    enable_encouragement: bool = True
    enable_warnings: bool = True


@dataclass
class PoseAdjustmentStep:
    """姿势调整步骤"""
    step_number: int
    instruction: str
    audio_text: str
    duration: float
    expected_result: str
    verification_check: str


class VoicePressureControlSystem:
    """语音压力控制系统"""
    
    def __init__(self, voice_profile: Optional[VoiceProfile] = None):
        self.voice_profile = voice_profile or VoiceProfile()
        self.current_session = None
        self.audio_available = self._check_audio_availability()
        
        # 姿势调整指导模板
        self.pose_guidance_templates = self._load_pose_guidance_templates()
        
        # 压力控制相关
        self.pressure_system = None
        self.current_pressure_level = 2  # 当前压力等级 1-6
        self.pressure_voice_commands = self._load_pressure_voice_commands()
        
        # 鼓励用语库
        self.encouragement_phrases = [
            "很好！继续保持这个姿势。",
            "姿势调整得很正确！",
            "您的动作很标准！",
            "太棒了！继续加油！",
            "姿势很稳定，继续保持！",
            "做得非常好，请继续保持！",
            "您的姿势调整很成功！",
            "优秀！这个姿势很适合按摩。"
        ]
        
        # 警告用语库
        self.warning_phrases = [
            "请注意，姿势需要调整。",
            "建议重新调整到正确位置。",
            "请检查姿势是否舒适。",
            "需要稍微调整一下姿势。",
            "请保持正确的按摩姿势。",
            "建议停止当前动作，重新调整。"
        ]
        
        # 个性化记忆
        self.user_preferences = self._load_user_preferences()
        
    def _check_audio_availability(self) -> bool:
        """检查音频系统可用性"""
        try:
            # 尝试导入pyttsx3进行语音合成
            import pyttsx3
            return True
        except ImportError:
            print("⚠️ 语音库未安装，使用文字提示模式")
            return False
    
    def _load_pose_guidance_templates(self) -> Dict[str, List[PoseAdjustmentStep]]:
        """加载姿势调整指导模板"""
        return {
            "坐姿挺直": [
                PoseAdjustmentStep(
                    step_number=1,
                    instruction="请坐在椅子前部，双脚平放在地面上",
                    audio_text="请坐在椅子前部，双脚平放在地面上，保持背部挺直",
                    duration=5.0,
                    expected_result="双脚着地，背部挺直",
                    verification_check="双脚是否平放地面？背部是否挺直？"
                ),
                PoseAdjustmentStep(
                    step_number=2,
                    instruction="调整肩膀位置，自然下垂，不要耸肩",
                    audio_text="现在调整肩膀位置，让它们自然下垂，避免耸肩",
                    duration=3.0,
                    expected_result="肩膀自然下垂",
                    verification_check="肩膀是否自然放松？"
                ),
                PoseAdjustmentStep(
                    step_number=3,
                    instruction="调整头部位置，下巴微收，眼睛平视前方",
                    audio_text="最后调整头部，下巴微微收起，眼睛平视前方",
                    duration=3.0,
                    expected_result="头部位置正确",
                    verification_check="头部是否保持在中立位置？"
                )
            ],
            "俯卧位": [
                PoseAdjustmentStep(
                    step_number=1,
                    instruction="请面向下躺趴在按摩床上，面部朝下",
                    audio_text="请面向下躺趴在按摩床上，面部朝下，胸部不接触床面",
                    duration=5.0,
                    expected_result="俯卧姿势正确",
                    verification_check="是否感觉舒适？呼吸是否顺畅？"
                ),
                PoseAdjustmentStep(
                    step_number=2,
                    instruction="调整手臂位置，置于身体两侧或头顶上方",
                    audio_text="调整手臂位置，可以放在身体两侧或头顶上方",
                    duration=3.0,
                    expected_result="手臂位置舒适",
                    verification_check="手臂是否感觉放松？"
                ),
                PoseAdjustmentStep(
                    step_number=3,
                    instruction="调整腿部位置，双腿自然伸直或微微分开",
                    audio_text="调整腿部位置，双腿自然伸直，或者微微分开增加舒适度",
                    duration=3.0,
                    expected_result="腿部姿势舒适",
                    verification_check="腿部是否感觉放松？"
                )
            ],
            "仰卧位": [
                PoseAdjustmentStep(
                    step_number=1,
                    instruction="请面朝上平躺在按摩床上，头部有支撑",
                    audio_text="请面朝上平躺在按摩床上，确保头部有适当的支撑",
                    duration=5.0,
                    expected_result="仰卧姿势正确",
                    verification_check="头部是否舒适？背部是否贴床？"
                ),
                PoseAdjustmentStep(
                    step_number=2,
                    instruction="调整手臂位置，置于身体两侧或胸前交叉",
                    audio_text="调整手臂位置，可以放在身体两侧或胸前交叉",
                    duration=3.0,
                    expected_result="手臂位置舒适",
                    verification_check="手臂是否放松？"
                ),
                PoseAdjustmentStep(
                    step_number=3,
                    instruction="调整腿部位置，双腿自然伸直或微微弯曲",
                    audio_text="调整腿部位置，双腿自然伸直，或者微微弯曲增加舒适度",
                    duration=3.0,
                    expected_result="腿部姿势舒适",
                    verification_check="腿部是否放松？"
                )
            ]
        }
    
    def _load_user_preferences(self) -> Dict:
        """加载用户偏好设置"""
        try:
            if os.path.exists("user_voice_preferences.json"):
                with open("user_voice_preferences.json", "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception as e:
            print(f"加载用户偏好失败: {e}")
        return {
            "preferred_poses": [],
            "favorite_encouragements": [],
            "warning_sensitivity": "normal",  # low, normal, high
            "session_history": []
        }
    
    def _save_user_preferences(self):
        """保存用户偏好设置"""
        try:
            with open("user_voice_preferences.json", "w", encoding="utf-8") as f:
                json.dump(self.user_preferences, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存用户偏好失败: {e}")
    
    def speak(self, text: str, priority: str = "normal") -> bool:
        """语音播放功能"""
        if not self.voice_profile.enable_prompts:
            print(f"🔊 [静音模式] {text}")
            return False
        
        print(f"🔊 语音提示: {text}")
        
        if not self.audio_available:
            print("💡 建议安装语音库以获得完整体验: pip install pyttsx3")
            return False
        
        try:
            import pyttsx3
            engine = pyttsx3.init()
            
            # 设置语音参数
            voices = engine.getProperty('voices')
            if self.voice_profile.gender == VoiceGender.FEMALE:
                # 选择女声
                for voice in voices:
                    if 'female' in voice.name.lower() or 'woman' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
            elif self.voice_profile.gender == VoiceGender.MALE:
                # 选择男声
                for voice in voices:
                    if 'male' in voice.name.lower() or 'man' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
            
            # 设置语速和音量
            engine.setProperty('rate', int(150 * self.voice_profile.speed.value))
            engine.setProperty('volume', self.voice_profile.volume)
            
            # 播放语音
            engine.say(text)
            engine.runAndWait()
            return True
            
        except Exception as e:
            print(f"语音播放失败: {e}")
            return False
    
    def guide_pose_adjustment(self, pose_name: str) -> bool:
        """姿势调整语音指导"""
        if pose_name not in self.pose_guidance_templates:
            print(f"❌ 未找到姿势 '{pose_name}' 的指导模板")
            return False
        
        print(f"\n🎯 开始姿势调整指导: {pose_name}")
        print("=" * 50)
        
        steps = self.pose_guidance_templates[pose_name]
        success_steps = 0
        
        for step in steps:
            print(f"\n📋 步骤 {step.step_number}: {step.instruction}")
            
            # 语音指导
            self.speak(step.audio_text, "high")
            
            # 等待用户调整
            print(f"⏱️ 请在 {step.duration} 秒内完成调整...")
            time.sleep(step.duration)
            
            # 验证调整结果
            print(f"🔍 验证检查: {step.verification_check}")
            self.speak(f"请确认: {step.verification_check}")
            
            # 用户确认
            user_input = input("是否完成调整？(y/n): ").strip().lower()
            
            if user_input in ['y', 'yes', '是', '完成']:
                print(f"✅ 步骤 {step.step_number} 完成: {step.expected_result}")
                success_steps += 1
                
                # 鼓励语音
                if self.voice_profile.enable_encouragement:
                    encouragement = self._get_personalized_encouragement()
                    self.speak(encouragement)
            else:
                print(f"⚠️ 步骤 {step.step_number} 需要重新调整")
                if self.voice_profile.enable_warnings:
                    warning = self._get_personalized_warning()
                    self.speak(warning)
        
        # 记录用户偏好
        self._record_pose_preference(pose_name, success_steps == len(steps))
        
        # 总结
        if success_steps == len(steps):
            print(f"\n🎉 姿势 '{pose_name}' 调整完成！")
            self.speak(f"恭喜！{pose_name}姿势调整成功，准备开始按摩。", "high")
            return True
        else:
            print(f"\n⚠️ 姿势 '{pose_name}' 调整部分完成，建议重新练习。")
            self.speak(f"{pose_name}姿势需要更多练习，建议重新调整。", "high")
            return False
    
    def provide_real_time_feedback(self, acupoint_name: str, action: str, correctness: str):
        """提供实时反馈"""
        feedback_messages = {
            "correct": [
                f"很好！{acupoint_name}穴位按摩位置正确",
                f"优秀！{action}动作执行标准",
                f"太棒了！继续保持这个{action}力度"
            ],
            "incorrect": [
                f"请调整，{acupoint_name}穴位位置需要修正",
                f"建议重新调整{action}的力度或位置",
                f"请注意{acupoint_name}穴位的按摩方向"
            ],
            "pressure_high": [
                f"请减轻力度，{acupoint_name}穴位按摩过于用力",
                f"建议减小按摩力度，避免过度刺激"
            ],
            "pressure_low": [
                f"请适当增加力度，{acupoint_name}穴位按摩力度不足",
                f"建议稍微增加按摩力度以获得更好效果"
            ]
        }
        
        messages = feedback_messages.get(correctness, feedback_messages["incorrect"])
        message = messages[0]  # 选择第一个消息
        
        print(f"💬 实时反馈: {message}")
        self.speak(message, "normal")
    
    def _get_personalized_encouragement(self) -> str:
        """获取个性化鼓励用语"""
        import random
        # 根据用户历史偏好选择鼓励用语
        favorite = self.user_preferences.get("favorite_encouragements", [])
        if favorite and random.random() < 0.3:  # 30%概率使用用户喜欢的用语
            return random.choice(favorite)
        return random.choice(self.encouragement_phrases)
    
    def _get_personalized_warning(self) -> str:
        """获取个性化警告用语"""
        import random
        sensitivity = self.user_preferences.get("warning_sensitivity", "normal")
        
        if sensitivity == "low":
            warnings = [
                "请稍作调整。",
                "建议重新检查姿势。",
                "请确认调整状态。"
            ]
        elif sensitivity == "high":
            warnings = [
                "紧急提醒！姿势需要立即调整！",
                "严重警告！请马上停止并重新调整！",
                "危险状态！立即检查并修正姿势！"
            ]
        else:  # normal
            warnings = self.warning_phrases
        
        return random.choice(warnings)
    
    def _record_pose_preference(self, pose_name: str, success: bool):
        """记录用户姿势偏好"""
        if "session_history" not in self.user_preferences:
            self.user_preferences["session_history"] = []
        
        self.user_preferences["session_history"].append({
            "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
            "pose": pose_name,
            "success": success
        })
        
        # 更新偏好姿势列表
        if success:
            preferred_poses = self.user_preferences.get("preferred_poses", [])
            if pose_name not in preferred_poses:
                preferred_poses.append(pose_name)
                self.user_preferences["preferred_poses"] = preferred_poses
        
        # 限制历史记录数量
        if len(self.user_preferences["session_history"]) > 50:
            self.user_preferences["session_history"] = self.user_preferences["session_history"][-50:]
        
        self._save_user_preferences()
    
    def _load_pressure_voice_commands(self) -> Dict[str, Any]:
        """加载压力控制语音指令"""
        return {
            "increase": {
                "patterns": ["重一点", "再重一点", "加重", "用点力", "大点力", "加大力度"],
                "action": "increase",
                "amount": 10.0
            },
            "decrease": {
                "patterns": ["轻一点", "再轻一点", "减轻", "小点力", "减小力度"],
                "action": "decrease", 
                "amount": 10.0
            },
            "levels": {
                "很轻": {"level": 1, "force": 5.0},
                "轻": {"level": 2, "force": 15.0},
                "中等": {"level": 3, "force": 35.0},
                "重": {"level": 4, "force": 55.0},
                "很重": {"level": 5, "force": 85.0},
                "最大": {"level": 6, "force": 120.0}
            },
            "stop": {
                "patterns": ["停止", "暂停", "够了", "停下", "Stop"],
                "action": "stop"
            },
            "emergency": {
                "patterns": ["紧急停止", "救命", "危险", "快停下"],
                "action": "emergency_stop"
            },
            "calibrate": {
                "patterns": ["校准", "重新校准", "设置传感器"],
                "action": "calibrate"
            }
        }
    
    def set_pressure_system(self, pressure_system):
        """设置压力系统"""
        self.pressure_system = pressure_system
    
    def process_pressure_voice_command(self, command: str) -> Tuple[bool, str, Dict[str, Any]]:
        """处理压力控制语音指令"""
        if not self.pressure_system:
            return False, "压力系统未初始化", {}
        
        command = command.strip().lower()
        
        # 检查紧急停止
        for pattern in self.pressure_voice_commands["emergency"]["patterns"]:
            if pattern in command:
                self.pressure_system.emergency_stop()
                self.current_pressure_level = 0
                return True, "紧急停止已执行", {"action": "emergency_stop"}
        
        # 检查停止指令
        for pattern in self.pressure_voice_commands["stop"]["patterns"]:
            if pattern in command:
                self.current_pressure_level = 0
                return True, "按摩已停止", {"action": "stop", "force": 0.0}
        
        # 检查校准指令
        for pattern in self.pressure_voice_commands["calibrate"]["patterns"]:
            if pattern in command:
                return self._handle_calibration_request()
        
        # 检查具体压力等级
        for level_name, level_info in self.pressure_voice_commands["levels"].items():
            if level_name in command:
                return self._set_pressure_level(level_info["level"], level_info["force"])
        
        # 检查力度增减指令
        for increase_cmd in [self.pressure_voice_commands["increase"]]:
            for pattern in increase_cmd["patterns"]:
                if pattern in command:
                    return self._adjust_pressure(increase_cmd["amount"])
        
        for decrease_cmd in [self.pressure_voice_commands["decrease"]]:
            for pattern in decrease_cmd["patterns"]:
                if pattern in command:
                    return self._adjust_pressure(-decrease_cmd["amount"])
        
        return False, "未识别的压力控制指令", {}
    
    def _set_pressure_level(self, level: int, force: float) -> Tuple[bool, str, Dict[str, Any]]:
        """设置压力等级"""
        if not 1 <= level <= 6:
            return False, f"无效的压力等级: {level}", {}
        
        # 验证安全性
        is_safe, message = self.pressure_system.validate_pressure_setting(force)
        if not is_safe:
            return False, message, {}
        
        self.current_pressure_level = level
        
        # 生成语音反馈
        level_names = {1: "很轻", 2: "轻", 3: "中等", 4: "重", 5: "很重", 6: "最大"}
        feedback = f"力度已调整为 {level_names[level]} ({force:.1f}牛顿)"
        
        return True, feedback, {
            "action": "set_level",
            "level": level,
            "force": force,
            "level_name": level_names[level]
        }
    
    def _adjust_pressure(self, adjustment: float) -> Tuple[bool, str, Dict[str, Any]]:
        """调整压力"""
        current_reading = self.pressure_system.get_current_pressure()
        current_force = current_reading.force_newton if current_reading else 20.0
        
        new_force = current_force + adjustment
        
        # 限制在安全范围内
        safety_limits = self.pressure_system.safety_limits
        new_force = max(safety_limits["min_force"], min(new_force, safety_limits["max_force"]))
        
        level = self.pressure_system.get_pressure_level(new_force)
        
        self.current_pressure_level = level.level
        
        direction = "增加" if adjustment > 0 else "减少"
        feedback = f"力度已{direction}至 {level.name} ({new_force:.1f}牛顿)"
        
        return True, feedback, {
            "action": "adjust",
            "adjustment": adjustment,
            "new_force": new_force,
            "level": level.level,
            "level_name": level.name
        }
    
    def _handle_calibration_request(self) -> Tuple[bool, str, Dict[str, Any]]:
        """处理校准请求"""
        print("🔧 开始传感器校准...")
        self.speak("开始传感器校准，请保持静止", "high")
        
        # 模拟校准过程
        calibration_data = {
            "main": [10.0 + i*0.1 for i in range(10)],
            "backup": [10.0 + i*0.1 for i in range(10)],
            "edge": [5.0 + i*0.05 for i in range(10)]
        }
        
        success = self.pressure_system.calibrate_all_sensors(calibration_data)
        
        if success:
            self.speak("传感器校准成功", "high")
            return True, "传感器校准完成", {"action": "calibrate", "success": True}
        else:
            self.speak("传感器校准失败", "high")
            return False, "传感器校准失败", {"action": "calibrate", "success": False}
    
    def get_pressure_status(self) -> Dict[str, Any]:
        """获取当前压力状态"""
        if not self.pressure_system:
            return {"error": "压力系统未初始化"}
        
        current_reading = self.pressure_system.get_current_pressure()
        status = self.pressure_system.get_pressure_status()
        
        result = {
            "pressure_level": self.current_pressure_level,
            "target_force": getattr(self, 'target_force', 20.0),
            "safety_status": status.get("safety_status", "unknown"),
            "sensor_status": status.get("sensor_status", "unknown")
        }
        
        if current_reading:
            result.update({
                "actual_force": current_reading.force_newton,
                "pressure_kpa": current_reading.pressure_kpa,
                "timestamp": current_reading.timestamp
            })
        
        return result
    
    def speak_pressure_status(self):
        """播报当前压力状态"""
        status = self.get_pressure_status()
        
        if "error" in status:
            self.speak("压力系统状态异常", "warning")
            return
        
        level_names = {0: "停止", 1: "很轻", 2: "轻", 3: "中等", 4: "重", 5: "很重", 6: "最大"}
        level_name = level_names.get(self.current_pressure_level, "未知")
        
        message = f"当前压力等级: {level_name}"
        if "actual_force" in status:
            message += f"，实际力度: {status['actual_force']:.1f}牛顿"
        
        self.speak(message, "normal")
    
    def continuous_pressure_monitoring(self, callback: Optional[callable] = None):
        """持续压力监控"""
        if not self.pressure_system:
            return False
        
        def monitoring_callback(reading, safety_status):
            # 实时语音反馈
            if safety_status.value == "警告":
                self.speak("力度过大，请减轻", "warning")
            elif safety_status.value == "危险":
                self.speak("力度过危险，立即停止", "warning")
            elif safety_status.value == "紧急停止":
                self.speak("紧急停止已触发", "warning")
            
            # 调用自定义回调
            if callback:
                callback(reading, safety_status)
        
        self.pressure_system.start_continuous_monitoring(monitoring_callback)
        return True
    
    def get_personalized_suggestions(self) -> List[str]:
        """获取个性化建议"""
        suggestions = []
        
        # 基于历史成功率的建议
        history = self.user_preferences.get("session_history", [])
        if history:
            successful_poses = [h["pose"] for h in history if h["success"]]
            if successful_poses:
                suggestions.append(f"您最擅长的姿势是: {', '.join(set(successful_poses[-5:]))}")
        
        # 基于用户偏好的建议
        preferred_poses = self.user_preferences.get("preferred_poses", [])
        if preferred_poses:
            suggestions.append(f"建议优先使用您偏好的姿势: {', '.join(preferred_poses[:3])}")
        
        # 基于练习频率的建议
        pose_frequency = {}
        for session in history:
            pose = session["pose"]
            pose_frequency[pose] = pose_frequency.get(pose, 0) + 1
        
        if pose_frequency:
            least_practiced = min(pose_frequency.items(), key=lambda x: x[1])
            suggestions.append(f"建议多练习姿势: {least_practiced[0]} (当前练习次数: {least_practiced[1]})")
        
        return suggestions
    
    def configure_voice(self) -> VoiceProfile:
        """配置语音设置"""
        print("\n🔊 语音设置配置")
        print("=" * 30)
        
        # 语音性别选择
        print("请选择语音性别:")
        print("1. 女声 (推荐)")
        print("2. 男声")
        print("3. 童声")
        gender_choice = input("请输入选择 (1-3): ").strip()
        
        if gender_choice == "2":
            self.voice_profile.gender = VoiceGender.MALE
        elif gender_choice == "3":
            self.voice_profile.gender = VoiceGender.CHILD
        else:
            self.voice_profile.gender = VoiceGender.FEMALE
        
        # 语速选择
        print("\n请选择语速:")
        print("1. 慢速")
        print("2. 正常 (推荐)")
        print("3. 快速")
        speed_choice = input("请输入选择 (1-3): ").strip()
        
        if speed_choice == "1":
            self.voice_profile.speed = VoiceSpeed.SLOW
        elif speed_choice == "3":
            self.voice_profile.speed = VoiceSpeed.FAST
        else:
            self.voice_profile.speed = VoiceSpeed.NORMAL
        
        # 音量设置
        print(f"\n当前音量: {self.voice_profile.volume:.1f}")
        volume_input = input("请输入音量 (0.1-1.0, 直接回车保持当前): ").strip()
        if volume_input:
            try:
                volume = float(volume_input)
                if 0.1 <= volume <= 1.0:
                    self.voice_profile.volume = volume
            except ValueError:
                print("音量设置保持不变")
        
        # 功能开关
        print(f"\n语音提示: {'开启' if self.voice_profile.enable_prompts else '关闭'}")
        prompts = input("是否开启语音提示？(y/n, 直接回车保持): ").strip().lower()
        if prompts in ['y', 'yes', '是']:
            self.voice_profile.enable_prompts = True
        elif prompts in ['n', 'no', '否']:
            self.voice_profile.enable_prompts = False
        
        print(f"鼓励用语: {'开启' if self.voice_profile.enable_encouragement else '关闭'}")
        encouragement = input("是否开启鼓励用语？(y/n, 直接回车保持): ").strip().lower()
        if encouragement in ['y', 'yes', '是']:
            self.voice_profile.enable_encouragement = True
        elif encouragement in ['n', 'no', '否']:
            self.voice_profile.enable_encouragement = False
        
        print(f"警告提示: {'开启' if self.voice_profile.enable_warnings else '关闭'}")
        warnings = input("是否开启警告提示？(y/n, 直接回车保持): ").strip().lower()
        if warnings in ['y', 'yes', '是']:
            self.voice_profile.enable_warnings = True
        elif warnings in ['n', 'no', '否']:
            self.voice_profile.enable_warnings = False
        
        print("\n✅ 语音设置配置完成！")
        return self.voice_profile
    
    def show_voice_status(self):
        """显示语音系统状态"""
        print("\n🔊 语音系统状态")
        print("=" * 30)
        print(f"音频系统: {'✅ 可用' if self.audio_available else '❌ 不可用'}")
        print(f"语音性别: {self.voice_profile.gender.value}")
        print(f"语速: {self.voice_profile.speed.value}")
        print(f"音量: {self.voice_profile.volume:.1f}")
        print(f"语言: {self.voice_profile.language}")
        print(f"语音提示: {'开启' if self.voice_profile.enable_prompts else '关闭'}")
        print(f"鼓励用语: {'开启' if self.voice_profile.enable_encouragement else '关闭'}")
        print(f"警告提示: {'开启' if self.voice_profile.enable_warnings else '关闭'}")
        
        # 个性化信息
        suggestions = self.get_personalized_suggestions()
        if suggestions:
            print(f"\n💡 个性化建议:")
            for suggestion in suggestions:
                print(f"   • {suggestion}")


def test_voice_system():
    """测试语音系统"""
    print("🧪 测试语音指导系统")
    
    # 创建语音系统
    voice_system = VoicePressureControlSystem()
    
    # 显示状态
    voice_system.show_voice_status()
    
    # 测试语音播放
    print("\n🧪 测试语音播放...")
    voice_system.speak("欢迎使用中医按摩语音指导系统", "high")
    
    # 测试姿势指导
    print("\n🧪 测试姿势指导...")
    voice_system.guide_pose_adjustment("坐姿挺直")
    
    # 测试实时反馈
    print("\n🧪 测试实时反馈...")
    voice_system.provide_real_time_feedback("百会", "按压", "correct")


if __name__ == "__main__":
    test_voice_system()