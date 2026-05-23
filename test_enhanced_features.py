#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
综合测试脚本 - 测试残障支持和隐私保护增强功能
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from 机械按摩控制器 import (
    UserProfile, 
    PrivacyManager,
    PrivacyLevel,
    HomomorphicEncryption,
    BlockchainManager,
    RedisCacheManager,
    BrailleOutputInterface,
    SignLanguageRecognizer,
    BCIInterface
)


def test_disability_support():
    """测试残障支持功能"""
    print("\n=== 测试残障支持功能 ===")
    
    # 测试视障用户（盲文输出）
    print("\n1. 测试视障用户 - 盲文输出")
    blind_user = UserProfile(disability_type="瞎子")
    status = blind_user.get_disability_support_status()
    print(f"   视障用户状态: {status}")
    
    # 测试听障用户（手语识别）
    print("\n2. 测试听障用户 - 手语识别")
    deaf_user = UserProfile(disability_type="聋子")
    status = deaf_user.get_disability_support_status()
    print(f"   听障用户状态: {status}")
    
    # 测试重度残障用户（脑机接口）
    print("\n3. 测试重度残障用户 - 脑机接口")
    severe_user = UserProfile(disability_type="重度残障")
    status = severe_user.get_disability_support_status()
    print(f"   重度残障用户状态: {status}")
    
    # 清理资源
    blind_user.cleanup_disability_support()
    deaf_user.cleanup_disability_support()
    severe_user.cleanup_disability_support()
    
    print("\n✅ 残障支持功能测试完成")


def test_blockchain_integration():
    """测试区块链集成功能"""
    print("\n=== 测试区块链集成功能 ===")
    
    # 创建区块链管理器
    blockchain_manager = BlockchainManager()
    
    # 测试连接区块链
    print("\n1. 测试连接区块链")
    connected = blockchain_manager.connect_blockchain()
    print(f"   区块链连接状态: {'成功' if connected else '失败'}")
    
    # 测试记录按摩数据
    print("\n2. 测试记录按摩数据到区块链")
    massage_data = {
        "technique": "按压法",
        "acupoint": "足三里",
        "duration": 5.0,
        "pressure": 15.0
    }
    transaction_hash = blockchain_manager.record_massage_to_blockchain("CUSTOMER_123", massage_data)
    print(f"   交易哈希: {transaction_hash}")
    
    # 测试查询区块链记录
    print("\n3. 测试查询区块链记录")
    if transaction_hash:
        record = blockchain_manager.query_blockchain_record(transaction_hash)
        print(f"   查询结果: {'成功' if record else '失败'}")
    
    # 测试断开区块链连接
    print("\n4. 测试断开区块链连接")
    disconnected = blockchain_manager.disconnect_blockchain()
    print(f"   区块链断开状态: {'成功' if disconnected else '失败'}")
    
    print("\n✅ 区块链集成功能测试完成")


def test_homomorphic_encryption():
    """测试同态加密功能"""
    print("\n=== 测试同态加密功能 ===")
    
    # 创建同态加密实例
    he = HomomorphicEncryption()
    
    # 测试生成密钥
    print("\n1. 测试生成同态加密密钥对")
    keys_generated = he.generate_keys()
    print(f"   密钥生成状态: {'成功' if keys_generated else '失败'}")
    
    # 测试加密
    print("\n2. 测试加密数据")
    plaintext = "测试数据"
    ciphertext = he.encrypt(plaintext)
    print(f"   明文: {plaintext}")
    print(f"   密文: {ciphertext}")
    
    # 测试解密
    print("\n3. 测试解密数据")
    decrypted_text = he.decrypt(ciphertext)
    print(f"   解密结果: {decrypted_text}")
    
    # 测试同态加法
    print("\n4. 测试同态加法")
    ciphertext1 = he.encrypt("数据1")
    ciphertext2 = he.encrypt("数据2")
    sum_ciphertext = he.homomorphic_add(ciphertext1, ciphertext2)
    print(f"   加法结果: {sum_ciphertext}")
    
    # 测试同态乘法
    print("\n5. 测试同态乘法")
    product_ciphertext = he.homomorphic_multiply(ciphertext1, ciphertext2)
    print(f"   乘法结果: {product_ciphertext}")
    
    # 测试处理加密数据
    print("\n6. 测试处理加密数据")
    processed_ciphertext = he.process_encrypted_data(ciphertext, "analyze")
    print(f"   处理结果: {processed_ciphertext}")
    
    print("\n✅ 同态加密功能测试完成")


