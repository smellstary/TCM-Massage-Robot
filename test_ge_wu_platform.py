#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试格物-致知平台集成
"""

from massage_learner import RobotConnector

def test_ge_wu_platform_integration():
    """测试格物-致知平台集成"""
    print("=" * 50)
    print("测试格物-致知平台集成")
    print("=" * 50)
    
    # 创建RobotConnector实例
    robot_connector = RobotConnector()
    
    # 测试1: 检查是否支持格物-致知平台
    supported_platforms = robot_connector.get_supported_platforms()
    print(f"\n1. 支持的平台列表: {supported_platforms}")
    
    if 'ge_wu_zhi_zhi' in supported_platforms:
        print("✅ 格物-致知平台已添加到支持列表")
    else:
        print("❌ 格物-致知平台未添加到支持列表")
    
    # 测试2: 设置格物-致知平台
    print("\n2. 设置格物-致知平台")
    result = robot_connector.set_platform('ge_wu_zhi_zhi')
    if result:
        print(f"✅ 成功设置平台为: {robot_connector.current_platform.value}")
    else:
        print("❌ 设置平台失败")
    
    # 测试3: 获取平台配置
    print("\n3. 获取平台配置")
    config = robot_connector.get_platform_config('ge_wu_zhi_zhi')
    print(f"   配置: {config}")
    if config:
        print("✅ 成功获取平台配置")
    else:
        print("❌ 获取平台配置失败")
    
    # 测试4: 搜索格物-致知平台机器人
    print("\n4. 搜索格物-致知平台机器人")
    robots = robot_connector.search_robots(platform='ge_wu_zhi_zhi')
    print(f"   发现 {len(robots)} 个机器人")
    for robot in robots:
        print(f"   - {robot.name} (ID: {robot.robot_id}, 状态: {robot.status})")
    
    # 测试5: 连接到格物-致知平台机器人
    if robots:
        print(f"\n5. 连接到机器人: {robots[0].name}")
        result = robot_connector.connect_to_robot(robots[0], platform='ge_wu_zhi_zhi')
        if result:
            print(f"✅ 成功连接到机器人: {robot_connector.connected_robot.name}")
        else:
            print("❌ 连接机器人失败")
    
    # 测试6: 发送命令
    if robot_connector.connected_robot:
        print("\n6. 发送命令到机器人")
        test_command = {
            'action': 'massage',
            'technique': '按压',
            'intensity': 5,
            'duration': 10
        }
        result = robot_connector.send_command(test_command)
        if result:
            print(f"✅ 成功发送命令: {test_command}")
        else:
            print("❌ 发送命令失败")
    
    # 测试7: 断开连接
    if robot_connector.connected_robot:
        print(f"\n7. 断开与机器人 {robot_connector.connected_robot.name} 的连接")
        result = robot_connector.disconnect_from_robot()
        if result:
            print("✅ 成功断开连接")
        else:
            print("❌ 断开连接失败")
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)

if __name__ == "__main__":
    test_ge_wu_platform_integration()