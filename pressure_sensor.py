#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
压力传感器模块适配器
Pressure Sensor Module Adapter

此文件作为适配器，将中文文件名模块导出为英文模块名
This file serves as an adapter to export modules with Chinese filenames as English module names
"""

# 从中文文件名模块导入所有必要的类和枚举
from 压力传感器 import (
    PressureSensorSystem,
    VoicePressureController,
    SafetyStatus,
    PressureReading,
    PressureLevel,
    SensorType,
    PressureAlert
)

# 导出所有公共接口，使 from pressure_sensor import ... 可以正常工作
__all__ = [
    'PressureSensorSystem',
    'VoicePressureController',
    'SafetyStatus',
    'PressureReading',
    'PressureLevel',
    'SensorType',
    'PressureAlert'
]
