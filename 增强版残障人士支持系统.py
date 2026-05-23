#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版残障人士支持系统
Enhanced Disability Support System

支持盲人、聋人、哑巴用户的专项设计
"""

import time
import json
import threading
import queue
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum


class DisabilityType(Enum):
    """残障类型"""
    VISUAL_IMPAIRMENT = "visual_impairment"  # 视觉障碍（盲人/低视力）
    HEARING_IMPAIRMENT = "hearing_impairment"  # 听觉障碍（聋人/重听）
    SPEECH_IMPAIRMENT = "speech_impairment"  # 言语障碍（哑巴/失语）
    MOTOR_IMPAIRMENT = "motor_impairment"  # 运动障碍
    MULTIPLE_IMPAIRMENT = "multiple_impairment"  # 多重障碍


class OutputMode(Enum):
    """输出模式"""
    TEXT = "text"
    SPEECH = "speech"
    BRAILLE = "braille"
    SIGN_LANGUAGE_VIDEO = "sign_language_video"
    VIBRATION = "vibration"


class InputMode(Enum):
    """输入模式"""
    KEYBOARD = "keyboard"
    VOICE = "voice"
    GESTURE = "gesture"
    SIGN_LANGUAGE = "sign_language"
    BRAILLE_KEYBOARD = "braille_keyboard"
    TOUCH = "touch"


@dataclass
class UserAccessibilityProfile:
    """用户无障碍档案"""
    user_id: str
    disability_types: List[DisabilityType]
    preferred_input_modes: List[InputMode]
    preferred_output_modes: List[OutputMode]
    
    # 视觉障碍特定设置
    screen_reader_enabled: bool = False
    high_contrast_mode: bool = False
    large_text_mode: bool = False
    braille_display_connected: bool = False
    
    # 听觉障碍特定设置
    captions_enabled: bool = False
    visual_alert_enabled: bool = False
    vibration_alert_enabled: bool = False
    
    # 言语障碍特定设置
    speech_output_rate: float = 1.0  # 语音输出速度
    text_to_speech_voice: str = "default"
    
    # 运动障碍特定设置
    dwell_time: float = 0.5  # 停留时间
    auto_scroll_enabled: bool = False
    
    # 自定义设置
    custom_settings: Dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


@dataclass
class AccessibilityMessage:
    """无障碍消息"""
    content: str
    priority: int = 0  # 优先级，数字越大越优先
    output_modes: Optional[List[OutputMode]] = None
    timestamp: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)


class BrailleTranslator:
    """盲文翻译器"""
    
    def __init__(self):
        # 简化的中文盲文映射（实际应用中需要完整的盲文数据库）
        self.chinese_braille_map = {
            '你': '⠁', '好': '⠃', '我': '⠉', '是': '⠙', '的': '⠑',
            '按': '⠋', '摩': '⠛', '开': '⠓', '始': '⠊', '停': '⠅',
            '止': '⠇', '力': '⠍', '度': '⠎', '轻': '⠏', '重': '⠕',
            '舒': '⠖', '服': '⠗', '不': '⠘', '痛': '⠙', '穴': '⠚',
            '位': '⠛', '百': '⠜', '会': '⠝', '足': '⠞', '三': '⠟',
            '里': '⠠', '0': '⠴', '1': '⠂', '2': '⠆', '3': '⠒',
            '4': '⠲', '5': '⠢', '6': '⠖', '7': '⠶', '8': '⠦', '9': '⠴'
        }
        self.connected = False
    
    def connect(self, device_path: Optional[str] = None) -> bool:
        """连接盲文显示器"""
        print("📱 连接盲文显示器...")
        self.connected = True
        print("✅ 盲文显示器已连接")
        return True
    
    def disconnect(self) -> bool:
        """断开盲文显示器"""
        self.connected = False
        print("📱 盲文显示器已断开")
        return True
    
    def text_to_braille(self, text: str) -> str:
        """将文本转换为盲文"""
        result = []
        for char in text:
            if char in self.chinese_braille_map:
                result.append(self.chinese_braille_map[char])
            elif char.isspace():
                result.append(' ')
            elif char.isdigit():
                # 数字转盲文（简化）
                digit_map = {'0': '⠴', '1': '⠂', '2': '⠆', '3': '⠒', 
                             '4': '⠲', '5': '⠢', '6': '⠖', '7': '⠶',
                             '8': '⠦', '9': '⠴'}
                result.append(digit_map.get(char, '⠿'))
            else:
                result.append('⠿')  # 未知字符
        
        return ''.join(result)
    
    def display(self, text: str) -> bool:
        """在盲文显示器上显示文本"""
        if not self.connected:
            print("⚠️ 盲文显示器未连接")
            return False
        
        braille = self.text_to_braille(text)
        print(f"📖 盲文显示: {braille} (原文: {text})")
        return True


class TextToSpeechEngine:
    """文本转语音引擎"""
    
    def __init__(self):
        self.rate = 1.0
        self.volume = 1.0
        self.voice = "default"
        self.enabled = True
        self.speaking = False
    
    def set_rate(self, rate: float):
        """设置语速"""
        self.rate = max(0.5, min(2.0, rate))
        print(f"🎙️  语音速度设置为: {self.rate:.1f}x")
    
    def set_volume(self, volume: float):
        """设置音量"""
        self.volume = max(0.0, min(1.0, volume))
        print(f"🔊 音量设置为: {self.volume:.1%}")
    
    def speak(self, text: str, wait: bool = True) -> bool:
        """朗读文本"""
        if not self.enabled:
            return False
        
        self.speaking = True
        print(f"🎙️  朗读: {text}")
        
        # 模拟朗读时间
        if wait:
            time.sleep(len(text) * 0.1 * self.rate)
        
        self.speaking = False
        return True
    
    def stop(self):
        """停止朗读"""
        self.speaking = False
        print("⏹️  停止朗读")


class SpeechToTextEngine:
    """语音转文本引擎"""
    
    def __init__(self):
        self.listening = False
        self.command_queue = queue.Queue()
    
    def start_listening(self) -> bool:
        """开始监听"""
        self.listening = True
        print("🎤 开始语音监听...")
        return True
    
    def stop_listening(self):
        """停止监听"""
        self.listening = False
        print("⏹️  停止语音监听")
    
    def recognize_speech(self, audio_data: Optional[Any] = None) -> str:
        """识别语音（模拟）"""
        # 在实际应用中，这里会调用语音识别API
        # 这里模拟一些常用的按摩相关指令
        commands = [
            "开始按摩",
            "停止按摩",
            "力度轻一点",
            "力度重一点",
            "很舒服",
            "有点痛",
            "换个穴位",
            "谢谢"
        ]
        
        import random
        return random.choice(commands) if self.listening else ""


class SignLanguageSystem:
    """手语系统"""
    
    def __init__(self):
        self.recognizing = False
        self.video_output_enabled = False
        
        # 简化的手语词汇映射
        self.sign_vocabulary = {
            "你好": "👋",
            "谢谢": "🙏",
            "是": "👍",
            "不": "👎",
            "开始": "▶️",
            "停止": "⏹️",
            "轻": "👌",
            "重": "💪",
            "舒服": "😊",
            "痛": "😣",
            "按摩": "💆"
        }
    
    def start_recognition(self) -> bool:
        """开始手语识别"""
        self.recognizing = True
        print("👐 开始手语识别...")
        return True
    
    def stop_recognition(self):
        """停止手语识别"""
        self.recognizing = False
        print("⏹️  停止手语识别")
    
    def recognize_sign(self) -> Optional[str]:
        """识别手语（模拟）"""
        if not self.recognizing:
            return None
        
        import random
        signs = list(self.sign_vocabulary.keys())
        return random.choice(signs) if signs else None
    
    def text_to_sign(self, text: str) -> List[str]:
        """将文本转换为手语视频序列"""
        # 在实际应用中，这里会返回手语视频的URL或动画序列
        signs = []
        words = text.split()
        for word in words:
            if word in self.sign_vocabulary:
                signs.append(self.sign_vocabulary[word])
            else:
                # 尝试逐字匹配
                for char in word:
                    if char in self.sign_vocabulary:
                        signs.append(self.sign_vocabulary[char])
        
        return signs if signs else ["📝"]
    
    def display_sign(self, text: str):
        """显示手语"""
        signs = self.text_to_sign(text)
        print(f"👐 手语显示: {' '.join(signs)} (原文: {text})")


class VibrationController:
    """震动反馈控制器"""
    
    def __init__(self):
        self.enabled = True
        self.patterns = {
            "short": [0.1],  # 短震动
            "long": [0.5],  # 长震动
            "double": [0.1, 0.1, 0.1],  # 双震动
            "success": [0.1, 0.2, 0.1],  # 成功模式
            "warning": [0.3, 0.1, 0.3],  # 警告模式
            "error": [0.5, 0.2, 0.5, 0.2, 0.5]  # 错误模式
        }
    
    def vibrate(self, pattern: str = "short", intensity: float = 1.0):
        """触发震动"""
        if not self.enabled:
            return
        
        if pattern not in self.patterns:
            pattern = "short"
        
        print(f"📳 震动反馈: {pattern} (强度: {intensity:.1%})")
        
        # 模拟震动
        for duration in self.patterns[pattern]:
            time.sleep(duration * intensity)


class EnhancedDisabilitySupportSystem:
    """增强版残障人士支持系统"""
    
    def __init__(self):
        self.user_profiles: Dict[str, UserAccessibilityProfile] = {}
        self.current_profile: Optional[UserAccessibilityProfile] = None
        
        # 子系统
        self.braille = BrailleTranslator()
        self.tts = TextToSpeechEngine()
        self.stt = SpeechToTextEngine()
        self.sign_language = SignLanguageSystem()
        self.vibration = VibrationController()
        
        # 消息队列
        self.message_queue = queue.PriorityQueue()
        self.output_thread: Optional[threading.Thread] = None
        self.running = False
        
        # 回调
        self.command_callbacks: List[Callable[[str], None]] = []
    
    def create_user_profile(self, user_id: str, 
                          disability_types: List[DisabilityType]) -> UserAccessibilityProfile:
        """创建用户无障碍档案"""
        # 根据残障类型自动配置首选输入输出模式
        input_modes = [InputMode.KEYBOARD]
        output_modes = [OutputMode.TEXT]
        
        if DisabilityType.VISUAL_IMPAIRMENT in disability_types:
            input_modes.extend([InputMode.VOICE, InputMode.BRAILLE_KEYBOARD])
            output_modes.extend([OutputMode.SPEECH, OutputMode.BRAILLE])
        
        if DisabilityType.HEARING_IMPAIRMENT in disability_types:
            input_modes.extend([InputMode.SIGN_LANGUAGE, InputMode.GESTURE])
            output_modes.extend([OutputMode.SIGN_LANGUAGE_VIDEO, OutputMode.VIBRATION])
        
        if DisabilityType.SPEECH_IMPAIRMENT in disability_types:
            input_modes.extend([InputMode.GESTURE, InputMode.SIGN_LANGUAGE, InputMode.TOUCH])
        
        # 创建档案
        profile = UserAccessibilityProfile(
            user_id=user_id,
            disability_types=disability_types,
            preferred_input_modes=list(set(input_modes)),
            preferred_output_modes=list(set(output_modes)),
            screen_reader_enabled=DisabilityType.VISUAL_IMPAIRMENT in disability_types,
            captions_enabled=DisabilityType.HEARING_IMPAIRMENT in disability_types,
            visual_alert_enabled=DisabilityType.HEARING_IMPAIRMENT in disability_types,
            vibration_alert_enabled=DisabilityType.HEARING_IMPAIRMENT in disability_types
        )
        
        self.user_profiles[user_id] = profile
        print(f"👤 创建无障碍档案: {user_id}")
        print(f"   残障类型: {[dt.value for dt in disability_types]}")
        print(f"   输入模式: {[im.value for im in profile.preferred_input_modes]}")
        print(f"   输出模式: {[om.value for om in profile.preferred_output_modes]}")
        
        return profile
    
    def load_user_profile(self, user_id: str) -> Optional[UserAccessibilityProfile]:
        """加载用户档案"""
        if user_id in self.user_profiles:
            self.current_profile = self.user_profiles[user_id]
            self._apply_profile_settings()
            print(f"📂 已加载用户档案: {user_id}")
            return self.current_profile
        
        print(f"⚠️ 未找到用户档案: {user_id}")
        return None
    
    def _apply_profile_settings(self):
        """应用档案设置"""
        if not self.current_profile:
            return
        
        # 应用语音设置
        self.tts.set_rate(self.current_profile.speech_output_rate)
        self.tts.enabled = OutputMode.SPEECH in self.current_profile.preferred_output_modes
        
        # 应用盲文设置
        if self.current_profile.braille_display_connected:
            self.braille.connect()
    
    def send_message(self, message: AccessibilityMessage):
        """发送无障碍消息"""
        # 使用负优先级，因为queue.PriorityQueue是最小堆
        self.message_queue.put((-message.priority, message))
        print(f"📨 消息已加入队列 (优先级: {message.priority}): {message.content}")
    
    def _process_output(self, message: AccessibilityMessage):
        """处理消息输出"""
        if not self.current_profile:
            modes = [OutputMode.TEXT]
        else:
            modes = message.output_modes or self.current_profile.preferred_output_modes
        
        for mode in modes:
            if mode == OutputMode.TEXT:
                print(f"📝 文本输出: {message.content}")
            
            elif mode == OutputMode.SPEECH:
                self.tts.speak(message.content)
            
            elif mode == OutputMode.BRAILLE:
                self.braille.display(message.content)
            
            elif mode == OutputMode.SIGN_LANGUAGE_VIDEO:
                self.sign_language.display_sign(message.content)
            
            elif mode == OutputMode.VIBRATION:
                # 根据消息内容选择震动模式
                pattern = "short"
                if "警告" in message.content or "错误" in message.content:
                    pattern = "warning"
                elif "完成" in message.content or "成功" in message.content:
                    pattern = "success"
                self.vibration.vibrate(pattern)
    
    def start_output_processing(self):
        """开始输出处理线程"""
        if self.running:
            return
        
        self.running = True
        self.output_thread = threading.Thread(target=self._output_worker, daemon=True)
        self.output_thread.start()
        print("🔄 输出处理线程已启动")
    
    def stop_output_processing(self):
        """停止输出处理线程"""
        self.running = False
        if self.output_thread:
            self.output_thread.join(timeout=2.0)
        print("⏹️  输出处理线程已停止")
    
    def _output_worker(self):
        """输出处理工作线程"""
        while self.running:
            try:
                _, message = self.message_queue.get(timeout=0.1)
                self._process_output(message)
                self.message_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ 输出处理错误: {e}")
    
    def start_input_listening(self):
        """开始输入监听"""
        if not self.current_profile:
            print("⚠️ 请先加载用户档案")
            return False
        
        # 根据首选输入模式启动相应的监听器
        if InputMode.VOICE in self.current_profile.preferred_input_modes:
            self.stt.start_listening()
        
        if InputMode.SIGN_LANGUAGE in self.current_profile.preferred_input_modes:
            self.sign_language.start_recognition()
        
        print("🎧 输入监听已启动")
        return True
    
    def stop_input_listening(self):
        """停止输入监听"""
        self.stt.stop_listening()
        self.sign_language.stop_recognition()
        print("⏹️  输入监听已停止")
    
    def process_input(self, input_source: str = "auto") -> Optional[str]:
        """处理输入"""
        if not self.current_profile:
            return None
        
        # 根据输入源或首选模式处理
        if input_source == "auto":
            # 尝试按优先级顺序处理
            for mode in self.current_profile.preferred_input_modes:
                result = self._process_input_by_mode(mode)
                if result:
                    self._notify_command_callbacks(result)
                    return result
        else:
            # 指定输入源
            try:
                mode = InputMode(input_source)
                result = self._process_input_by_mode(mode)
                if result:
                    self._notify_command_callbacks(result)
                return result
            except ValueError:
                pass
        
        return None
    
    def _process_input_by_mode(self, mode: InputMode) -> Optional[str]:
        """通过指定模式处理输入"""
        if mode == InputMode.VOICE:
            return self.stt.recognize_speech()
        
        elif mode == InputMode.SIGN_LANGUAGE:
            return self.sign_language.recognize_sign()
        
        elif mode == InputMode.GESTURE:
            # 模拟手势输入
            gestures = ["轻一点", "重一点", "舒服"]
            import random
            return random.choice(gestures)
        
        return None
    
    def register_command_callback(self, callback: Callable[[str], None]):
        """注册命令回调"""
        self.command_callbacks.append(callback)
    
    def _notify_command_callbacks(self, command: str):
        """通知命令回调"""
        for callback in self.command_callbacks:
            try:
                callback(command)
            except Exception as e:
                print(f"❌ 回调错误: {e}")
    
    def send_massage_status(self, acupoint: str, technique: str, 
                         pressure: float, status: str = "正常"):
        """发送按摩状态更新"""
        message = f"当前穴位: {acupoint}, 手法: {technique}, 力度: {pressure:.1%}, 状态: {status}"
        
        accessibility_msg = AccessibilityMessage(
            content=message,
            priority=1
        )
        
        self.send_message(accessibility_msg)
    
    def send_feedback_prompt(self):
        """发送反馈提示"""
        prompt = "请告诉我您的感受：舒服、轻一点、重一点，或者停止"
        
        accessibility_msg = AccessibilityMessage(
            content=prompt,
            priority=2
        )
        
        self.send_message(accessibility_msg)
    
    def save_profile(self, user_id: str, filepath: Optional[str] = None) -> bool:
        """保存用户档案"""
        if user_id not in self.user_profiles:
            return False
        
        profile = self.user_profiles[user_id]
        
        if not filepath:
            filepath = f"accessibility_profile_{user_id}.json"
        
        try:
            data = {
                'user_id': profile.user_id,
                'disability_types': [dt.value for dt in profile.disability_types],
                'preferred_input_modes': [im.value for im in profile.preferred_input_modes],
                'preferred_output_modes': [om.value for om in profile.preferred_output_modes],
                'screen_reader_enabled': profile.screen_reader_enabled,
                'high_contrast_mode': profile.high_contrast_mode,
                'large_text_mode': profile.large_text_mode,
                'braille_display_connected': profile.braille_display_connected,
                'captions_enabled': profile.captions_enabled,
                'visual_alert_enabled': profile.visual_alert_enabled,
                'vibration_alert_enabled': profile.vibration_alert_enabled,
                'speech_output_rate': profile.speech_output_rate,
                'text_to_speech_voice': profile.text_to_speech_voice,
                'dwell_time': profile.dwell_time,
                'auto_scroll_enabled': profile.auto_scroll_enabled,
                'custom_settings': profile.custom_settings,
                'created_at': profile.created_at,
                'updated_at': time.time()
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            print(f"💾 无障碍档案已保存: {filepath}")
            return True
        except Exception as e:
            print(f"❌ 保存档案失败: {e}")
            return False


def test_disability_support():
    """测试残障支持系统"""
    print("="*70)
    print("          增强版残障人士支持系统 - 测试程序")
    print("="*70)
    print()
    
    # 创建系统
    system = EnhancedDisabilitySupportSystem()
    
    # 测试1：创建视觉障碍用户档案
    print("📋 测试1：创建视觉障碍用户档案")
    visual_profile = system.create_user_profile(
        "user_visual_001",
        [DisabilityType.VISUAL_IMPAIRMENT]
    )
    system.load_user_profile("user_visual_001")
    print()
    
    # 测试2：发送消息
    print("📋 测试2：发送无障碍消息")
    system.start_output_processing()
    
    welcome_msg = AccessibilityMessage(
        content="欢迎使用中医按摩机器人系统",
        priority=2
    )
    system.send_message(welcome_msg)
    
    status_msg = AccessibilityMessage(
        content="准备开始按摩，穴位：足三里，手法：揉按",
        priority=1
    )
    system.send_message(status_msg)
    
    time.sleep(0.5)
    print()
    
    # 测试3：创建听觉障碍用户档案
    print("📋 测试3：创建听觉障碍用户档案")
    hearing_profile = system.create_user_profile(
        "user_hearing_001",
        [DisabilityType.HEARING_IMPAIRMENT]
    )
    system.load_user_profile("user_hearing_001")
    print()
    
    # 测试4：发送震动提示
    print("📋 测试4：发送震动提示")
    alert_msg = AccessibilityMessage(
        content="警告：检测到不适反应",
        priority=3,
        output_modes=[OutputMode.VIBRATION, OutputMode.TEXT]
    )
    system.send_message(alert_msg)
    
    time.sleep(0.5)
    print()
    
    # 测试5：创建多重障碍用户档案
    print("📋 测试5：创建多重障碍用户档案")
    multiple_profile = system.create_user_profile(
        "user_multiple_001",
        [DisabilityType.VISUAL_IMPAIRMENT, DisabilityType.HEARING_IMPAIRMENT]
    )
    system.load_user_profile("user_multiple_001")
    print()
    
    # 测试6：保存档案
    print("📋 测试6：保存用户档案")
    system.save_profile("user_visual_001")
    system.save_profile("user_hearing_001")
    print()
    
    # 停止处理
    system.stop_output_processing()
    
    print()
    print("="*70)
    print("          测试完成!")
    print("="*70)


if __name__ == "__main__":
    test_disability_support()
