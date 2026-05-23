#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包中医按摩机器人优化系统为ZIP文件
"""

import zipfile
import os
from datetime import datetime

def create_zip_package():
    """创建优化系统的ZIP压缩包"""
    
    # 定义需要打包的文件
    files_to_zip = [
        "增强版视觉定位系统.py",
        "增强版力度控制与舒适度系统.py", 
        "增强版残障人士支持系统.py",
        "综合优化演示.py"
    ]
    
    # 工作目录
    work_dir = r"d:\Users\51498\.venv\Lib\site-packages\image_eval\__pycache__\.venv\Lib\site-packages"
    
    # 生成ZIP文件名（带时间戳）
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = f"中医按摩机器人优化系统_{timestamp}.zip"
    zip_filepath = os.path.join(work_dir, zip_filename)
    
    print("="*70)
    print("📦 中医按摩机器人优化系统 - 打包工具")
    print("="*70)
    print()
    
    # 检查文件是否存在
    existing_files = []
    missing_files = []
    
    for filename in files_to_zip:
        filepath = os.path.join(work_dir, filename)
        if os.path.exists(filepath):
            existing_files.append((filename, filepath))
            print(f"✅ 找到文件: {filename}")
        else:
            missing_files.append(filename)
            print(f"❌ 缺少文件: {filename}")
    
    if missing_files:
        print()
        print(f"⚠️  警告: 缺少 {len(missing_files)} 个文件")
        if not existing_files:
            print("❌ 没有文件可以打包！")
            return
    
    print()
    print(f"📦 正在创建ZIP压缩包: {zip_filename}")
    
    # 创建ZIP文件
    try:
        with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # 添加文件
            for filename, filepath in existing_files:
                zipf.write(filepath, filename)
                print(f"   ✅ 添加: {filename}")
            
            # 添加README说明
            readme_content = """# 中医按摩机器人优化系统

## 📋 优化功能说明

### 1. 穴位定位与个体差异适配
**文件**: 增强版视觉定位系统.py
- 敏感区域双重确认机制
- 完善的个体化人体参数建模
- 体型分类与自适应调整
- 姿势历史追踪

### 2. 力度控制与舒适度个性化
**文件**: 增强版力度控制与舒适度系统.py
- 实时反馈闭环系统
- 用户舒适度档案管理
- 被动舒适度识别（生物特征）
- 身体部位特定阈值

### 3. 残障人士支持
**文件**: 增强版残障人士支持系统.py
- 视觉障碍支持（语音+盲文）
- 听觉障碍支持（手语+震动）
- 言语障碍支持（手势识别）
- 用户无障碍档案

### 4. 综合演示
**文件**: 综合优化演示.py
- 完整的系统集成演示
- 多场景测试（普通用户/视障/听障）

## 🚀 使用说明

1. 确保已安装Python 3.7+
2. 运行综合演示:
   ```
   python 综合优化演示.py
   ```
3. 单独测试各模块:
   ```
   python 增强版视觉定位系统.py
   python 增强版力度控制与舒适度系统.py
   python 增强版残障人士支持系统.py
   ```

## 📊 系统架构

```
优化系统
├── 视觉定位系统
│   ├── 敏感区域检测
│   ├── 人体参数建模
│   └── 穴位校准
├── 力度控制系统
│   ├── 反馈闭环
│   ├── 舒适度识别
│   └── 用户档案
└── 残障支持系统
    ├── 视觉障碍支持
    ├── 听觉障碍支持
    └── 多模式交互
```

## 📝 更新记录

- 创建日期: 2026-05-23
- 版本: 1.0.0
"""
            zipf.writestr("README.md", readme_content.encode('utf-8'))
            print(f"   ✅ 添加: README.md")
        
        # 获取文件大小
        zip_size = os.path.getsize(zip_filepath) / 1024  # KB
        
        print()
        print("="*70)
        print("✅ ZIP压缩包创建完成！")
        print("="*70)
        print(f"📁 文件路径: {zip_filepath}")
        print(f"📦 文件大小: {zip_size:.2f} KB")
        print(f"📄 包含文件: {len(existing_files) + 1} 个")
        print()
        print("📋 文件列表:")
        for filename, _ in existing_files:
            print(f"   - {filename}")
        print(f"   - README.md")
        print()
        print("="*70)
        
        return zip_filepath
    
    except Exception as e:
        print(f"❌ 创建ZIP失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    create_zip_package()
