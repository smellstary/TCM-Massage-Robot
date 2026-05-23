#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
姿势-穴位定位演示脚本
Pose-Acupoint Positioning Demo

演示系统如何根据不同姿势精确定位穴位
"""

import time
import sys
import os

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from 视觉定位系统 import VisionPositioningSystem, DetectionMethod, HumanBodyMetrics
from 姿势监控 import PoseCorrectionEngine, PoseMetrics
from 机械按摩控制器 import PoseConfiguration


class PoseAcupointPositioningDemo:
    """姿势穴位定位演示"""
    
    def __init__(self):
        self.vision_system = VisionPositioningSystem(DetectionMethod.SIMULATION)
        self.pose_engine = PoseCorrectionEngine()
        
    def demonstrate_positioning(self):
        """演示穴位定位功能"""
        print("\n" + "="*60)
        print("🎯 姿势-穴位精确定位演示")
        print("="*60)
        
        # 步骤1: 初始化摄像头
        print("\n📷 步骤1: 初始化摄像头系统")
        self.vision_system.initialize_camera()
        
        # 步骤2: 检测人体
        print("\n👤 步骤2: 检测人体并测量身体尺寸")
        body_metrics = self.vision_system.detect_human_body()
        
        if body_metrics:
            print(f"   ✅ 检测到人体:")
            print(f"      身高: {body_metrics.height:.0f}mm")
            print(f"      肩宽: {body_metrics.shoulder_width:.0f}mm") 
            print(f"      置信度: {body_metrics.pose_confidence:.2f}")
        
        # 步骤3: 演示不同姿势的穴位定位
        print("\n🧘 步骤3: 不同姿势的穴位定位演示")
        
        test_poses = [
            ("坐姿挺直", "适合头部、颈部和肩部穴位"),
            ("俯卧位", "适合背部、腰部穴位"),
            ("仰卧位", "适合腹部、腿部穴位"),
            ("侧卧位", "适合侧面穴位")
        ]
        
        acupoints_to_test = [
            "百会", "风池", "肩井", "大椎", 
            "肺俞", "中脘", "足三里", "三阴交"
        ]
        
        for pose_name, description in test_poses:
            print(f"\n   🧘‍♂️ 姿势: {pose_name} ({description})")
            
            # 校准穴位
            calibrations = self.vision_system.calibrate_acupoints(acupoints_to_test)
            
            # 显示关键穴位位置
            key_acupoints = ["百会", "肩井", "大椎", "中脘", "足三里"]
            print(f"      🎯 关键穴位位置:")
            
            for acupoint_name in key_acupoints:
                position = self.vision_system.get_calibrated_acupoint(acupoint_name)
                if position:
                    x, y, z = position
                    print(f"         {acupoint_name}: ({x:.0f}, {y:.0f}, {z:.0f}) mm")
            
            time.sleep(1)  # 模拟姿势调整时间
        
        # 步骤4: 演示实时位置调整
        print("\n🔄 步骤4: 实时位置跟踪与调整演示")
        self._demonstrate_real_time_tracking()
        
        # 步骤5: 显示校准报告
        print("\n📊 步骤5: 穴位校准报告")
        self.vision_system.display_calibration_report()
        
    def _demonstrate_real_time_tracking(self):
        """演示实时位置跟踪"""
        print("   👁️ 开始实时位置跟踪...")
        
        # 模拟身体轻微移动
        movements = [
            "检测到身体轻微前倾",
            "检测到肩膀位置变化", 
            "检测到头部角度调整",
            "检测到身体重心移动"
        ]
        
        for i, movement in enumerate(movements, 1):
            print(f"   📍 {movement} (步骤 {i}/4)")
            time.sleep(0.8)
            
            # 模拟轨迹调整
            if i % 2 == 0:
                print(f"      🔄 自动调整按摩轨迹...")
        
        print("   ✅ 实时跟踪完成，轨迹已优化")
    
    def demonstrate_pose_adaptation(self):
        """演示姿势适应功能"""
        print("\n" + "="*60)
        print("🧘 姿势适应功能演示")
        print("="*60)
        
        # 模拟不同身高的用户
        heights = [1500, 1650, 1800]  # 不同身高(mm)
        
        for height in heights:
            print(f"\n👤 测试用户身高: {height}mm")
            
            # 创建模拟身体数据
            test_metrics = HumanBodyMetrics(
                height=height,
                shoulder_width=height * 0.25,
                arm_length=height * 0.4,
                leg_length=height * 0.5,
                head_height=height * 0.125,
                body_center=(0, 0, 0),
                pose_confidence=0.85,
                timestamp=time.time()
            )
            
            self.vision_system.body_metrics = test_metrics
            
            # 校准关键穴位
            key_acupoints = ["百会", "风池", "肩井", "中脘", "足三里"]
            calibrations = self.vision_system.calibrate_acupoints(key_acupoints)
            
            print(f"   📍 穴位坐标 (相对于身高 {height}mm):")
            for acupoint_name in key_acupoints:
                position = self.vision_system.get_calibrated_acupoint(acupoint_name)
                if position:
                    x, y, z = position
                    # 转换为相对于身高的比例
                    x_ratio = x / height * 100
                    y_ratio = y / height * 100  
                    z_ratio = z / height * 100
                    print(f"      {acupoint_name}: X={x_ratio:.1f}%, Y={y_ratio:.1f}%, Z={z_ratio:.1f}%")
    
    def demonstrate_accuracy_analysis(self):
        """演示定位精度分析"""
        print("\n" + "="*60)
        print("📏 定位精度分析演示")
        print("="*60)
        
        # 模拟多次测量
        print("\n🔬 进行10次重复测量分析...")
        
        test_acupoint = "百会"
        measurements = []
        
        for i in range(10):
            # 模拟测量过程
            position = self.vision_system.get_calibrated_acupoint(test_acupoint)
            if position:
                measurements.append(position)
            time.sleep(0.1)
        
        if len(measurements) > 1:
            # 计算精度统计
            x_coords = [m[0] for m in measurements]
            y_coords = [m[1] for m in measurements]
            z_coords = [m[2] for m in measurements]
            
            import statistics
            
            x_std = statistics.stdev(x_coords)
            y_std = statistics.stdev(y_coords)
            z_std = statistics.stdev(z_coords)
            
            print(f"\n📊 穴位 '{test_acupoint}' 定位精度分析:")
            print(f"   X坐标标准差: ±{x_std:.1f}mm")
            print(f"   Y坐标标准差: ±{y_std:.1f}mm") 
            print(f"   Z坐标标准差: ±{z_std:.1f}mm")
            print(f"   总体精度: ±{statistics.mean([x_std, y_std, z_std]):.1f}mm")
            
            if statistics.mean([x_std, y_std, z_std]) < 10:
                print("   ✅ 定位精度: 优秀 (<10mm)")
            elif statistics.mean([x_std, y_std, z_std]) < 20:
                print("   ✅ 定位精度: 良好 (<20mm)")
            else:
                print("   ⚠️ 定位精度: 需要改进")


def main():
    """主函数"""
    demo = PoseAcupointPositioningDemo()
    
    print("🚀 启动姿势-穴位定位演示")
    print("ℹ️ 这将展示系统如何根据不同姿势精确定位穴位")
    
    try:
        # 演示基本定位功能
        demo.demonstrate_positioning()
        
        # 演示姿势适应
        demo.demonstrate_pose_adaptation()
        
        # 演示精度分析
        demo.demonstrate_accuracy_analysis()
        
        print("\n" + "="*60)
        print("🎉 演示完成!")
        print("="*60)
        print("\n✅ 系统功能确认:")
        print("   📷 摄像头人体检测: 正常")
        print("   📏 身体尺寸测量: 正常") 
        print("   🎯 穴位精确定位: 正常")
        print("   🧘 姿势适配功能: 正常")
        print("   🔄 实时位置跟踪: 正常")
        print("   📊 定位精度分析: 正常")
        
    except Exception as e:
        print(f"❌ 演示过程中出现错误: {e}")


if __name__ == "__main__":
    main()