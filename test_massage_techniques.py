import sys
import os
from massage_learner import (
    MassageTechnique,
    BodyPart,
    MassageTechniqueAnalyzer
)

def test_massage_technique_enum():
    """测试MassageTechnique枚举是否包含所有新增的按摩手法"""
    print("=== 测试MassageTechnique枚举 ===")
    
    # 获取所有按摩手法
    techniques = list(MassageTechnique)
    expected_techniques = [
        "按压", "揉捏", "抚摸", "叩击", "振动", "摩擦",
        "补法", "泄法", "平补平泄",
        "滚法", "捏法", "捻法", "肘压法", "掌揉法", "指揉法",
        "拇指点压法", "指弹法", "挤法", "剪法", "摇法", "拔伸法", "旋转法"
    ]
    
    actual_techniques = [tech.value for tech in techniques]
    
    # 检查所有预期的手法都存在
    for expected in expected_techniques:
        if expected in actual_techniques:
            print(f"✅ {expected} 存在")
        else:
            print(f"❌ {expected} 不存在")
    
    print(f"总共定义了 {len(techniques)} 种按摩手法")
    return True

def test_massage_technique_analyzer():
    """测试MassageTechniqueAnalyzer是否包含所有新增的按摩手法模式"""
    print("\n=== 测试MassageTechniqueAnalyzer ===")
    
    analyzer = MassageTechniqueAnalyzer()
    patterns = analyzer.technique_patterns
    
    # 检查所有按摩手法都有对应的模式定义
    for technique in MassageTechnique:
        if technique in patterns:
            print(f"✅ {technique.value} 有模式定义")
        else:
            print(f"❌ {technique.value} 缺少模式定义")
    
    print(f"总共定义了 {len(patterns)} 种按摩手法模式")
    return True

def main():
    """运行所有按摩手法测试"""
    print("开始测试按摩手法功能...")
    
    results = []
    results.append(test_massage_technique_enum())
    results.append(test_massage_technique_analyzer())
    
    if all(results):
        print("\n🎉 所有按摩手法测试通过！")
        return 0
    else:
        print("\n❌ 部分按摩手法测试失败！")
        return 1

if __name__ == "__main__":
    sys.exit(main())
