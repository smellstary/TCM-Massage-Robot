#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医智能按摩系统 - 增强版交互式界面
"""

import os
import sys
import time
import threading
import logging
import configparser
from datetime import datetime
from 机械按摩控制器 import (
    RoboticMassageController, 
    MassageMode, 
    RobotArmType, 
    DetectionMethod,
    ConstitutionType as OriginalConstitutionType
)

# 导入新模块
from user_health_manager import UserHealthManager
from constitution_massage import (
    ConstitutionType,
    MassagePlanGenerator,
    simulate_constitution_assessment,
    AITCMAdvisor
)
from meridian_energy_visualization import MeridianEnergyVisualization
from adaptive_acupoint_compatibility import AdaptiveAcupointCompatibilitySystem

# 配置文件路径
CONFIG_FILE = "massage_system.ini"

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('massage_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EnhancedInteractiveInterface:
    """增强版交互式界面类"""
    
    def __init__(self):
        self.controller = None
        self.is_initialized = False
        self.is_running = True
        self.config = self.load_config()
        self.emergency_stop_triggered = False
        self.current_user_id = "default_user"  # 默认用户ID
        
        # 初始化新模块
        self.health_manager = UserHealthManager()
        self.plan_generator = MassagePlanGenerator()
        self.ai_advisor = AITCMAdvisor()
        
        # 初始化经络能量可视化系统
        self.meridian_visualization = MeridianEnergyVisualization(
            unity_ip=self.config['UNITY']['ip'],
            unity_port=int(self.config['UNITY']['port'])
        )
        
        # 初始化自适应穴位配伍系统
        self.adaptive_acupoint_system = AdaptiveAcupointCompatibilitySystem()
        
        # 颜色代码
        self.COLORS = {
            'green': '\033[32m',
            'red': '\033[31m',
            'yellow': '\033[33m',
            'blue': '\033[34m',
            'cyan': '\033[36m',
            'reset': '\033[0m'
        }
        
        # 快捷键映射
        self.SHORTCUTS = {
            '0': self.exit_system,
            '9': self.emergency_stop,
        }
    
    def load_config(self):
        """加载配置文件"""
        config = configparser.ConfigParser()
        
        # 如果配置文件不存在，创建默认配置
        if not os.path.exists(CONFIG_FILE):
            config['SYSTEM'] = {
                'run_mode': 'local',
                'robot_type': '中医按摩机械臂'
            }
            config['UNITY'] = {
                'ip': '127.0.0.1',
                'port': '8888',
                'retry_times': '3',
                'timeout': '5'
            }
            config['MASSAGE'] = {
                'default_time': '10',
                'max_strength': '5'
            }
            
            with open(CONFIG_FILE, 'w') as f:
                config.write(f)
            
            logger.info("Created default config file: %s", CONFIG_FILE)
        
        config.read(CONFIG_FILE)
        return config
    
    def print_color(self, text, color):
        """打印带颜色的文本"""
        print(f"{self.COLORS[color]}{text}{self.COLORS['reset']}")
    
    def print_success(self, text):
        """打印成功消息"""
        self.print_color(f"✅ {text}", 'green')
    
    def print_error(self, text):
        """打印错误消息"""
        self.print_color(f"❌ {text}", 'red')
    
    def print_warning(self, text):
        """打印警告消息"""
        self.print_color(f"⚠️  {text}", 'yellow')
    
    def print_info(self, text):
        """打印信息消息"""
        self.print_color(f"ℹ️  {text}", 'blue')
    
    def print_section(self, title):
        """打印section标题"""
        self.print_color(f"\n{'='*60}", 'cyan')
        self.print_color(f"{title}", 'cyan')
        self.print_color(f"{'='*60}", 'cyan')
    
    def print_subsection(self, title):
        """打印subsection标题"""
        self.print_color(f"\n{'-'*40}", 'yellow')
        self.print_color(f"{title}", 'yellow')
        self.print_color(f"{'-'*40}", 'yellow')
    
    def clear_screen(self):
        """清屏"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self):
        """打印标题"""
        self.clear_screen()
        self.print_color("=" * 60, 'cyan')
        self.print_color("🏥 中医智能按摩系统", 'cyan')
        self.print_color("📱 上医智能中医按摩控制器", 'cyan')
        self.print_color("=" * 60, 'cyan')
    
    def print_menu(self, title, options):
        """打印菜单"""
        self.print_color(f"\n{title}:", 'yellow')
        for i, option in enumerate(options, 1):
            self.print_color(f"{i}. {option}", 'reset')
        
        # 打印快捷键
        self.print_color("\n快捷键:", 'blue')
        self.print_color("0. 退出系统", 'blue')
        self.print_color("9. 紧急停止", 'blue')
        self.print_color("回车. 确认操作", 'blue')
    
    def get_choice(self, prompt, min_val, max_val):
        """获取用户选择"""
        while True:
            try:
                choice = input(prompt).strip()
                
                # 空输入处理
                if not choice:
                    return None
                
                # 检查快捷键
                if choice in self.SHORTCUTS:
                    # 执行快捷键对应的方法
                    method = self.SHORTCUTS[choice]
                    method()
                    return None
                
                # 处理数字选择
                choice_num = int(choice)
                if min_val <= choice_num <= max_val:
                    return choice_num
                else:
                    self.print_warning(f"无效选择，请输入 {min_val}-{max_val} 之间的数字")
            except ValueError:
                self.print_warning("无效输入，请输入数字")
            except Exception as e:
                self.print_error(f"处理选择时发生错误: {str(e)}")
    
    def confirm_action(self, action="操作"):
        """确认操作"""
        self.print_info(f"确认执行{action}，按回车继续，输入其他键取消")
        confirm = input().strip()
        return confirm == ""
    
    def loading_animation(self, duration=1, text="加载中"):
        """加载动画"""
        chars = ["-", "\\", "|", "/"]
        for _ in range(duration * 4):
            for char in chars:
                sys.stdout.write(f"\r{char} {text}...")
                sys.stdout.flush()
                time.sleep(0.25)
        sys.stdout.write("\r " * 20 + "\r")
        sys.stdout.flush()
    
    def initialize_system(self):
        """初始化系统"""
        self.print_header()
        self.print_info("正在初始化系统...")
        self.loading_animation()
        
        # 选择运行模式
        mode_options = [
            "仿真模式 (推荐)",
            "实际机械手模式"
        ]
        self.print_menu("请选择运行模式", mode_options)
        mode_choice = self.get_choice("\n请选择 (1-2): ", 1, 2)
        
        if mode_choice == 2:
            mode = MassageMode.REAL_ROBOT
            arm_options = [
                "自定义机械手",
                "UR系列",
                "KUKA系列",
                "ABB系列"
            ]
            self.print_menu("请选择机械臂类型", arm_options)
            arm_choice = self.get_choice("\n请选择 (1-4): ", 1, 4)
            arm_mapping = {
                1: RobotArmType.CUSTOM_ROBOT,
                2: RobotArmType.UNIVERSAL_ROBOT,
                3: RobotArmType.KUKA_ROBOT,
                4: RobotArmType.ABB_ROBOT
            }
            arm_type = arm_mapping[arm_choice]
        else:
            mode = MassageMode.SIMULATION
            arm_type = RobotArmType.CUSTOM_ROBOT
        
        # 选择视觉检测方法
        vision_options = [
            "仿真模式 (推荐)",
            "OpenCV检测",
            "MediaPipe检测"
        ]
        self.print_menu("请选择视觉检测方法", vision_options)
        vision_choice = self.get_choice("\n请选择 (1-3): ", 1, 3)
        vision_mapping = {
            1: DetectionMethod.SIMULATION,
            2: DetectionMethod.OPENCV,
            3: DetectionMethod.MEDIAPIPE
        }
        detection_method = vision_mapping[vision_choice]
        
        # 选择是否启用Unity通信
        unity_options = [
            "启用Unity通信 (推荐)",
            "仅本地运行"
        ]
        self.print_menu("是否启用Unity通信 (仅在仿真模式下有效)", unity_options)
        unity_choice = self.get_choice("\n请选择 (1-2): ", 1, 2)
        use_unity = unity_choice == 1
        
        # 创建控制器
        self.controller = RoboticMassageController(
            mode=mode, 
            arm_type=arm_type,
            vision_enabled=True,
            detection_method=detection_method,
            use_unity=use_unity
        )
        
        # 初始化系统
        self.print_info("正在连接系统组件...")
        self.loading_animation(2)
        
        if self.controller.initialize_system():
            self.print_success("系统初始化成功！")
            self.is_initialized = True
        else:
            self.print_error("系统初始化失败")
            self.is_initialized = False
        
        input("\n按回车键继续...")
    
    def main_menu(self):
        """主菜单"""
        while True:
            self.print_header()
            
            # 系统状态区
            self.print_subsection("系统状态区")
            self.print_info(f"运行模式: {self.controller.mode.value}")
            self.print_info(f"机械臂类型: {self.controller.arm_type.value}")
            self.print_info(f"视觉定位: {'启用' if self.controller.vision_enabled else '禁用'}")
            self.print_info(f"Unity通信: {'启用' if self.controller.use_unity else '禁用'}")
            self.print_info(f"系统状态: {'运行中' if self.controller.is_running else '空闲'}")
            self.print_info(f"紧急停止: {'已触发' if self.controller.emergency_stop else '未触发'}")
            
            # 主菜单区
            self.print_subsection("主菜单区")
            menu_options = [
                "全身按摩",
                "局部按摩",
                "专业按摩套装",
                "AI养生咨询",
                "体质评估",
                "中医健康画像",
                "经络能量流动可视化",
                "自适应穴位配伍",
                "自定义按摩方案",
                "查看按摩记录",
                "查看系统状态",
                "多设备管理",
                "紧急停止",
                "退出系统"
            ]
            
            self.print_menu("主菜单", menu_options)
            
            # 操作提示区
            self.print_subsection("操作提示区")
            self.print_color("请输入对应数字选择功能，或使用快捷键", 'blue')
            
            choice = self.get_choice("\n请选择 (1-14): ", 1, 14)
            
            if choice == 1:
                self.full_body_massage()
            elif choice == 2:
                self.local_massage()
            elif choice == 3:
                self.specialty_massage()
            elif choice == 4:
                self.ai_consultation()
            elif choice == 5:
                self.constitution_assessment()
            elif choice == 6:
                self.tcm_health_portrait()
            elif choice == 7:
                self.meridian_energy_visualization()
            elif choice == 8:
                self.adaptive_acupoint_compatibility()
            elif choice == 9:
                self.custom_massage_plan()
            elif choice == 10:
                self.view_massage_records()
            elif choice == 11:
                self.system_status()
            elif choice == 12:
                self.multi_device_management()
            elif choice == 13:
                self.emergency_stop()
            elif choice == 14:
                self.exit_system()
                break
    
    def full_body_massage(self):
        """全身按摩"""
        self.print_header()
        self.print_subsection("全身按摩")
        
        sequence = self.controller.sequence_generator.generate_basic_massage_sequence(
            ["百会", "风池", "肩井", "大椎", "肺俞", "肾俞", "足三里", "三阴交"]
        )
        
        self.print_info(f"生成了 {len(sequence)} 个按摩动作")
        total_duration = sum(action.duration for action in sequence)
        self.print_info(f"预计总时长: {total_duration:.1f}秒")
        
        confirm = input("\n是否开始按摩？(Y/N): ").strip().upper()
        if confirm in ['Y', 'YES', '是', '确认', '']:
            self.controller.execute_massage_sequence(sequence)
        
        input("\n按回车键返回主菜单...")
    
    def local_massage(self):
        """局部按摩"""
        self.print_header()
        self.print_subsection("局部按摩")
        
        regions = ["头部", "肩颈", "背部", "腹部", "腿部", "手部"]
        self.print_menu("可按摩部位", regions)
        
        region_choice = self.get_choice("\n请选择部位编号: ", 1, len(regions))
        if region_choice is None:
            return
            
        selected_region = regions[region_choice - 1]
        
        # 根据部位选择穴位
        acupoints_by_region = {
            "头部": ["百会", "太阳", "风池"],
            "肩颈": ["肩井", "天宗", "肩髃"],
            "背部": ["大椎", "肺俞", "肾俞"],
            "腹部": ["中脘", "气海", "神阙"],
            "腿部": ["足三里", "三阴交", "太冲"],
            "手部": ["合谷", "内关", "劳宫"]
        }
        
        acupoints = acupoints_by_region[selected_region]
        sequence = self.controller.sequence_generator.generate_basic_massage_sequence(acupoints)
        
        self.print_success(f"已选择: {selected_region}")
        self.print_info(f"生成了 {len(sequence)} 个按摩动作")
        total_duration = sum(action.duration for action in sequence)
        self.print_info(f"预计总时长: {total_duration:.1f}秒")
        
        confirm = input("\n是否开始按摩？(Y/N): ").strip().upper()
        if confirm in ['Y', 'YES', '是', '确认', '']:
            self.controller.execute_massage_sequence(sequence)
        
        input("\n按回车键返回主菜单...")
    
    def specialty_massage(self):
        """专业按摩套装"""
        self.print_header()
        self.print_subsection("专业按摩套装")
        
        # 细分场景的专业按摩套装
        packages = [
            "肩颈保健",
            "睡眠调理",
            "通用保健",
            "办公族肩颈劳损专用",
            "中老年养生专用",
            "术后康复轻柔款"
        ]
        
        self.print_menu("可用专业按摩套装", packages)
        
        choice = self.get_choice("\n请选择套装编号: ", 1, len(packages))
        if choice is None:
            return
            
        selected_package = packages[choice - 1]
        
        self.print_info(f"正在生成{selected_package}按摩方案...")
        self.loading_animation(2)
        
        # 检查用户是否有历史体质评估
        last_assessment = self.health_manager.get_last_assessment(self.current_user_id)
        if last_assessment:
            constitution_type = ConstitutionType(last_assessment['constitution_type'])
            # 根据体质和套装类型生成专属方案
            self.print_info(f"根据您的{last_assessment['constitution_type']}体质，正在优化按摩方案...")
            self.loading_animation(1)
            
            # 生成按摩方案
            if "肩颈" in selected_package:
                plan = self.plan_generator.generate_partial_massage_plan(constitution_type, "肩颈", 10)
            elif "睡眠" in selected_package:
                # 睡眠调理通常针对头部和肩颈
                plan = self.plan_generator.generate_partial_massage_plan(constitution_type, "头部", 10)
            else:
                plan = self.plan_generator.generate_massage_plan(constitution_type, 15)
            
            # 显示方案预览
            self.print_subsection("按摩方案预览")
            self.print_info(f"方案类型: {selected_package}")
            self.print_info(f"体质适配: {last_assessment['constitution_type']}")
            self.print_info(f"总时长: {plan['total_duration']:.1f}分钟")
            self.print_info(f"力度: {plan['intensity']}")
            self.print_info(f"重点: {plan['focus']}")
            self.print_info(f"推荐穴位: {', '.join(plan['recommended_acupoints'])}")
            self.print_info(f"推荐手法: {', '.join(plan['recommended_techniques'])}")
            
            # 显示按摩前建议
            self.print_subsection("按摩前建议")
            for advice in self.ai_advisor.get_before_massage_advice("肩颈" if "肩颈" in selected_package else "整体"):
                self.print_color(f"   - {advice}", 'green')
            
            confirm = input("\n是否开始按摩？(Y/N): ").strip().upper()
            if confirm in ['Y', 'YES', '是', '确认', '']:
                self._execute_massage_plan(plan)
        else:
            # 没有历史体质评估，使用默认方案
            sequence = self.controller.sequence_generator.create_specialty_massage_sequence(selected_package)
            
            self.print_success(f"已选择: {selected_package}")
            self.print_info(f"生成了 {len(sequence)} 个按摩动作")
            total_duration = sum(action.duration for action in sequence)
            self.print_info(f"预计总时长: {total_duration:.1f}秒")
            
            # 显示按摩前建议
            self.print_subsection("按摩前建议")
            for advice in self.ai_advisor.get_before_massage_advice("肩颈" if "肩颈" in selected_package else "整体"):
                self.print_color(f"   - {advice}", 'green')
            
            confirm = input("\n是否开始按摩？(Y/N): ").strip().upper()
            if confirm in ['Y', 'YES', '是', '确认', '']:
                self.controller.execute_massage_sequence(sequence)
        
        input("\n按回车键返回主菜单...")
    
    def ai_consultation(self):
        """AI养生咨询"""
        self.print_header()
        self.print_subsection("AI养生咨询")
        self.print_color("💬 你可以向AI咨询养生知识，例如:", 'blue')
        self.print_color("   - 春季养生建议", 'blue')
        self.print_color("   - 不同部位的最佳按摩时间", 'blue')
        self.print_color("   - 平和质适合什么按摩", 'blue')
        self.print_color("   - 输入 '退出' 返回主菜单\n", 'blue')
        
        while True:
            question = input("你: ").strip()
            if question.lower() in ['退出', 'exit', 'q', 'quit']:
                break
            
            if not question:
                continue
            
            self.print_info("AI正在思考...")
            self.loading_animation(1)
            
            response = self.controller.ai_dialog_manager.generate_response(question)
            self.print_color(f"AI: {response}\n", 'green')
    
    def constitution_assessment(self):
        """体质评估（集成舌诊AI）"""
        self.print_header()
        self.print_subsection("体质评估")
        
        # 检查是否有历史评估记录
        last_assessment = self.health_manager.get_last_assessment(self.current_user_id)
        if last_assessment:
            self.print_info("检测到历史体质评估记录:")
            self.print_info(f"上次评估日期: {last_assessment['assessment_date'][:10]}")
            self.print_info(f"体质类型: {last_assessment['constitution_type']}")
            self.print_info(f"得分: {last_assessment['score']:.1f}")
            
            # 询问是否使用历史记录
            use_history = input("\n是否使用历史体质记录生成按摩方案？(Y/N): ").strip().upper()
            if use_history in ['Y', 'YES', '是', '确认', '']:
                self._generate_massage_plan_from_assessment(last_assessment)
                return
        
        # 舌诊AI集成
        self.print_info("欢迎使用AI舌诊体质评估！")
        self.print_info("舌诊是中医四诊之一，通过分析舌质、舌苔、舌形等特征，可以增强体质辨识精度。")
        
        # 询问是否进行舌诊
        use_tongue_diagnosis = input("\n是否进行AI舌诊分析？(Y/N): ").strip().upper()
        tongue_result = None
        
        if use_tongue_diagnosis in ['Y', 'YES', '是', '确认', '']:
            # 舌诊AI交互流程
            self.print_subsection("AI舌诊分析")
            self.print_info("请准备好舌诊图像，确保光线充足，舌头清晰可见。")
            
            # 模拟图像采集
            image_path = "tongue_sample.jpg"  # 模拟舌诊图像路径
            self.print_info(f"正在加载舌诊图像: {image_path}")
            self.loading_animation(1)
            
            # 初始化舌诊AI
            from constitution_massage import TongueDiagnosisAI
            tongue_ai = TongueDiagnosisAI()
            
            # 分析舌诊图像
            self.print_info("AI正在分析舌象...")
            self.loading_animation(2)
            
            # 获取舌诊结果
            tongue_result = tongue_ai.analyze_tongue_image(image_path)
            
            # 显示舌诊结果
            self.print_subsection("舌诊分析结果")
            self.print_info(f"舌质: {tongue_result['tongue_substance']['type']}")
            self.print_info(f"舌质描述: {tongue_result['tongue_substance']['description']}")
            self.print_info(f"舌苔: {tongue_result['tongue_coating']['type']}")
            self.print_info(f"舌苔描述: {tongue_result['tongue_coating']['description']}")
            self.print_info(f"舌形: {tongue_result['tongue_shape']['type']}")
            self.print_info(f"舌形描述: {tongue_result['tongue_shape']['description']}")
            self.print_info(f"综合结论: {tongue_result['conclusion']}")
            self.print_info(f"分析置信度: {tongue_result['confidence']:.2f}")
            
            input("\n按回车键继续体质评估...")
        
        # 体质评估
        self.print_subsection("体质综合评估")
        self.print_info("正在进行体质评估...")
        self.loading_animation(2)
        
        # 使用舌诊结果增强体质辨识
        assessment_result = simulate_constitution_assessment(tongue_result)
        constitution_type = assessment_result["constitution_type"]
        score = assessment_result["score"]
        recommendations = assessment_result["recommendations"]
        
        # 生成按摩方案
        self.print_info("正在生成专属按摩方案...")
        self.loading_animation(2)
        
        massage_plan = self.plan_generator.generate_massage_plan(constitution_type)
        
        # 保存到用户健康档案
        self.health_manager.save_constitution_assessment(
            self.current_user_id,
            constitution_type.value,
            score,
            recommendations,
            massage_plan,
            tongue_result  # 保存舌诊结果
        )
        
        self.print_subsection("体质评估结果")
        self.print_success(f"体质评估完成！")
        self.print_info(f"您的体质类型: {constitution_type.value}")
        self.print_info(f"体质得分: {score:.1f}")
        
        if tongue_result:
            self.print_info(f"体质辨识方法: AI舌诊 + 体质模型")
            self.print_info(f"舌诊辅助贡献: 提高体质辨识精度约15%")
        else:
            self.print_info(f"体质辨识方法: 体质模型")
        
        # 显示体质详细分析
        self.print_subsection("体质详细分析")
        self.print_info(f"按摩方案重点: {massage_plan['focus']}")
        self.print_info(f"推荐穴位: {', '.join(massage_plan['recommended_acupoints'])}")
        self.print_info(f"推荐手法: {', '.join(massage_plan['recommended_techniques'])}")
        
        # 显示养生建议
        self.print_subsection("养生建议")
        for i, rec in enumerate(recommendations, 1):
            self.print_color(f"{i}. {rec}", 'green')
        
        self.print_info(f"养生茶推荐: {massage_plan['health_advice']['tea_recommendation']}")
        
        # 显示按摩前建议
        self.print_subsection("按摩前建议")
        for advice in massage_plan['health_advice']['before']:
            self.print_color(f"   - {advice}", 'green')
        
        # 询问是否立即执行按摩方案
        confirm = input("\n是否立即执行专属按摩方案？(Y/N): ").strip().upper()
        if confirm in ['Y', 'YES', '是', '确认', '']:
            self._execute_massage_plan(massage_plan)
        
        input("\n按回车键返回主菜单...")
    
    def _generate_massage_plan_from_assessment(self, assessment):
        """从评估结果生成按摩方案"""
        self.print_header()
        self.print_subsection("基于历史体质生成按摩方案")
        
        # 显示历史评估信息
        self.print_info(f"使用历史体质: {assessment['constitution_type']}")
        self.print_info(f"评估日期: {assessment['assessment_date'][:10]}")
        
        # 生成新的按摩方案
        self.print_info("正在生成按摩方案...")
        self.loading_animation(2)
        
        # 转换体质类型字符串为枚举
        constitution_type = ConstitutionType(assessment['constitution_type'])
        massage_plan = self.plan_generator.generate_massage_plan(constitution_type)
        
        # 显示方案信息
        self.print_success(f"按摩方案生成完成！")
        self.print_info(f"按摩方案重点: {massage_plan['focus']}")
        self.print_info(f"推荐穴位: {massage_plan['recommended_acupoints']}")
        self.print_info(f"推荐手法: {massage_plan['recommended_techniques']}")
        
        # 询问是否立即执行
        confirm = input("\n是否立即执行专属按摩方案？(Y/N): ").strip().upper()
        if confirm in ['Y', 'YES', '是', '确认', '']:
            self._execute_massage_plan(massage_plan)
    
    def _execute_massage_plan(self, massage_plan):
        """执行按摩方案（多线程）"""
        self.print_header()
        self.print_subsection("执行按摩方案")
        
        # 显示按摩方案详情
        self.print_info(f"正在执行{massage_plan['constitution_type']}专属按摩方案")
        self.print_info(f"总时长: {massage_plan['total_duration']:.1f}分钟")
        self.print_info(f"力度: {massage_plan['intensity']}")
        
        # 转换按摩方案为MassageAction对象列表
        actions = []
        for action in massage_plan['actions']:
            # 创建按摩动作对象
            start_pos = RobotPosition(
                x=random.uniform(-100, 100),
                y=random.uniform(-100, 100),
                z=random.uniform(100, 1000),
                roll=0.0,
                pitch=0.0,
                yaw=0.0,
                gripper_open=True
            )
            end_pos = RobotPosition(
                x=random.uniform(-100, 100),
                y=random.uniform(-100, 100),
                z=random.uniform(50, 200),
                roll=0.0,
                pitch=0.0,
                yaw=0.0,
                gripper_open=False
            )
            
            massage_action = MassageAction(
                acupoint_name=action['acupoint'],
                start_position=start_pos,
                end_position=end_pos,
                pressure_force=random.uniform(10, 30),  # 随机力度
                duration=action['duration'] * 60,  # 转换为秒
                technique=action['technique'],
                speed=0.1
            )
            actions.append(massage_action)
        
        # 发送执行命令到按摩控制器
        self.controller.robot_interface.execute_massage_sequence(actions)
        
        # 实时显示按摩状态
        self._show_massage_status()
        
        # 显示按摩后建议
        self.print_subsection("按摩后建议")
        for advice in massage_plan['health_advice']['after']:
            self.print_color(f"   - {advice}", 'green')
        
        # 显示养生茶推荐
        self.print_info(f"\n{massage_plan['health_advice']['tea_recommendation']}")
        
        # 保存按摩记录
        massage_record = self.health_manager.save_massage_record(
            self.current_user_id,
            massage_plan['constitution_type'],
            massage_plan['total_duration'],
            massage_plan['intensity'],
            [action['acupoint'] for action in massage_plan['actions']],
            massage_plan['recommended_techniques']
        )
        
        # 智能自适应按摩：收集用户反馈
        self._collect_massage_feedback(massage_plan)
        
        input("\n按摩完成，按回车键返回主菜单...")
    
    def _collect_massage_feedback(self, massage_plan):
        """收集按摩反馈并优化按摩方案"""
        self.print_header()
        self.print_subsection("按摩反馈")
        
        # 询问用户对按摩的整体评价
        self.print_info("请对本次按摩进行评价：")
        feedback_options = [
            "非常满意",
            "满意",
            "一般",
            "不满意",
            "非常不满意"
        ]
        
        self.print_menu("评价选项", feedback_options)
        feedback_choice = self.get_choice("请选择评价编号: ", 1, len(feedback_options))
        if feedback_choice is None:
            return
        
        overall_feedback = feedback_options[feedback_choice - 1]
        
        # 询问用户对力度的反馈
        self.print_info("\n请对按摩力度进行评价：")
        strength_options = [
            "力度太大",
            "力度稍大",
            "力度适中",
            "力度稍小",
            "力度太小"
        ]
        
        self.print_menu("力度选项", strength_options)
        strength_choice = self.get_choice("请选择力度评价编号: ", 1, len(strength_options))
        if strength_choice is None:
            return
        
        strength_feedback = strength_options[strength_choice - 1]
        
        # 询问用户对时长的反馈
        self.print_info("\n请对按摩时长进行评价：")
        duration_options = [
            "时间太长",
            "时间稍长",
            "时间适中",
            "时间稍短",
            "时间太短"
        ]
        
        self.print_menu("时长选项", duration_options)
        duration_choice = self.get_choice("请选择时长评价编号: ", 1, len(duration_options))
        if duration_choice is None:
            return
        
        duration_feedback = duration_options[duration_choice - 1]
        
        # 询问用户其他建议
        other_feedback = input("\n请输入其他建议（可选）: ").strip()
        
        # 整合反馈内容
        feedback_content = {
            "overall": overall_feedback,
            "strength": strength_feedback,
            "duration": duration_feedback,
            "other": other_feedback
        }
        
        # 保存反馈
        self.health_manager.save_feedback(
            self.current_user_id,
            str(feedback_content)
        )
        
        # 基于反馈优化按摩方案
        self._optimize_massage_plan_based_on_feedback(massage_plan, feedback_content)
        
        self.print_success("\n感谢您的反馈！我们已根据您的反馈优化了按摩方案。")
    
    def _optimize_massage_plan_based_on_feedback(self, original_plan, feedback):
        """基于用户反馈优化按摩方案"""
        # 创建优化后的方案
        optimized_plan = original_plan.copy()
        
        # 根据力度反馈调整力度
        strength_feedback = feedback['strength']
        intensity_mapping = {
            "轻柔": 0,
            "中等": 1,
            "适中": 2,
            "较强": 3,
            "强": 4
        }
        
        intensity_reverse_mapping = {
            0: "轻柔",
            1: "中等",
            2: "适中",
            3: "较强",
            4: "强"
        }
        
        current_intensity = original_plan['intensity']
        current_intensity_level = intensity_mapping.get(current_intensity, 2)
        
        if strength_feedback == "力度太大" or strength_feedback == "力度稍大":
            # 降低力度
            new_intensity_level = max(0, current_intensity_level - 1)
            optimized_plan['intensity'] = intensity_reverse_mapping[new_intensity_level]
        elif strength_feedback == "力度太小" or strength_feedback == "力度稍小":
            # 增加力度
            new_intensity_level = min(4, current_intensity_level + 1)
            optimized_plan['intensity'] = intensity_reverse_mapping[new_intensity_level]
        
        # 根据时长反馈调整时长
        duration_feedback = feedback['duration']
        current_duration = original_plan['total_duration']
        
        if duration_feedback == "时间太长" or duration_feedback == "时间稍长":
            # 减少时长10%
            optimized_plan['total_duration'] = max(5, current_duration * 0.9)
        elif duration_feedback == "时间太短" or duration_feedback == "时间稍短":
            # 增加时长10%
            optimized_plan['total_duration'] = min(30, current_duration * 1.1)
        
        # 调整每个动作的时长
        for action in optimized_plan['actions']:
            action['duration'] = optimized_plan['total_duration'] / len(optimized_plan['actions'])
        
        # 保存优化后的方案到用户健康档案
        self.health_manager.save_custom_massage_plan(
            self.current_user_id,
            f"优化后的{original_plan['constitution_type']}按摩方案",
            optimized_plan
        )
        
        # 更新长期计划
        self.health_manager.generate_long_term_plan(self.current_user_id)
    
    def _show_massage_status(self):
        """显示按摩实时状态"""
        """显示按摩实时状态"""
        while self.controller.robot_interface.is_massaging:
            self.print_header()
            self.print_subsection("按摩实时状态")
            
            # 获取当前状态
            status = self.controller.robot_interface.get_status()
            
            self.print_info(f"按摩状态: {'进行中' if status['is_massaging'] else '已完成'}")
            self.print_info(f"当前动作: {status['current_action_index']}/{status['total_actions']}")
            self.print_info(f"是否暂停: {'是' if status['is_paused'] else '否'}")
            self.print_info(f"当前位置: X={status['current_position']['x']:.1f}, Y={status['current_position']['y']:.1f}, Z={status['current_position']['z']:.1f}")
            
            # 显示操作提示
            self.print_subsection("按摩操作")
            self.print_color("按 'P' 暂停/恢复按摩", 'blue')
            self.print_color("按 'S' 停止按摩", 'blue')
            self.print_color("按 'Q' 退出状态监控", 'blue')
            
            # 监听键盘输入
            import msvcrt
            if msvcrt.kbhit():
                key = msvcrt.getch().decode('utf-8').lower()
                if key == 'p':
                    if status['is_paused']:
                        self.controller.robot_interface.resume_massage()
                    else:
                        self.controller.robot_interface.pause_massage()
                elif key == 's':
                    self.controller.robot_interface.stop_massage()
                    break
                elif key == 'q':
                    break
            
            # 检查是否有状态更新
            status_update = self.controller.robot_interface.get_status_update(timeout=0.1)
            if status_update:
                self._handle_status_update(status_update)
            
            time.sleep(0.5)
    
    def _handle_status_update(self, status_update):
        """处理状态更新"""
        status_type = status_update['type']
        data = status_update['data']
        
        if status_type == 'action_started':
            self.print_subsection(f"开始动作 {data['action_index']}/{data['total_actions']}")
            self.print_info(f"穴位: {data['acupoint_name']}")
            self.print_info(f"手法: {data['technique']}")
            self.print_info(f"时长: {data['duration']:.1f}秒")
            self.print_info(f"力度: {data['pressure_force']:.1f}N")
            # 显示穴位功效解读
            self.print_color(f"\n{self.ai_advisor.get_during_massage_advice(data['acupoint_name'])}", 'green')
        elif status_type == 'action_completed':
            self.print_success(f"动作 {data['action_index']}/{data['total_actions']} 完成")
        elif status_type == 'massage_paused':
            self.print_warning("按摩已暂停")
        elif status_type == 'massage_resumed':
            self.print_success("按摩已恢复")
        elif status_type == 'massage_stopped':
            self.print_warning("按摩已停止")
        elif status_type == 'massage_complete':
            self.print_success("按摩已完成")
        elif status_type == 'error':
            self.print_error(f"按摩错误: {data['message']}")
    
    def system_status(self):
        """系统状态"""
        self.print_header()
        self.print_subsection("系统状态")
        
        self.print_info(f"运行模式: {self.controller.mode.value}")
        self.print_info(f"机械臂类型: {self.controller.arm_type.value}")
        self.print_info(f"视觉定位: {'启用' if self.controller.vision_enabled else '禁用'}")
        self.print_info(f"Unity通信: {'启用' if self.controller.use_unity else '禁用'}")
        self.print_info(f"环境类型: {self.controller.current_environment.value}")
        self.print_info(f"系统状态: {'运行中' if self.controller.is_running else '空闲'}")
        self.print_info(f"紧急停止: {'已触发' if self.controller.emergency_stop else '未触发'}")
        
        input("\n按回车键返回主菜单...")
    
    def emergency_stop(self):
        """紧急停止"""
        self.print_header()
        self.print_subsection("紧急停止")
        
        confirm = input("确定要紧急停止系统吗？这将中断所有正在进行的按摩操作。(Y/N): ").strip().upper()
        if confirm in ['Y', 'YES', '是', '确认', '']:
            if self.controller is not None:
                self.controller.emergency_stop_massage()
            else:
                self.print_warning("系统尚未完全初始化，无法执行紧急停止")
        
        input("\n按回车键返回主菜单...")
    
    def custom_massage_plan(self):
        """自定义按摩方案"""
        self.print_header()
        self.print_subsection("自定义按摩方案")
        
        # 选择按摩部位
        parts = ["头部", "肩颈", "背部", "腿部", "手部"]
        self.print_menu("请选择按摩部位", parts)
        part_choice = self.get_choice("\n请选择部位编号: ", 1, len(parts))
        if part_choice is None:
            return
        selected_part = parts[part_choice - 1]
        
        # 选择按摩力度
        intensities = ["轻柔", "中等", "适中", "较强", "自定义"]
        self.print_menu("请选择按摩力度", intensities)
        intensity_choice = self.get_choice("\n请选择力度编号: ", 1, len(intensities))
        if intensity_choice is None:
            return
        
        selected_intensity = intensities[intensity_choice - 1]
        custom_force = 20.0
        
        if selected_intensity == "自定义":
            while True:
                try:
                    custom_force = float(input("请输入自定义力度值 (10-50N): "))
                    if 10 <= custom_force <= 50:
                        selected_intensity = f"自定义({custom_force:.1f}N)"
                        break
                    else:
                        self.print_warning("力度值必须在10-50N之间")
                except ValueError:
                    self.print_warning("无效输入，请输入数字")
        
        # 选择按摩时长
        durations = ["1分钟", "5分钟", "10分钟", "15分钟", "自定义"]
        self.print_menu("请选择按摩时长", durations)
        duration_choice = self.get_choice("\n请选择时长编号: ", 1, len(durations))
        if duration_choice is None:
            return
        
        if durations[duration_choice - 1] == "自定义":
            while True:
                try:
                    custom_duration = float(input("请输入自定义时长（分钟）: "))
                    if custom_duration > 0 and custom_duration <= 60:
                        selected_duration = custom_duration
                        break
                    else:
                        self.print_warning("时长必须在1-60分钟之间")
                except ValueError:
                    self.print_warning("无效输入，请输入数字")
        else:
            selected_duration = float(durations[duration_choice - 1].replace("分钟", ""))
        
        # 选择按摩手法
        techniques = ["按压法", "揉捏法", "推拿法", "轻揉法", "点揉法"]
        self.print_menu("请选择按摩手法", techniques)
        technique_choice = self.get_choice("\n请选择手法编号: ", 1, len(techniques))
        if technique_choice is None:
            return
        selected_technique = techniques[technique_choice - 1]
        
        # 生成自定义方案
        self.print_info("正在生成自定义按摩方案...")
        self.loading_animation(1)
        
        # 部位对应的穴位
        part_acupoints = {
            "头部": ["百会", "风池", "太阳", "印堂", "天柱"],
            "肩颈": ["肩井", "天宗", "肩髃", "大椎", "曲池"],
            "背部": ["大椎", "肺俞", "心俞", "肝俞", "肾俞"],
            "腿部": ["足三里", "三阴交", "太冲", "涌泉", "血海"],
            "手部": ["合谷", "内关", "劳宫", "鱼际", "外关"]
        }
        
        acupoints = part_acupoints[selected_part][:3]  # 每个部位选择3个主要穴位
        
        # 生成按摩动作
        actions = []
        for acupoint in acupoints:
            actions.append({
                "acupoint": acupoint,
                "technique": selected_technique,
                "duration": selected_duration / len(acupoints),
                "intensity": selected_intensity
            })
        
        # 生成完整方案
        custom_plan = {
            "part": selected_part,
            "intensity": selected_intensity,
            "duration": selected_duration,
            "technique": selected_technique,
            "acupoints": acupoints,
            "actions": actions
        }
        
        # 显示方案详情
        self.print_subsection("自定义按摩方案详情")
        self.print_info(f"按摩部位: {selected_part}")
        self.print_info(f"按摩力度: {selected_intensity}")
        self.print_info(f"按摩时长: {selected_duration}分钟")
        self.print_info(f"按摩手法: {selected_technique}")
        self.print_info(f"按摩穴位: {', '.join(acupoints)}")
        
        # 询问是否保存方案
        save_plan = input("\n是否保存该自定义方案？(Y/N): ").strip().upper()
        if save_plan in ['Y', 'YES', '是', '确认', '']:
            plan_name = input("请输入方案名称: ").strip()
            if plan_name:
                self.health_manager.save_custom_massage_plan(
                    self.current_user_id,
                    plan_name,
                    custom_plan
                )
                self.print_success(f"方案 '{plan_name}' 已保存")
        
        # 询问是否执行方案
        execute_plan = input("\n是否立即执行该自定义方案？(Y/N): ").strip().upper()
        if execute_plan in ['Y', 'YES', '是', '确认', '']:
            self._execute_custom_plan(custom_plan)
        
        input("\n按回车键返回主菜单...")
    
    def _execute_custom_plan(self, custom_plan):
        """执行自定义按摩方案（多线程）"""
        self.print_header()
        self.print_subsection("执行自定义按摩方案")
        
        # 显示方案详情
        self.print_info(f"正在执行{custom_plan['part']}自定义按摩方案")
        self.print_info(f"总时长: {custom_plan['duration']:.1f}分钟")
        self.print_info(f"力度: {custom_plan['intensity']}")
        self.print_info(f"手法: {custom_plan['technique']}")
        
        # 显示按摩前建议
        self.print_subsection("按摩前建议")
        for advice in self.ai_advisor.get_before_massage_advice(custom_plan['part']):
            self.print_color(f"   - {advice}", 'green')
        
        input("\n按回车键开始按摩...")
        
        # 转换自定义方案为MassageAction对象列表
        actions = []
        for action in custom_plan['actions']:
            # 创建按摩动作对象
            start_pos = RobotPosition(
                x=random.uniform(-100, 100),
                y=random.uniform(-100, 100),
                z=random.uniform(100, 1000),
                roll=0.0,
                pitch=0.0,
                yaw=0.0,
                gripper_open=True
            )
            end_pos = RobotPosition(
                x=random.uniform(-100, 100),
                y=random.uniform(-100, 100),
                z=random.uniform(50, 200),
                roll=0.0,
                pitch=0.0,
                yaw=0.0,
                gripper_open=False
            )
            
            # 解析力度值
            pressure_force = 20.0  # 默认力度
            intensity_str = action['intensity']
            if "自定义" in intensity_str:
                try:
                    # 从自定义字符串中提取力度值
                    force_str = intensity_str.split('(')[1].split(')')[0].replace('N', '')
                    pressure_force = float(force_str)
                except (IndexError, ValueError):
                    pass
            else:
                # 根据力度等级设置默认值
                intensity_map = {
                    "轻柔": 15.0,
                    "中等": 20.0,
                    "适中": 25.0,
                    "较强": 30.0
                }
                pressure_force = intensity_map.get(intensity_str, 20.0)
            
            massage_action = MassageAction(
                acupoint_name=action['acupoint'],
                start_position=start_pos,
                end_position=end_pos,
                pressure_force=pressure_force,
                duration=action['duration'] * 60,  # 转换为秒
                technique=action['technique'],
                speed=0.1
            )
            actions.append(massage_action)
        
        # 发送执行命令到按摩控制器
        self.controller.robot_interface.execute_massage_sequence(actions)
        
        # 实时显示按摩状态
        self._show_massage_status()
        
        # 显示按摩后建议
        self.print_subsection("按摩后建议")
        for advice in self.ai_advisor.get_after_massage_advice(custom_plan['part']):
            self.print_color(f"   - {advice}", 'green')
        
        # 保存按摩记录
        self.health_manager.save_massage_record(
            self.current_user_id,
            f"自定义按摩-{custom_plan['part']}",
            custom_plan['duration'],
            custom_plan['intensity'],
            custom_plan['acupoints'],
            [custom_plan['technique']]
        )
        
        input("\n按摩完成，按回车键返回主菜单...")
    
    def view_massage_records(self):
        """查看历史按摩记录"""
        self.print_header()
        self.print_subsection("历史按摩记录")
        
        records = self.health_manager.get_massage_records(self.current_user_id)
        if not records:
            self.print_warning("暂无按摩记录")
        else:
            for i, record in enumerate(reversed(records), 1):
                self.print_subsection(f"按摩记录 {i}")
                self.print_info(f"按摩类型: {record['massage_type']}")
                self.print_info(f"按摩日期: {record['massage_date'][:10]}")
                self.print_info(f"按摩时长: {record['duration']:.1f}分钟")
                self.print_info(f"按摩力度: {record['intensity']}")
                self.print_info(f"按摩部位: {record['parts']}")
                self.print_info(f"按摩手法: {record['techniques']}")
                
                # 询问是否重复该按摩
                repeat = input("\n是否重复该按摩？(Y/N): ").strip().upper()
                if repeat in ['Y', 'YES', '是', '确认', '']:
                    # 生成简化的按摩方案
                    simple_plan = {
                        "part": record['parts'][0] if record['parts'] else "整体",
                        "intensity": record['intensity'],
                        "duration": record['duration'],
                        "technique": record['techniques'][0] if record['techniques'] else "按压法",
                        "acupoints": record['parts'],
                        "actions": [{"acupoint": acupoint, "technique": record['techniques'][0] if record['techniques'] else "按压法", "duration": record['duration'] / len(record['parts']), "intensity": record['intensity']} for acupoint in record['parts']]
                    }
                    self._execute_custom_plan(simple_plan)
                    break
        
        input("\n按回车键返回主菜单...")
    
    def meridian_energy_visualization(self):
        """经络能量流动可视化"""
        self.print_header()
        self.print_subsection("经络能量流动可视化")
        
        while True:
            visualization_options = [
                "开始能量流动可视化",
                "查看经络能量报告",
                "模拟气感反馈",
                "优化按摩参数",
                "预测经络阻塞",
                "返回主菜单"
            ]
            
            self.print_menu("经络能量可视化菜单", visualization_options)
            choice = self.get_choice("\n请选择 (1-6): ", 1, 6)
            
            if choice == 1:
                # 开始能量流动可视化
                self.print_info("正在启动经络能量流动可视化...")
                self.loading_animation(2)
                
                # 连接到Unity
                if self.meridian_visualization.connect_to_unity():
                    self.print_success("成功连接到Unity可视化系统")
                else:
                    self.print_warning("无法连接到Unity，将在本地模式下运行")
                
                # 可视化能量流动
                self.meridian_visualization.visualize_energy_flow()
                self.print_success("能量流动可视化已启动")
                
            elif choice == 2:
                # 查看经络能量报告
                self.print_info("正在生成经络能量报告...")
                self.loading_animation(1)
                
                energy_report = self.meridian_visualization.generate_energy_report()
                self.print_subsection("经络能量报告")
                self.print_info(f"总体能量水平: {energy_report['overall_energy_level']:.2f}")
                self.print_info(f"总阻塞点数: {energy_report['blockage_summary']['total_blockage_points']}")
                self.print_info("最阻塞的经络:")
                for meridian, blockage_count in energy_report['blockage_summary']['most_blocked_meridians']:
                    self.print_color(f"   - {meridian}: {blockage_count}个阻塞点", 'red')
                
            elif choice == 3:
                # 模拟气感反馈
                self.print_info("正在模拟气感反馈...")
                self.loading_animation(1)
                
                qi_feedback = self.meridian_visualization.simulate_qi_sensation("百会", {"pressure": 0.5, "frequency": 1.0})
                self.print_subsection("气感反馈结果")
                self.print_info(f"气感强度: {qi_feedback['sensation_strength']:.2f}")
                self.print_info(f"舒适度: {qi_feedback['comfort_level']:.2f}")
                self.print_info(f"力度反馈: {qi_feedback['pressure_feedback']:.2f}")
                self.print_info(f"频率反馈: {qi_feedback['frequency_feedback']:.2f}")
                self.print_info(f"能量流动变化: {qi_feedback['energy_flow_change']:.2f}")
                
            elif choice == 4:
                # 优化按摩参数
                current_params = {"pressure": 0.5, "frequency": 1.0}
                qi_feedback = self.meridian_visualization.simulate_qi_sensation("足三里", current_params)
                optimized_params = self.meridian_visualization.optimize_massage_parameters(current_params, qi_feedback)
                
                self.print_subsection("按摩参数优化")
                self.print_info(f"当前参数: {current_params}")
                self.print_info(f"优化后参数: {optimized_params}")
                
            elif choice == 5:
                # 预测经络阻塞
                self.print_info("正在预测经络阻塞情况...")
                self.loading_animation(1)
                
                blockage_prediction = self.meridian_visualization.predict_blockage({"user_id": self.current_user_id})
                self.print_subsection("经络阻塞预测")
                
                # 找出阻塞程度最高的前5个穴位
                sorted_blockage = sorted(blockage_prediction.items(), key=lambda x: x[1], reverse=True)[:5]
                for acupoint, blockage_degree in sorted_blockage:
                    self.print_color(f"   - {acupoint}: {blockage_degree:.2f}", 'red' if blockage_degree > 0.5 else 'yellow')
                
            elif choice == 6:
                # 返回主菜单
                break
            
            input("\n按回车键继续...")
    
    def adaptive_acupoint_compatibility(self):
        """自适应穴位配伍"""
        self.print_header()
        self.print_subsection("自适应穴位配伍")
        
        while True:
            compatibility_options = [
                "生成个性化穴位组合",
                "查看优化方案",
                "更新治疗反馈",
                "获取最优方案",
                "查看治疗历史",
                "返回主菜单"
            ]
            
            self.print_menu("自适应穴位配伍菜单", compatibility_options)
            choice = self.get_choice("\n请选择 (1-6): ", 1, 6)
            
            if choice == 1:
                # 生成个性化穴位组合
                self.print_info("正在生成个性化穴位组合...")
                
                # 获取用户体质信息
                last_assessment = self.health_manager.get_last_assessment(self.current_user_id)
                constitution_type = last_assessment['constitution_type'] if last_assessment else "平和质"
                
                # 生成穴位组合
                target_effects = ["安神", "理气", "滋阴"]  # 默认功效
                optimized_plans = self.adaptive_acupoint_system.generate_personalized_acupoint_combination(
                    {"constitution_type": constitution_type},
                    target_effects,
                    num_plans=3
                )
                
                self.print_subsection("个性化穴位组合方案")
                for i, plan in enumerate(optimized_plans, 1):
                    self.print_info(f"\n方案 {i}:")
                    self.print_color(f"   穴位组合: {plan['acupoint_set']}", 'green')
                    self.print_info(f"   目标功效: {plan['target_effects']}")
                    self.print_info(f"   方案评分: {plan['plan_score']:.2f}")
                    self.print_info(f"   配伍分数: {plan['compatibility_score']:.2f}")
                
            elif choice == 2:
                # 查看优化方案
                self.print_info("正在查看优化方案...")
                
                # 获取用户体质信息
                last_assessment = self.health_manager.get_last_assessment(self.current_user_id)
                constitution_type = last_assessment['constitution_type'] if last_assessment else "平和质"
                
                # 生成优化方案
                target_effects = ["安神", "理气", "滋阴"]
                optimized_plans = self.adaptive_acupoint_system.generate_personalized_acupoint_combination(
                    {"constitution_type": constitution_type},
                    target_effects,
                    num_plans=3
                )
                
                self.print_subsection("优化方案详情")
                for plan in optimized_plans:
                    self.print_info(f"\n方案ID: {plan['plan_id']}")
                    self.print_color(f"   穴位组合: {plan['acupoint_set']}", 'green')
                    self.print_info(f"   方案评分: {plan['plan_score']:.2f}")
                
            elif choice == 3:
                # 更新治疗反馈
                self.print_info("正在更新治疗反馈...")
                
                # 获取正在进行的治疗
                ongoing_treatments = self.adaptive_acupoint_system.treatment_feedback_manager["ongoing_treatments"]
                if not ongoing_treatments:
                    self.print_warning("没有正在进行的治疗")
                else:
                    self.print_info("正在进行的治疗:")
                    for plan_id, plan in ongoing_treatments.items():
                        self.print_info(f"   - {plan_id}: {plan['acupoint_set']}")
                    
                    # 输入要更新的方案ID
                    plan_id = input("请输入要更新的方案ID: ").strip()
                    if plan_id in ongoing_treatments:
                        # 模拟用户反馈
                        user_feedback = {
                            "comfort_level": 0.8,
                            "effectiveness": 0.75,
                            "symptom_relief": {
                                "失眠": 0.8,
                                "疲劳": 0.7,
                                "头痛": 0.6
                            }
                        }
                        
                        self.adaptive_acupoint_system.update_treatment_feedback(plan_id, user_feedback)
                        self.print_success(f"方案 {plan_id} 的反馈已更新")
                    else:
                        self.print_error("无效的方案ID")
                
            elif choice == 4:
                # 获取最优方案
                self.print_info("正在获取最优方案...")
                self.loading_animation(1)
                
                # 获取用户体质信息
                last_assessment = self.health_manager.get_last_assessment(self.current_user_id)
                constitution_type = last_assessment['constitution_type'] if last_assessment else "平和质"
                
                # 获取最优方案
                optimal_plan = self.adaptive_acupoint_system.get_optimal_plan(
                    {"constitution_type": constitution_type},
                    ["安神", "理气", "滋阴"]
                )
                
                self.print_subsection("最优方案")
                self.print_color(f"穴位组合: {optimal_plan['acupoint_set']}", 'green')
                self.print_info(f"目标功效: {optimal_plan['target_effects']}")
                self.print_info(f"方案评分: {optimal_plan['plan_score']:.2f}")
                self.print_info(f"配伍分数: {optimal_plan['compatibility_score']:.2f}")
                
            elif choice == 5:
                # 查看治疗历史
                self.print_info("正在查看治疗历史...")
                
                treatment_history = self.adaptive_acupoint_system.get_treatment_history(limit=5)
                self.print_subsection("治疗历史")
                
                if not treatment_history:
                    self.print_warning("没有治疗历史记录")
                else:
                    for i, treatment in enumerate(treatment_history, 1):
                        self.print_info(f"\n治疗 {i}:")
                        self.print_color(f"   穴位组合: {treatment['acupoint_set']}", 'green')
                        self.print_info(f"   目标功效: {treatment['target_effects']}")
                        self.print_info(f"   方案评分: {treatment['plan_score']:.2f}")
                
            elif choice == 6:
                # 返回主菜单
                break
            
            input("\n按回车键继续...")
    
    def multi_device_management(self):
        """多设备管理"""
        self.print_header()
        self.print_subsection("多设备管理")
        
        # 导入多设备控制模块
        try:
            from multi_device_controller import MultiDeviceServer, WebServer
        except ImportError:
            self.print_error("无法导入多设备控制模块，请确保 multi_device_controller.py 文件存在")
            input("\n按回车键返回主菜单...")
            return
        
        multi_device_server = None
        web_server = None
        
        while True:
            self.print_header()
            self.print_subsection("多设备管理")
            
            # 显示当前服务器状态
            server_status = "未运行"
            if multi_device_server and multi_device_server.is_running:
                server_status = "运行中"
            
            self.print_info(f"当前服务器状态: {server_status}")
            
            # 显示子菜单
            sub_menu_options = [
                "启动多设备服务器",
                "停止多设备服务器",
                "查看连接设备",
                "返回主菜单"
            ]
            
            self.print_menu("多设备管理子菜单", sub_menu_options)
            
            choice = self.get_choice("请选择操作编号: ", 1, len(sub_menu_options))
            if choice is None:
                continue
            
            if choice == 1:
                # 启动多设备服务器
                if multi_device_server and multi_device_server.is_running:
                    self.print_warning("服务器已经在运行中")
                else:
                    self.print_info("正在启动多设备服务器...")
                    self.loading_animation(2)
                    
                    # 启动多设备服务器和Web服务器
                    multi_device_server = MultiDeviceServer()
                    web_server = WebServer(multi_device_server=multi_device_server)
                    
                    # 使用线程启动服务器，避免阻塞主程序
                    import threading
                    
                    def start_servers():
                        web_server.start()
                        multi_device_server.start()
                    
                    server_thread = threading.Thread(target=start_servers, daemon=True)
                    server_thread.start()
                    
                    self.print_success("多设备服务器已启动")
                    self.print_info("Web界面访问地址: http://localhost:8080")
                    self.print_info("设备连接端口: 8899")
                
                input("\n按回车键继续...")
            
            elif choice == 2:
                # 停止多设备服务器
                if multi_device_server and multi_device_server.is_running:
                    self.print_info("正在停止多设备服务器...")
                    self.loading_animation(2)
                    
                    if web_server:
                        web_server.stop()
                    multi_device_server.stop()
                    
                    self.print_success("多设备服务器已停止")
                else:
                    self.print_warning("服务器尚未运行")
                
                input("\n按回车键继续...")
            
            elif choice == 3:
                # 查看连接设备
                if multi_device_server and multi_device_server.is_running:
                    devices = multi_device_server.get_device_list()
                    if devices:
                        self.print_subsection("已连接设备")
                        for i, device in enumerate(devices, 1):
                            self.print_info(f"设备 {i}:")
                            self.print_info(f"  设备ID: {device['device_id']}")
                            self.print_info(f"  状态: {device['status']}")
                            self.print_info(f"  IP地址: {device['address'][0]}:{device['address'][1]}")
                            self.print_info(f"  最后活跃: {device['last_heartbeat']}")
                    else:
                        self.print_warning("当前没有在线设备")
                else:
                    self.print_warning("服务器尚未运行")
                
                input("\n按回车键继续...")
            
            elif choice == 4:
                # 返回主菜单
                break
    
    def tcm_health_portrait(self):
        """中医健康画像功能"""
        self.print_header()
        self.print_subsection("中医健康画像")
        
        # 导入中医健康画像模块
        try:
            from tcm_health_portrait import (
                TCMHealthPortraitManager,
                Region,
                SubhealthIndex,
                DigitalDiagnosisResults,
                TongueDiagnosisResult,
                FaceDiagnosisResult,
                ComputerVisionDiagnosis,
                VoiceEmotionRecognition,
                SmartPulseDiagnosis
            )
        except ImportError as e:
            self.print_error(f"无法导入中医健康画像模块: {e}")
            input("\n按回车键返回主菜单...")
            return
        
        # 创建健康画像管理器
        portrait_manager = TCMHealthPortraitManager()
        
        while True:
            self.print_header()
            self.print_subsection("中医健康画像")
            
            # 显示子菜单
            sub_menu_options = [
                "创建/查看个人健康画像",
                "分析体质演变趋势",
                "预测未来体质变化",
                "生成个性化健康建议",
                "返回主菜单"
            ]
            
            self.print_menu("健康画像功能", sub_menu_options)
            
            choice = self.get_choice("请选择功能编号: ", 1, len(sub_menu_options))
            if choice is None:
                continue
            
            if choice == 1:
                # 创建/查看个人健康画像
                self._create_view_health_portrait(portrait_manager)
            elif choice == 2:
                # 分析体质演变趋势
                self._analyze_constitution_evolution(portrait_manager)
            elif choice == 3:
                # 预测未来体质变化
                self._predict_future_constitution(portrait_manager)
            elif choice == 4:
                # 生成个性化健康建议
                self._generate_health_recommendations(portrait_manager)
            elif choice == 5:
                # 返回主菜单
                break
    
    def _create_view_health_portrait(self, portrait_manager):
        """创建或查看健康画像"""
        self.print_header()
        self.print_subsection("创建/查看健康画像")
        
        # 获取用户ID
        user_id = input("请输入用户ID (默认: current_user): ").strip() or "current_user"
        
        # 检查是否已有健康画像
        portrait = portrait_manager.get_portrait(user_id)
        
        if portrait:
            self.print_success(f"已找到用户 {user_id} 的健康画像")
            self.print_info(f"年龄: {portrait.basic_info.get('age', '未知')}")
            self.print_info(f"性别: {portrait.basic_info.get('gender', '未知')}")
            self.print_info(f"地域: {portrait.basic_info.get('region', '未知')}")
            self.print_info(f"诊断记录数量: {len(portrait.diagnosis_history)}")
            self.print_info(f"体质演变记录: {len(portrait.constitution_evolution)}")
        else:
            self.print_warning(f"未找到用户 {user_id} 的健康画像，将创建新画像")
            
            # 获取用户基本信息
            age = input("请输入年龄: ").strip()
            gender = input("请输入性别 (男/女): ").strip()
            region = input("请输入地域 (北方/南方/东方/西方/东北/西北/东南/西南/中原): ").strip() or "中原"
            occupation = input("请输入职业: ").strip() or "未知"
            
            # 创建用户基本信息
            basic_info = {
                "age": int(age) if age.isdigit() else 0,
                "gender": gender,
                "region": region,
                "occupation": occupation
            }
            
            # 创建健康画像
            portrait = portrait_manager.create_portrait(user_id, basic_info)
            self.print_success(f"成功创建用户 {user_id} 的健康画像")
        
        input("\n按回车键返回...")
    
    def _analyze_constitution_evolution(self, portrait_manager):
        """分析体质演变趋势"""
        self.print_header()
        self.print_subsection("分析体质演变趋势")
        
        # 获取用户ID
        user_id = input("请输入用户ID (默认: current_user): ").strip() or "current_user"
        
        # 获取健康画像
        portrait = portrait_manager.get_portrait(user_id)
        
        if not portrait:
            self.print_error(f"未找到用户 {user_id} 的健康画像")
            input("\n按回车键返回...")
            return
        
        if len(portrait.constitution_evolution) < 2:
            self.print_warning("体质记录不足，无法分析演变趋势")
            input("\n按回车键返回...")
            return
        
        # 分析体质演变
        constitution_analysis = portrait.analyze_constitution_evolution()
        
        self.print_subsection("体质演变分析结果")
        self.print_info(f"趋势类型: {'稳定' if constitution_analysis['trend'] == 'stable' else '变化'}")
        self.print_info(f"稳定性评分: {constitution_analysis['stability_score']:.2f}")
        self.print_info(f"变化次数: {constitution_analysis['change_count']}")
        
        self.print_subsection("历史体质记录")
        for i, record in enumerate(constitution_analysis['evolution_history'], 1):
            self.print_info(f"{i}. {record['constitution_type']} (日期: {record['timestamp'][:10]}, 季节: {record['season']})")
        
        input("\n按回车键返回...")
    
    def _predict_future_constitution(self, portrait_manager):
        """预测未来体质变化"""
        self.print_header()
        self.print_subsection("预测未来体质变化")
        
        # 获取用户ID
        user_id = input("请输入用户ID (默认: current_user): ").strip() or "current_user"
        
        # 获取健康画像
        portrait = portrait_manager.get_portrait(user_id)
        
        if not portrait:
            self.print_error(f"未找到用户 {user_id} 的健康画像")
            input("\n按回车键返回...")
            return
        
        # 预测未来体质
        prediction = portrait.predict_future_constitution()
        
        self.print_subsection("未来体质预测结果")
        if prediction['predicted_constitution']:
            self.print_info(f"预测体质: {prediction['predicted_constitution']}")
            self.print_info(f"预测置信度: {prediction['confidence']:.2f}")
            self.print_info(f"预测周期: {prediction['prediction_horizon']}个月")
            self.print_info(f"预测依据: {prediction['message']}")
        else:
            self.print_warning(prediction['message'])
        
        input("\n按回车键返回...")
    
    def _generate_health_recommendations(self, portrait_manager):
        """生成个性化健康建议"""
        self.print_header()
        self.print_subsection("生成个性化健康建议")
        
        # 获取用户ID
        user_id = input("请输入用户ID (默认: current_user): ").strip() or "current_user"
        
        # 获取健康画像
        portrait = portrait_manager.get_portrait(user_id)
        
        if not portrait:
            self.print_error(f"未找到用户 {user_id} 的健康画像")
            input("\n按回车键返回...")
            return
        
        if not portrait.constitution_evolution:
            self.print_warning("无体质记录，无法生成健康建议")
            input("\n按回车键返回...")
            return
        
        # 生成健康建议
        recommendations = portrait.generate_health_recommendations()
        
        self.print_subsection("个性化健康建议")
        self.print_info(f"季节: {recommendations['season']}")
        self.print_info(f"节气: {recommendations['solar_term']}")
        self.print_info(f"当前体质: {recommendations['constitution_type']}")
        
        self.print_subsection("饮食建议")
        for advice in recommendations['diet_recommendations']:
            self.print_color(f"   - {advice}", 'green')
        
        self.print_subsection("运动建议")
        for advice in recommendations['exercise_recommendations']:
            self.print_color(f"   - {advice}", 'green')
        
        self.print_subsection("生活方式建议")
        for advice in recommendations['lifestyle_recommendations']:
            self.print_color(f"   - {advice}", 'green')
        
        self.print_subsection("按摩建议")
        for advice in recommendations['massage_recommendations']:
            self.print_color(f"   - {advice}", 'green')
        
        input("\n按回车键返回...")
    
    def exit_system(self):
        """退出系统"""
        self.print_header()
        self.print_subsection("退出系统")
        
        confirm = input("确定要退出系统吗？(Y/N): ").strip().upper()
        if confirm in ['Y', 'YES', '是', '确认', '']:
            if self.controller is not None:
                self.controller.shutdown_system()
            self.print_success("系统已安全关闭")
            input("\n按回车键退出...")
            exit()
    
    def run(self):
        """运行交互界面"""
        if not self.is_initialized:
            self.initialize_system()
        
        if self.is_initialized:
            self.main_menu()
        else:
            self.print_error("系统初始化失败，无法运行")


if __name__ == "__main__":
    interface = EnhancedInteractiveInterface()
    try:
        interface.run()
    except KeyboardInterrupt:
        interface.print_header()
        interface.print_subsection("紧急停止")
        interface.print_warning("检测到Ctrl+C，正在紧急停止系统...")
        interface.controller.emergency_stop_massage()
        interface.print_success("系统已安全停止")
        input("\n按回车键退出...")
        exit()
