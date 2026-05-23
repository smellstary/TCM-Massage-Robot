#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI学习系统测试脚本
Test script for AI Learning System
"""

import numpy as np
import sys
import os
from datetime import datetime

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from massage_learner import AILearningSystem, VideoProcessor, ActionFrame
from massage_learner import MassageTechnique, BodyPart

def test_hyperparameter_optimization():
    """测试超参数优化功能"""
    print("\n=== 测试超参数优化功能 ===")
    
    # 创建AI学习系统实例
    ai_system = AILearningSystem()
    
    # 获取默认超参数搜索空间
    search_space = ai_system.get_default_hyperparameter_space()
    print(f"超参数搜索空间: {search_space}")
    
    # 运行超参数优化（简化版：少量试验和轮次）
    try:
        result = ai_system.optimize_hyperparameters(
            search_space=search_space,
            episodes=10,  # 少量轮次用于测试
            n_trials=3    # 少量试验用于测试
        )
        
        print(f"\n超参数优化结果:")
        print(f"  最佳配置: {result['best_config']}")
        print(f"  最佳奖励: {result['best_reward']:.2f}")
        print(f"  试验次数: {result['n_trials']}")
        print(f"  每轮训练轮次: {result['episodes_per_trial']}")
        
        return True
    except Exception as e:
        print(f"❌ 超参数优化测试失败: {e}")
        return False

def test_model_explanation():
    """测试模型解释功能"""
    print("\n=== 测试模型解释功能 ===")
    
    # 创建AI学习系统实例
    ai_system = AILearningSystem()
    
    # 模拟一些训练数据
    video_processor = VideoProcessor()
    
    # 创建模拟动作帧
    action_frames = []
    for i in range(100):
        # 创建模拟动作帧
        frame = ActionFrame(
            timestamp=i * 0.1,
            pose_points={
                'left_wrist': type('PosePoint', (), {
                    'x': 100.0 + i * 0.5,
                    'y': 200.0 - i * 0.3,
                    'confidence': 0.95,
                    'timestamp': i * 0.1
                })(),
                'right_wrist': type('PosePoint', (), {
                    'x': 150.0 + i * 0.5,
                    'y': 200.0 - i * 0.3,
                    'confidence': 0.95,
                    'timestamp': i * 0.1
                })()
            },
            hand_positions={
                'left': (100.0 + i * 0.5, 200.0 - i * 0.3),
                'right': (150.0 + i * 0.5, 200.0 - i * 0.3)
            },
            pressure_level=0.5 + 0.1 * np.sin(i * 0.1),
            technique=MassageTechnique.PRESSING if i % 2 == 0 else MassageTechnique.KNEADING,
            body_part=BodyPart.BACK
        )
        action_frames.append(frame)
    
    # 生成训练数据
    X, y = ai_system.generate_training_data(action_frames)
    
    # 训练一个简单的MLP模型
    try:
        from massage_learner import ModelTrainingConfig
        
        config = ModelTrainingConfig(
            model_type='mlp',
            epochs=5,
            batch_size=16,
            learning_rate=0.001,
            validation_split=0.2,
            early_stopping_patience=3,
            tensorboard_log_dir=f'logs/test_{datetime.now().strftime("%Y%m%d-%H%M%S")}'
        )
        
        # 训练模型
        training_result = ai_system.train_model('test_mlp', 'mlp', X, y, config)
        print(f"模型训练成功，最终准确率: {training_result['final_accuracy']:.4f}")
        
        # 测试模型解释功能
        test_sample = X[0:1]  # 取第一个样本
        feature_names = [f'feature_{i}' for i in range(X.shape[1])]
        
        explanation = ai_system.explain_model_prediction('test_mlp', test_sample, feature_names)
        
        print(f"\n模型解释结果:")
        print(f"  模型名称: {explanation['model_name']}")
        print(f"  预测类别: {explanation['predicted_class']}")
        print(f"  预测技术: {explanation['predicted_technique']}")
        print(f"  置信度: {explanation['confidence']:.4f}")
        print(f"  特征重要性前3名:")
        for i, feat in enumerate(explanation['feature_importance'][:3]):
            print(f"    {i+1}. {feat['feature_name']}: {feat['importance']:.4f}")
        
        return True
    except Exception as e:
        print(f"❌ 模型解释测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_data_augmentation():
    """测试数据增强功能"""
    print("\n=== 测试数据增强功能 ===")
    
    # 创建AI学习系统实例
    ai_system = AILearningSystem()
    
    # 创建模拟训练数据
    X = np.random.rand(10, 20)  # 10个样本，20个特征
    y = np.eye(10)  # 10个类别（独热编码）
    
    print(f"原始数据形状: X={X.shape}, y={y.shape}")
    
    # 测试数据增强
    try:
        X_augmented, y_augmented = ai_system.augment_data(X, y, augmentation_factor=3)
        
        print(f"增强后数据形状: X={X_augmented.shape}, y={y_augmented.shape}")
        print(f"增强倍数: {X_augmented.shape[0] / X.shape[0]:.1f}x")
        
        # 验证数据增强效果
        print(f"原始样本均值: {np.mean(X):.4f}, 增强后样本均值: {np.mean(X_augmented):.4f}")
        print(f"原始样本方差: {np.var(X):.4f}, 增强后样本方差: {np.var(X_augmented):.4f}")
        
        return True
    except Exception as e:
        print(f"❌ 数据增强测试失败: {e}")
        return False

def test_feature_selection():
    """测试特征选择功能"""
    print("\n=== 测试特征选择功能 ===")
    
    # 创建AI学习系统实例
    ai_system = AILearningSystem()
    
    # 创建模拟训练数据
    # 创建具有相关性的特征
    np.random.seed(42)
    n_samples = 50
    n_features = 15
    
    # 创建一个具有15个特征的数据集，其中只有前5个特征与目标相关
    X = np.random.randn(n_samples, n_features)
    y = np.zeros(n_samples)
    
    # 使前5个特征与目标相关
    for i in range(5):
        y += X[:, i] * (i + 1)
    
    # 转换为分类问题
    y = np.where(y > np.mean(y), 1, 0)
    y = np.eye(2)[y]  # 独热编码
    
    print(f"原始数据形状: X={X.shape}, y={y.shape}")
    
    # 测试不同的特征选择方法
    try:
        # 相关性分析
        X_selected_corr, indices_corr = ai_system.select_features(X, y, n_features=5, method='correlation')
        print(f"\n相关性分析特征选择:")
        print(f"  选择的特征索引: {indices_corr}")
        print(f"  选择后数据形状: {X_selected_corr.shape}")
        
        # 方差阈值
        X_selected_var, indices_var = ai_system.select_features(X, y, n_features=5, method='variance')
        print(f"\n方差阈值特征选择:")
        print(f"  选择的特征索引: {indices_var}")
        print(f"  选择后数据形状: {X_selected_var.shape}")
        
        # 互信息
        X_selected_mi, indices_mi = ai_system.select_features(X, y, n_features=5, method='mutual_info')
        print(f"\n互信息特征选择:")
        print(f"  选择的特征索引: {indices_mi}")
        print(f"  选择后数据形状: {X_selected_mi.shape}")
        
        return True
    except Exception as e:
        print(f"❌ 特征选择测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_reinforcement_learning():
    """测试强化学习训练功能"""
    print("\n=== 测试强化学习训练功能 ===")
    
    # 创建AI学习系统实例
    ai_system = AILearningSystem()
    
    try:
        # 测试强化学习训练
        result = ai_system.train_reinforcement_learning_agent(episodes=10)
        
        print(f"\n强化学习训练结果:")
        print(f"  总轮次: {result['episode_count']}")
        print(f"  总步数: {result['step_count']}")
        print(f"  最终探索率: {result['final_epsilon']:.4f}")
        print(f"  平均奖励: {np.mean(result['rewards']):.4f}")
        print(f"  平均损失: {np.mean(result['losses']):.4f}")
        
        return True
    except Exception as e:
        print(f"❌ 强化学习测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_all_tests():
    """运行所有测试"""
    print("🚀 开始运行AI学习系统测试...")
    
    test_results = {
        '超参数优化': test_hyperparameter_optimization(),
        '模型解释': test_model_explanation(),
        '数据增强': test_data_augmentation(),
        '特征选择': test_feature_selection(),
        '强化学习': test_reinforcement_learning()
    }
    
    print("\n" + "="*50)
    print("📊 测试结果总结:")
    print("="*50)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n📈 总体测试结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！AI学习系统功能正常。")
    else:
        print("⚠️  部分测试失败，需要进一步检查和修复。")
    
    return passed == total

if __name__ == "__main__":
    run_all_tests()