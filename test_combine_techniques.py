#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试按摩手法组合功能
"""

# 导入按摩手法枚举和组合函数
from 机械按摩控制器 import MassageTechnique, combine_techniques

# 测试用例
test_cases = [
    # 基础手法 + 补法
    (MassageTechnique.PRESSING, "补法", "温补按压法"),
    (MassageTechnique.KNEADING, "补法", "补性揉捏法"),
    (MassageTechnique.PUSHING, "补法", "补性推拿法"),
    
    # 基础手法 + 泄法
    (MassageTechnique.PRESSING, "泄法", "泄热按压法"),
    (MassageTechnique.KNEADING, "泄法", "泄性揉捏法"),
    
    # 基础手法 + 温法
    (MassageTechnique.PRESSING, "温法", "温热按压法"),
    (MassageTechnique.KNEADING, "温法", "温性揉捏法"),
    
    # 基础手法 + 清法
    (MassageTechnique.PRESSING, "清法", "清凉按压法"),
    (MassageTechnique.KNEADING, "清法", "清性揉捏法"),
    
    # 特殊组合：补法 + 温法
    ("补法", "温法", "温补手法"),
    ("温法", "补法", "温补手法"),
    
    # 特殊组合：泄法 + 清法
    ("泄法", "清法", "清泄手法"),
    ("清法", "泄法", "清泄手法"),
    
    # 补法 + 平补平泻
    ("补法", "平补平泻", "平衡补法"),
    
    # 泄法 + 平补平泻
    ("泄法", "平补平泻", "平衡泄法"),
    
    # 未定义的组合，应该返回默认格式
    (MassageTechnique.TAPPING, "平补平泻", "平补平泻+叩法"),
    ("清法", "温法", "温法+清法"),
]

def run_tests():
    """运行所有测试用例"""
    print("开始测试按摩手法组合功能...")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for i, (base, modifier, expected) in enumerate(test_cases, 1):
        try:
            result = combine_techniques(base, modifier)
            if result == expected:
                print(f"✓ 测试 {i}: {base} + {modifier} = {result} (预期: {expected})")
                passed += 1
            else:
                print(f"✗ 测试 {i}: {base} + {modifier} = {result} (预期: {expected})")
                failed += 1
        except Exception as e:
            print(f"✗ 测试 {i} 出错: {e}")
            failed += 1
    
    print("=" * 60)
    print(f"测试完成: 通过 {passed} / 失败 {failed} / 总测试用例 {len(test_cases)}")
    
    if failed == 0:
        print("🎉 所有测试用例通过！")
    else:
        print("⚠️  部分测试用例失败，请检查代码！")
    
    return failed == 0

if __name__ == "__main__":
    run_tests()