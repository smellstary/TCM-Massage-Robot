#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医按摩机器人优化系统 - 综合演示
Integrated Optimization System Demo
"""

import time
import sys
from typing import Dict, List, Optional

# 导入优化模块
from 增强版视觉定位系统 import (
    EnhancedVisionPositioningSystem,
    DetectionMethod,
    BodyPosture
)
from 增强版力度控制与舒适度系统 import (
    EnhancedForceControlSystem,
    UserFeedback,
    FeedbackType,
    ComfortLevel,
    PressureReading,
    BiometricData
)
from 增强版残障人士支持系统 import (
    EnhancedDisabilitySupportSystem,
    DisabilityType,
    AccessibilityMessage,
    OutputMode
)


class IntegratedOptimizedMassageSystem:
    """综合优化按摩系统"""
    
    def __init__(self):
        print("="*70)
        print("      🤖 中医按摩机器人优化系统 - 综合演示")
        print("="*70)
        print()
        
        # 初始化各个子系统
        print("🔧 正在初始化子系统...")
        
        # 1. 视觉定位系统
        self.vision_system = EnhancedVisionPositioningSystem(DetectionMethod.SIMULATION)
        print("   ✅ 视觉定位系统已初始化")
        
        # 2. 力度控制系统
        self.force_system = EnhancedForceControlSystem()
        print("   ✅ 力度控制系统已初始化")
        
        # 3. 残障支持系统
        self.disability_system = EnhancedDisabilitySupportSystem()
        print("   ✅ 残障支持系统已初始化")
        
        # 系统状态
        self.current_user_id: Optional[str] = None
        self.current_acupoint: Optional[str] = None
        self.current_technique: str = "揉按"
        self.is_running: bool = False
        
        print()
        print("✅ 所有子系统初始化完成！")
        print()
    
    def setup_new_user(self, user_id: str, 
                      disability_types: Optional[List[DisabilityType]] = None,
                      age: int = 30,
                      weight: float = 65.0,
                      waist: float = 75.0):
        """设置新用户"""
        print("="*70)
        print(f"👤 设置用户: {user_id}")
        print("="*70)
        
        self.current_user_id = user_id
        
        # 1. 设置残障支持档案（如果需要）
        if disability_types:
            print("\n📋 步骤1：创建无障碍档案")
            self.disability_system.create_user_profile(user_id, disability_types)
            self.disability_system.load_user_profile(user_id)
            self.disability_system.start_output_processing()
        
        # 2. 初始化视觉定位
        print("\n📷 步骤2：人体检测与穴位定位")
        self.vision_system.initialize_camera()
        
        # 检测人体
        body_metrics = self.vision_system.detect_human_body({
            'height': 1600 + age * 2,  # 模拟身高
            'waist': waist
        })
        
        # 估计体型
        body_shape = self.vision_system.estimate_body_shape(
            waist_circumference=waist,
            weight=weight,
            age=age
        )
        
        # 校准穴位
        acupoints = ["百会", "风池", "大椎", "足三里", "合谷", "中脘", "气海"]
        calibration_results = self.vision_system.calibrate_acupoints(
            acupoints,
            enable_dual_confirmation=True
        )
        
        # 保存个体化参数
        self.vision_system.save_individual_parameters(user_id)
        
        # 3. 初始化舒适度档案
        print("\n🎛️  步骤3：初始化舒适度档案")
        comfort_profile = self.force_system.load_or_create_profile(user_id)
        
        # 设置初始按摩上下文
        self.force_system.set_current_context(
            acupoint=acupoints[0],
            technique=self.current_technique,
            body_part="全身"
        )
        
        # 显示校准报告
        print("\n📊 校准报告")
        print("-"*70)
        self.vision_system.display_calibration_report()
        
        print()
        print(f"✅ 用户 {user_id} 设置完成！")
        print()
    
    def start_massage_demo(self, acupoints: Optional[List[str]] = None):
        """开始按摩演示"""
        if acupoints is None:
            acupoints = ["足三里", "合谷", "中脘", "气海"]
        
        print("="*70)
        print("💆 开始按摩演示")
        print("="*70)
        print()
        
        self.is_running = True
        
        # 发送欢迎消息
        if self.current_user_id and self.disability_system.current_profile:
            welcome_msg = AccessibilityMessage(
                content="欢迎使用中医按摩机器人，现在开始按摩",
                priority=2
            )
            self.disability_system.send_message(welcome_msg)
        
        # 按摩循环
        for i, acupoint in enumerate(acupoints):
            if not self.is_running:
                break
            
            print(f"\n{'─'*70}")
            print(f"📍 第 {i+1}/{len(acupoints)} 个穴位: {acupoint}")
            print(f"{'─'*70}")
            
            self.current_acupoint = acupoint
            
            # 获取校准后的穴位位置
            position = self.vision_system.get_calibrated_acupoint(acupoint)
            if position:
                print(f"   穴位位置: {position}")
            
            # 更新力度控制系统上下文
            self.force_system.set_current_context(
                acupoint=acupoint,
                technique=self.current_technique,
                body_part="腿部" if acupoint == "足三里" else "其他"
            )
            
            # 获取推荐压力
            recommended_pressure = self.force_system.get_recommended_pressure()
            print(f"   推荐力度: {recommended_pressure:.1%}")
            
            # 更新残障支持系统状态
            if self.current_user_id:
                self.disability_system.send_massage_status(
                    acupoint=acupoint,
                    technique=self.current_technique,
                    pressure=recommended_pressure
                )
            
            # 模拟按摩过程
            print(f"   💆 正在使用 {self.current_technique} 按摩 {acupoint}...")
            
            # 模拟压力传感器数据
            for t in range(5):
                pressure = recommended_pressure + (t - 2) * 0.05
                pressure = max(0.1, min(0.9, pressure))
                
                reading = PressureReading(
                    timestamp=time.time(),
                    pressure=pressure,
                    position=position or (0, 0, 0),
                    sensor_id="sensor_01"
                )
                self.force_system.update_pressure_reading(reading)
                
                time.sleep(0.2)
            
            # 模拟用户反馈
            print(f"   💬 模拟用户反馈...")
            feedback_type = FeedbackType.EXPLICIT
            
            # 随机生成一些反馈
            import random
            feedback_options = [
                (ComfortLevel.COMFORTABLE, 0.05, "很舒服"),
                (ComfortLevel.NEUTRAL, 0.0, "一般"),
                (ComfortLevel.UNCOMFORTABLE, -0.1, "有点重"),
            ]
            comfort, adjustment, comment = random.choice(feedback_options)
            
            feedback = UserFeedback(
                feedback_type=feedback_type,
                comfort_level=comfort,
                pressure_adjustment=adjustment,
                comments=comment,
                acupoint=acupoint,
                technique=self.current_technique
            )
            
            self.force_system.process_feedback(feedback)
            print(f"   反馈: {comment}")
            
            # 模拟生物特征数据（放松状态）
            if comfort == ComfortLevel.COMFORTABLE:
                bio_data = BiometricData(
                    heart_rate=72,
                    heart_rate_variability=60,
                    skin_conductance=3,
                    muscle_tension=2,
                    facial_expression="relaxed"
                )
                self.force_system.update_biometric_data(bio_data)
            
            # 短暂停顿
            time.sleep(0.5)
        
        print()
        print("="*70)
        print("✅ 按摩演示完成！")
        print("="*70)
        print()
        
        # 显示系统状态报告
        self.display_system_report()
    
    def display_system_report(self):
        """显示系统状态报告"""
        print("\n📋 系统状态报告")
        print("="*70)
        
        # 视觉定位系统
        print("\n🎯 视觉定位系统状态:")
        vision_status = self.vision_system.get_system_status()
        print(f"   摄像头激活: {vision_status['camera_active']}")
        print(f"   检测方法: {vision_status['detection_method']}")
        print(f"   校准穴位: {vision_status['calibrated_acupoints']}")
        
        # 力度控制系统
        print("\n🎛️  力度控制系统状态:")
        force_report = self.force_system.get_system_report()
        print(f"   当前压力: {force_report['control_state']['current_pressure']:.1%}")
        print(f"   目标压力: {force_report['control_state']['target_pressure']:.1%}")
        print(f"   稳定性: {force_report['control_state']['stability_score']:.1%}")
        
        # 残障支持系统
        print("\n♿ 残障支持系统状态:")
        if self.current_user_id and self.current_user_id in self.disability_system.user_profiles:
            profile = self.disability_system.user_profiles[self.current_user_id]
            print(f"   用户ID: {profile.user_id}")
            print(f"   残障类型: {[dt.value for dt in profile.disability_types]}")
            print(f"   输入模式: {[im.value for im in profile.preferred_input_modes]}")
            print(f"   输出模式: {[om.value for om in profile.preferred_output_modes]}")
        
        print()
        print("="*70)
    
    def save_all_data(self):
        """保存所有数据"""
        if not self.current_user_id:
            print("⚠️ 没有当前用户，无法保存")
            return
        
        print("\n💾 正在保存用户数据...")
        
        # 保存视觉定位参数
        self.vision_system.save_individual_parameters(self.current_user_id)
        
        # 保存舒适度档案
        self.force_system.save_profile(self.current_user_id)
        
        # 保存无障碍档案
        self.disability_system.save_profile(self.current_user_id)
        
        print("✅ 所有数据保存完成！")
    
    def cleanup(self):
        """清理资源"""
        print("\n🔄 正在清理资源...")
        
        # 停止输出处理
        self.disability_system.stop_output_processing()
        
        print("✅ 清理完成！")


def main():
    """主演示函数"""
    print()
    print("🎊 欢迎使用中医按摩机器人优化系统 🎊")
    print()
    
    # 创建综合系统
    system = IntegratedOptimizedMassageSystem()
    
    try:
        # 演示1：普通用户
        print("\n" + "="*70)
        print("📋 演示1：普通用户（无障碍）")
        print("="*70)
        system.setup_new_user(
            user_id="demo_user_001",
            age=35,
            weight=70.0,
            waist=80.0
        )
        system.start_massage_demo(["足三里", "合谷", "中脘"])
        system.save_all_data()
        
        # 演示2：视觉障碍用户
        print("\n" + "="*70)
        print("📋 演示2：视觉障碍用户（语音+盲文支持）")
        print("="*70)
        system.setup_new_user(
            user_id="demo_visual_001",
            disability_types=[DisabilityType.VISUAL_IMPAIRMENT],
            age=40,
            weight=65.0,
            waist=75.0
        )
        system.start_massage_demo(["足三里", "气海"])
        system.save_all_data()
        
        # 演示3：听觉障碍用户
        print("\n" + "="*70)
        print("📋 演示3：听觉障碍用户（手语+震动支持）")
        print("="*70)
        system.setup_new_user(
            user_id="demo_hearing_001",
            disability_types=[DisabilityType.HEARING_IMPAIRMENT],
            age=28,
            weight=60.0,
            waist=70.0
        )
        system.start_massage_demo(["合谷", "百会"])
        system.save_all_data()
        
        # 完成
        print()
        print("="*70)
        print("🎉 所有演示完成！")
        print("="*70)
        print()
        print("📊 优化功能总结:")
        print("   ✅ 穴位定位与个体差异适配（敏感区域双重确认）")
        print("   ✅ 力度控制与舒适度个性化（实时反馈闭环）")
        print("   ✅ 残障人士支持（盲文、语音、手语接口）")
        print()
    
    except KeyboardInterrupt:
        print("\n\n⏹️  用户中断演示")
    except Exception as e:
        print(f"\n❌ 演示过程出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 清理资源
        system.cleanup()


if __name__ == "__main__":
    main()