def test_privacy_manager():
    """测试隐私管理系统"""
    print("\n=== 测试隐私管理系统 ===")
    
    # 创建隐私管理器
    privacy_manager = PrivacyManager()
    
    # 测试创建隐私政策
    print("\n1. 测试创建隐私政策")
    policy = privacy_manager.create_privacy_policy(
        customer_id="CUSTOMER_123",
        privacy_level=PrivacyLevel.COMPREHENSIVE
    )
    print(f"   隐私政策创建: {'成功' if policy else '失败'}")
    
    # 测试存储客户数据
    print("\n2. 测试存储客户数据")
    customer_data = {
        "name": "张三",
        "age": 30,
        "height": 175.0,
        "weight": 70.0
    }
    stored = privacy_manager.store_customer_data(
        customer_id="CUSTOMER_123",
        data_type="body_measurements",
        data=customer_data
    )
    print(f"   数据存储: {'成功' if stored else '失败'}")
    
    # 测试检索客户数据
    print("\n3. 测试检索客户数据")
    retrieved_data = privacy_manager.retrieve_customer_data(
        customer_id="CUSTOMER_123",
        data_type="body_measurements"
    )
    print(f"   数据检索: {'成功' if retrieved_data else '失败'}")
    
    # 测试区块链集成
    print("\n4. 测试区块链集成")
    massage_record = {
        "technique": "按压法",
        "acupoint": "足三里",
        "duration": 5.0,
        "pressure": 15.0
    }
    stored = privacy_manager.store_customer_data(
        customer_id="CUSTOMER_123",
        data_type="massage_record",
        data=massage_record
    )
    print(f"   按摩记录存储: {'成功' if stored else '失败'}")
    
    # 测试同态加密集成
    print("\n5. 测试同态加密集成")
    privacy_manager.enable_homomorphic_encryption()
    stored = privacy_manager.store_customer_data(
        customer_id="CUSTOMER_123",
        data_type="medical_record",
        data={"diagnosis": "健康", "recommendation": "保持运动"}
    )
    print(f"   医疗记录存储: {'成功' if stored else '失败'}")
    
    print("\n✅ 隐私管理系统测试完成")


def test_cache_manager():
    """测试缓存管理器"""
    print("\n=== 测试缓存管理器 ===")
    
    # 创建同态加密实例
    he = HomomorphicEncryption()
    he.generate_keys()
    
    # 创建缓存管理器
    cache_manager = RedisCacheManager(homomorphic_encryption=he)
    
    # 测试设置普通缓存
    print("\n1. 测试设置普通缓存")
    cache_set = cache_manager.set_cache(
        key="test:plain",
        value={"message": "测试数据"},
        expire_seconds=3600,
        use_encryption=False
    )
    print(f"   普通缓存设置: {'成功' if cache_set else '失败'}")
    
    # 测试获取普通缓存
    print("\n2. 测试获取普通缓存")
    cache_value = cache_manager.get_cache(key="test:plain")
    print(f"   普通缓存获取: {'成功' if cache_value else '失败'}")
    if cache_value:
        print(f"   缓存内容: {cache_value}")
    
    # 测试设置加密缓存
    print("\n3. 测试设置加密缓存")
    cache_set = cache_manager.set_cache(
        key="test:encrypted",
        value={"sensitive_data": "这是敏感数据"},
        expire_seconds=3600,
        use_encryption=True
    )
    print(f"   加密缓存设置: {'成功' if cache_set else '失败'}")
    
    # 测试获取加密缓存（自动解密）
    print("\n4. 测试获取加密缓存（自动解密）")
    cache_value = cache_manager.get_cache(key="test:encrypted")
    print(f"   加密缓存获取并解密: {'成功' if cache_value else '失败'}")
    if cache_value:
        print(f"   解密后内容: {cache_value}")
    
    print("\n✅ 缓存管理器测试完成")


def test_individual_disability_interfaces():
    """测试各个残障接口"""
    print("\n=== 测试各个残障接口 ===")
    
    # 测试盲文输出接口
    print("\n1. 测试盲文输出接口")
    braille_interface = BrailleOutputInterface()
    connected = braille_interface.connect()
    print(f"   盲文接口连接: {'成功' if connected else '失败'}")
    
    # 测试盲文转换
    test_text = "欢迎使用智能中医按摩系统"
    braille_text = braille_interface.text_to_braille(test_text)
    print(f"   文本: {test_text}")
    print(f"   盲文: {braille_text}")
    
    # 测试盲文输出
    output_result = braille_interface.output_braille(test_text)
    print(f"   盲文输出: {'成功' if output_result else '失败'}")
    
    # 测试手语识别器
    print("\n2. 测试手语识别器")
    sign_recognizer = SignLanguageRecognizer()
    initialized = sign_recognizer.initialize_camera()
    print(f"   手语识别初始化: {'成功' if initialized else '失败'}")
    
    # 测试BCI接口
    print("\n3. 测试BCI接口")
    bci_interface = BCIInterface()
    connected = bci_interface.connect_device()
    print(f"   BCI连接: {'成功' if connected else '失败'}")
    
    # 测试BCI校准
    calibrated = bci_interface.calibrate()
    print(f"   BCI校准: {'成功' if calibrated else '失败'}")
    
    print("\n✅ 残障接口测试完成")


def main():
    """主测试函数"""
    print("===== 智能中医按摩系统 - 残障支持和隐私保护增强测试 ====")
    
    # 运行所有测试
    test_disability_support()
    test_blockchain_integration()
    test_homomorphic_encryption()
    test_privacy_manager()
    test_cache_manager()
    test_individual_disability_interfaces()
    
    print("\n===== 所有测试完成 ====")


if __name__ == "__main__":
    main()