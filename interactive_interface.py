#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医智能按摩系统 - 交互式界面
"""

import os
import sys
import time
from 机械按摩控制器 import (
    RoboticMassageController, 
    MassageMode, 
    RobotArmType, 
    DetectionMethod,
    ConstitutionType
)

class InteractiveInterface:
    """交互式界面类"""
    
    def __init__(self):
        self.controller = None
        self.is_initialized = False
    
    def clear_screen(self):
        """清屏"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self):
        """打印标题"""
        self.clear_screen()
        print("=" * 60)
        print("🏥 中医智能按摩系统")
        print("📱 上医智能中医按摩控制器")
        print("=" * 60)
    
    def print_menu(self, title, options):
        """打印菜单"""
        print(f"\n{title}:")
        for i, option in enumerate(options, 1):
            print(f"{i}. {option}")
    
    def get_choice(self, prompt, min_val, max_val):
        """获取用户选择"""
        while True:
            try:
                choice = input(prompt).strip()
                if not choice:
                    return None
                choice = int(choice)
                if min_val <= choice <= max_val:
                    return choice
                else:
                    print(f"❌ 无效选择，请输入 {min_val}-{max_val} 之间的数字")
            except ValueError:
                print(f"❌ 无效输入，请输入数字")
    
    def initialize_system(self):
        """初始化系统"""
        self.print_header()
        print("🔄 正在初始化系统...\n")
        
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
        
        # 如果是实际机械手模式，强制禁用Unity通信
        if mode == MassageMode.REAL_ROBOT:
            use_unity = False
            print("⚠️ 实际机械手模式下自动禁用Unity通信")
        
        # 创建控制器
        self.controller = RoboticMassageController(
            mode=mode, 
            arm_type=arm_type,
            vision_enabled=True,
            detection_method=detection_method,
            use_unity=use_unity
        )
        
        # 初始化系统
        if self.controller.initialize_system():
            print("\n✅ 系统初始化成功")
            self.is_initialized = True
        else:
            print("\n❌ 系统初始化失败")
            self.is_initialized = False
        
        input("\n按回车键继续...")
    
    def main_menu(self):
        """主菜单"""
        while True:
            self.print_header()
            
            menu_options = [
                "全身按摩",
                "局部按摩",
                "专业按摩套装",
                "AI养生咨询",
                "体质评估",
                "查看系统状态",
                "紧急停止",
                "退出系统"
            ]
            
            self.print_menu("主菜单", menu_options)
            
            choice = self.get_choice("\n请选择 (1-8): ", 1, 8)
            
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
                self.system_status()
            elif choice == 7:
                self.emergency_stop()
            elif choice == 8:
                self.exit_system()
                break
    
    def full_body_massage(self):
        """全身按摩"""
        self.print_header()
        print("🎯 全身按摩")
        print("-" * 30)
        
        sequence = self.controller.sequence_generator.generate_basic_massage_sequence(
            ["百会", "风池", "肩井", "大椎", "肺俞", "肾俞", "足三里", "三阴交"]
        )
        
        print(f"📋 生成了 {len(sequence)} 个按摩动作")
        print(f"⏱️ 预计总时长: {sum(action.duration for action in sequence):.1f}秒")
        
        confirm = input("\n是否开始按摩？(Y/N): ").strip().upper()
        if confirm in ['Y', 'YES', '是', '确认']:
            self.controller.execute_massage_sequence(sequence)
        
        input("\n按回车键返回主菜单...")
    
    def local_massage(self):
        """局部按摩"""
        self.print_header()
        print("🎯 局部按摩")
        print("-" * 30)
        
        regions = ["头部", "肩颈", "背部", "腹部", "腿部", "手部"]
        self.print_menu("可按摩部位", regions)
        
        region_choice = self.get_choice("\n请选择部位编号: ", 1, len(regions))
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
        
        print(f"\n📍 已选择: {selected_region}")
        print(f"📋 生成了 {len(sequence)} 个按摩动作")
        print(f"⏱️ 预计总时长: {sum(action.duration for action in sequence):.1f}秒")
        
        confirm = input("\n是否开始按摩？(Y/N): ").strip().upper()
        if confirm in ['Y', 'YES', '是', '确认']:
            self.controller.execute_massage_sequence(sequence)
        
        input("\n按回车键返回主菜单...")
    
    def specialty_massage(self):
        """专业按摩套装"""
        self.print_header()
        print("🎯 专业按摩套装")
        print("-" * 30)
        
        packages = [
            "肩颈保健",
            "睡眠调理",
            "通用保健"
        ]
        
        self.print_menu("可用专业按摩套装", packages)
        
        choice = self.get_choice("\n请选择套装编号: ", 1, len(packages))
        selected_package = packages[choice - 1]
        
        sequence = self.controller.sequence_generator.create_specialty_massage_sequence(selected_package)
        
        print(f"\n📦 已选择: {selected_package}")
        print(f"📋 生成了 {len(sequence)} 个按摩动作")
        print(f"⏱️ 预计总时长: {sum(action.duration for action in sequence):.1f}秒")
        
        confirm = input("\n是否开始按摩？(Y/N): ").strip().upper()
        if confirm in ['Y', 'YES', '是', '确认']:
            self.controller.execute_massage_sequence(sequence)
        
        input("\n按回车键返回主菜单...")
    
    def ai_consultation(self):
        """AI养生咨询"""
        self.print_header()
        print("🎯 AI养生咨询")
        print("-" * 30)
        print("💬 你可以向AI咨询养生知识，例如:")
        print("   - 春季养生建议")
        print("   - 不同部位的最佳按摩时间")
        print("   - 平和质适合什么按摩")
        print("   - 输入 '退出' 返回主菜单\n")
        
        while True:
            question = input("你: ").strip()
            if question.lower() in ['退出', 'exit', 'q', 'quit']:
                break
            
            if not question:
                continue
            
            response = self.controller.ai_dialog_manager.generate_response(question)
            print(f"AI: {response}\n")
    
    def constitution_assessment(self):
        """体质评估"""
        self.print_header()
        print("🎯 体质评估")
        print("-" * 30)
        print("📋 体质评估功能正在开发中...")
        print("\n支持的体质类型:")
        for i, constitution in enumerate(ConstitutionType, 1):
            print(f"   {i}. {constitution.value}")
        
        input("\n按回车键返回主菜单...")
    
    def system_status(self):
        """系统状态"""
        self.print_header()
        print("🎯 系统状态")
        print("-" * 30)
        
        print(f"📱 运行模式: {self.controller.mode.value}")
        print(f"🤖 机械臂类型: {self.controller.arm_type.value}")
        print(f"👁️ 视觉定位: {'启用' if self.controller.vision_enabled else '禁用'}")
        print(f"🤝 Unity通信: {'启用' if self.controller.use_unity else '禁用'}")
        print(f"🏠 环境类型: {self.controller.current_environment.value}")
        print(f"🔋 系统状态: {'运行中' if self.controller.is_running else '空闲'}")
        print(f"🛑 紧急停止: {'已触发' if self.controller.emergency_stop else '未触发'}")
        
        input("\n按回车键返回主菜单...")
    
    def emergency_stop(self):
        """紧急停止"""
        self.print_header()
        print("🆘 紧急停止")
        print("-" * 30)
        
        confirm = input("确定要紧急停止系统吗？这将中断所有正在进行的按摩操作。(Y/N): ").strip().upper()
        if confirm in ['Y', 'YES', '是', '确认']:
            self.controller.emergency_stop_massage()
        
        input("\n按回车键返回主菜单...")
    
    def exit_system(self):
        """退出系统"""
        self.print_header()
        print("🛑 正在退出系统...")
        
        self.controller.shutdown_system()
        print("✅ 系统已安全关闭")
        
        input("\n按回车键退出...")
    
    def run(self):
        """运行交互界面"""
        if not self.is_initialized:
            self.initialize_system()
        
        if self.is_initialized:
            self.main_menu()
        else:
            print("❌ 系统初始化失败，无法运行")


if __name__ == "__main__":
    interface = InteractiveInterface()
    interface.run()
