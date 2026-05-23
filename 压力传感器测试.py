#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
压力传感器系统测试脚本
Pressure Sensor System Test Script

测试压力传感器、语音控制和所有安全功能
"""

import time
import threading
import sys
import os

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from pressure_sensor import (
    PressureSensorSystem, 
    VoicePressureController,
    PressureLevel,
    SafetyStatus,
    PressureReading
)


class PressureSensorTester:
    """压力传感器测试器"""
    
    def __init__(self):
        self.pressure_system = PressureSensorSystem()
        self.voice_controller = VoicePressureController(self.pressure_system)
        self.test_results = {}
        self.running = False
        self.current_test = None
    
    def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "="*50)
        print("🔬 压力传感器系统全面测试")
        print("="*50)
        
        # 执行各项测试
        tests = [
            ("传感器校准测试", self.test_sensor_calibration),
            ("压力读取测试", self.test_pressure_reading),
            ("压力等级识别测试", self.test_pressure_level_detection),
            ("语音控制测试", self.test_voice_control),
            ("安全限制测试", self.test_safety_limits),
            ("紧急停止测试", self.test_emergency_stop),
            ("压力趋势分析测试", self.test_pressure_trend_analysis),
            ("多传感器一致性测试", self.test_multi_sensor_consistency)
        ]
        
        for test_name, test_func in tests:
            self.current_test = test_name
            print(f"\n📋 测试: {test_name}")
            print("-"*30)
            
            try:
                result = test_func()
                self.test_results[test_name] = result
                status = "✅ 通过" if result else "❌ 失败"
                print(f"{status}")
            except Exception as e:
                print(f"❌ 测试异常: {str(e)}")
                self.test_results[test_name] = False
        
        # 显示总结
        self.print_summary()
    
    def test_sensor_calibration(self):
        """测试传感器校准"""
        print("🔧 正在校准传感器...")
        
        # 创建模拟校准数据 - 所有传感器使用相似的校准值
        calibration_data = {
            "main": [10.1, 9.9, 10.2, 10.0, 9.8, 10.1, 10.0, 9.9, 10.1, 10.0],
            "backup": [10.0, 10.1, 9.9, 10.0, 10.1, 10.0, 10.1, 10.0, 9.9, 10.1],
            "edge": [10.2, 9.8, 10.0, 9.9, 10.1, 9.9, 10.0, 10.1, 9.8, 10.2]
        }
        
        # 执行校准
        success = self.pressure_system.calibrate_all_sensors(calibration_data)
        
        if success:
            print("✅ 所有传感器校准成功")
            return True
        else:
            print("❌ 传感器校准失败")
            return False
    
    def test_pressure_reading(self):
        """测试压力读取"""
        print("📊 正在测试压力读取...")
        
        # 获取当前压力读数
        reading = self.pressure_system.get_current_pressure()
        
        if not reading:
            print("❌ 无法获取压力读数")
            return False
        
        print(f"📈 当前压力读数:")
        print(f"   - 原始值: {reading.raw_value:.2f}")
        print(f"   - 滤波值: {reading.filtered_value:.2f}")
        print(f"   - 力度: {reading.force_newton:.2f} N")
        print(f"   - 压力: {reading.pressure_kpa:.2f} kPa")
        print(f"   - 状态: {reading.sensor_status}")
        print(f"   - 置信度: {reading.confidence:.2f}")
        
        # 检查读数合理性
        if reading.force_newton >= 0 and reading.force_newton <= 150:
            print("✅ 压力读数在合理范围内")
            return True
        else:
            print(f"❌ 压力读数超出合理范围: {reading.force_newton} N")
            return False
    
    def test_pressure_level_detection(self):
        """测试压力等级识别"""
        print("🏷️ 正在测试压力等级识别...")
        
        # 测试不同压力值对应的等级
        test_forces = [5.0, 15.0, 35.0, 60.0, 85.0, 120.0]
        
        all_correct = True
        for force in test_forces:
            level = self.pressure_system.get_pressure_level(force)
            expected_in_range = (level.min_force <= force <= level.max_force)
            
            status = "✅" if expected_in_range else "❌"
            print(f"{status} 力度 {force}N -> 等级 {level.name} ({level.min_force}-{level.max_force}N)")
            
            if not expected_in_range:
                all_correct = False
        
        return all_correct
    
    def test_voice_control(self):
        """测试语音控制"""
        print("🎤 正在测试语音控制...")
        
        # 测试语音指令
        test_commands = [
            "轻一点", "重一点", "很轻", "中等力度", "很重", "停止"
        ]
        
        all_successful = True
        for command in test_commands:
            success, message, force = self.voice_controller.process_voice_command(command)
            
            if success:
                print(f"✅ 指令 '{command}' -> {message}")
            else:
                print(f"❌ 指令 '{command}' -> 失败: {message}")
                all_successful = False
        
        # 检查当前状态
        status = self.voice_controller.get_current_status()
        print(f"\n📊 当前语音控制状态:")
        for key, value in status.items():
            print(f"   - {key}: {value}")
        
        return all_successful
    
    def test_safety_limits(self):
        """测试安全限制"""
        print("🛡️ 正在测试安全限制...")
        
        # 测试正常力度
        normal_force = 50.0
        is_safe, message = self.pressure_system.validate_pressure_setting(normal_force)
        
        if is_safe:
            print(f"✅ 正常力度 {normal_force}N: {message}")
        else:
            print(f"❌ 正常力度 {normal_force}N 被错误拒绝: {message}")
            return False
        
        # 测试超过最大限制
        excessive_force = 150.0
        is_safe, message = self.pressure_system.validate_pressure_setting(excessive_force)
        
        if not is_safe and "过大" in message:
            print(f"✅ 过度力度 {excessive_force}N 被正确拒绝: {message}")
        else:
            print(f"❌ 过度力度 {excessive_force}N 未被正确处理: {message}")
            return False
        
        # 测试过小力度
        small_force = 1.0
        is_safe, message = self.pressure_system.validate_pressure_setting(small_force)
        
        if not is_safe and "过小" in message:
            print(f"✅ 过小力度 {small_force}N 被正确拒绝: {message}")
        else:
            print(f"❌ 过小力度 {small_force}N 未被正确处理: {message}")
            return False
        
        return True
    
    def test_emergency_stop(self):
        """测试紧急停止"""
        print("🛑 正在测试紧急停止...")
        
        # 触发紧急停止
        self.pressure_system.emergency_stop()
        
        # 检查状态
        if self.pressure_system.emergency_stop_triggered and \
           self.pressure_system.safety_status == SafetyStatus.EMERGENCY_STOP:
            print("✅ 紧急停止功能正常工作")
            
            # 重置安全状态
            self.pressure_system.reset_safety()
            print("✅ 安全状态重置成功")
            return True
        else:
            print("❌ 紧急停止功能异常")
            return False
    
    def test_pressure_trend_analysis(self):
        """测试压力趋势分析"""
        print("📈 正在测试压力趋势分析...")
        
        # 模拟一些压力读数变化
        for i in range(5):
            reading = self.pressure_system.get_current_pressure()
            self.pressure_system.reading_history.append(reading)
            time.sleep(0.1)
        
        # 获取趋势分析
        trend = self.pressure_system.get_pressure_trend(duration=1.0)
        
        print("📊 压力趋势分析结果:")
        for key, value in trend.items():
            print(f"   - {key}: {value}")
        
        # 检查趋势数据结构
        required_keys = ["trend", "slope", "avg_force", "max_force", "min_force"]
        if all(key in trend for key in required_keys):
            print("✅ 趋势分析数据完整")
            return True
        else:
            print("❌ 趋势分析数据不完整")
            return False
    
    def test_multi_sensor_consistency(self):
        """测试多传感器一致性"""
        print("🔄 正在测试多传感器一致性...")
        
        # 获取所有传感器读数
        readings = {}
        for name, sensor in self.pressure_system.sensors.items():
            reading = sensor.get_reading()
            readings[name] = reading
            print(f"📊 传感器 {name}: {reading.force_newton:.2f} N")
        
        # 检查传感器读数差异
        if len(readings) >= 2:
            forces = [r.force_newton for r in readings.values()]
            max_diff = max(forces) - min(forces)
            
            # 使用更合理的一致性阈值：5N固定值，或平均值的50%，取较大值
            avg_force = sum(forces) / len(forces)
            consistency_threshold = max(5.0, avg_force * 0.5)
            
            if max_diff <= consistency_threshold:
                print(f"✅ 传感器一致性检查通过 (最大差异: {max_diff:.2f}N, 阈值: {consistency_threshold:.2f}N)")
                return True
            else:
                print(f"❌ 传感器读数不一致 (差异: {max_diff:.2f}N > {consistency_threshold:.2f}N)")
                return False
        else:
            print("❌ 传感器数量不足，无法进行一致性检查")
            return False
    
    def print_summary(self):
        """打印测试总结"""
        print("\n" + "="*50)
        print("📊 测试总结")
        print("="*50)
        
        passed = sum(1 for result in self.test_results.values() if result)
        total = len(self.test_results)
        
        print(f"总测试数: {total}")
        print(f"通过: {passed}")
        print(f"失败: {total - passed}")
        print(f"通过率: {passed/total*100:.1f}%")
        
        print("\n📋 详细结果:")
        for test_name, result in self.test_results.items():
            status = "✅ 通过" if result else "❌ 失败"
            print(f"   - {test_name}: {status}")
        
        print("\n" + "="*50)


def main():
    """主函数"""
    tester = PressureSensorTester()
    
    print("🚀 启动压力传感器系统测试")
    print("ℹ️ 这将测试所有压力传感器和语音控制功能")
    
    # 运行所有测试
    tester.run_all_tests()
    
    print("\n🏁 测试完成")


if __name__ == "__main__":
    main()