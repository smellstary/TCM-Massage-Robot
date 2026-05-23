#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多端适配界面系统

功能：
1. 支持桌面、移动、AR/VR端适配
2. 模块化界面组件设计
3. 响应式布局
4. 不同终端的交互方式适配
5. 中医养生内容的多端呈现
"""

import json
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum

class DeviceType(Enum):
    """设备类型"""
    DESKTOP = "桌面端"
    MOBILE = "移动端"
    AR_VR = "AR/VR端"

class InteractionMode(Enum):
    """交互方式"""
    MOUSE_KEYBOARD = "鼠标键盘"
    TOUCH = "触摸"
    SPATIAL = "空间交互"
    VOICE = "语音"

class UIComponent:
    """UI组件基类"""
    
    def __init__(self, component_id: str, component_type: str, content: Dict[str, Any]):
        self.component_id = component_id
        self.component_type = component_type
        self.content = content
        self.visible = True
        self.enabled = True
    
    def render(self, device_type: DeviceType) -> Dict[str, Any]:
        """渲染组件"""
        return {
            "component_id": self.component_id,
            "component_type": self.component_type,
            "content": self.content,
            "visible": self.visible,
            "enabled": self.enabled,
            "device_type": device_type.value
        }
    
    def update_content(self, new_content: Dict[str, Any]):
        """更新组件内容"""
        self.content.update(new_content)
    
    def show(self):
        """显示组件"""
        self.visible = True
    
    def hide(self):
        """隐藏组件"""
        self.visible = False
    
    def enable(self):
        """启用组件"""
        self.enabled = True
    
    def disable(self):
        """禁用组件"""
        self.enabled = False

class Layout:
    """布局基类"""
    
    def __init__(self, layout_id: str, layout_type: str):
        self.layout_id = layout_id
        self.layout_type = layout_type
        self.components = []
    
    def add_component(self, component: UIComponent):
        """添加组件"""
        self.components.append(component)
    
    def remove_component(self, component_id: str):
        """移除组件"""
        self.components = [c for c in self.components if c.component_id != component_id]
    
    def get_component(self, component_id: str) -> Optional[UIComponent]:
        """获取组件"""
        for component in self.components:
            if component.component_id == component_id:
                return component
        return None
    
    def render(self, device_type: DeviceType) -> Dict[str, Any]:
        """渲染布局"""
        return {
            "layout_id": self.layout_id,
            "layout_type": self.layout_type,
            "device_type": device_type.value,
            "components": [component.render(device_type) for component in self.components if component.visible]
        }

class ResponsiveLayout(Layout):
    """响应式布局"""
    
    def __init__(self, layout_id: str):
        super().__init__(layout_id, "responsive")
        self.device_specific_configs = {
            DeviceType.DESKTOP: {
                "grid_columns": 3,
                "spacing": 20,
                "font_size": 16,
                "show_sidebar": True
            },
            DeviceType.MOBILE: {
                "grid_columns": 1,
                "spacing": 10,
                "font_size": 14,
                "show_sidebar": False
            },
            DeviceType.AR_VR: {
                "grid_columns": 1,
                "spacing": 0,
                "font_size": 0,  # AR/VR使用3D空间布局，不依赖字体大小
                "show_sidebar": False
            }
        }
    
    def render(self, device_type: DeviceType) -> Dict[str, Any]:
        """根据设备类型渲染响应式布局"""
        # 根据设备类型调整组件可见性和布局
        config = self.device_specific_configs[device_type]
        
        # 调整侧边栏可见性
        sidebar = self.get_component("sidebar")
        if sidebar:
            sidebar.visible = config["show_sidebar"]
        
        # 渲染布局
        layout = super().render(device_type)
        layout.update({
            "responsive_config": config
        })
        
        return layout

class DesktopLayout(Layout):
    """桌面端布局"""
    
    def __init__(self, layout_id: str):
        super().__init__(layout_id, "desktop")
    
    def render(self, device_type: DeviceType) -> Dict[str, Any]:
        """渲染桌面端布局"""
        layout = super().render(device_type)
        layout.update({
            "features": [
                "支持鼠标键盘交互",
                "多列布局",
                "侧边栏导航",
                "丰富的信息展示"
            ]
        })
        return layout

class MobileLayout(Layout):
    """移动端布局"""
    
    def __init__(self, layout_id: str):
        super().__init__(layout_id, "mobile")
    
    def render(self, device_type: DeviceType) -> Dict[str, Any]:
        """渲染移动端布局"""
        layout = super().render(device_type)
        layout.update({
            "features": [
                "支持触摸交互",
                "单列布局",
                "底部导航",
                "简洁的信息展示"
            ]
        })
        return layout

class ARVRLayout(Layout):
    """AR/VR端布局"""
    
    def __init__(self, layout_id: str):
        super().__init__(layout_id, "ar_vr")
    
    def render(self, device_type: DeviceType) -> Dict[str, Any]:
        """渲染AR/VR端布局"""
        layout = super().render(device_type)
        layout.update({
            "features": [
                "支持空间交互",
                "3D布局",
                "手势控制",
                "沉浸式体验",
                "3D模型展示"
            ],
            "spatial_config": {
                "initial_position": [0, 0, -2],  # 初始距离用户2米
                "scale": 1.0,
                "rotation": [0, 0, 0]
            }
        })
        return layout

class UITheme:
    """UI主题"""
    
    def __init__(self):
        self.themes = {
            "light": {
                "background_color": "#ffffff",
                "text_color": "#333333",
                "primary_color": "#4a90e2",
                "secondary_color": "#50c878",
                "accent_color": "#ff6b6b",
                "border_color": "#e0e0e0"
            },
            "dark": {
                "background_color": "#121212",
                "text_color": "#ffffff",
                "primary_color": "#64b5f6",
                "secondary_color": "#81c784",
                "accent_color": "#e57373",
                "border_color": "#424242"
            },
            "traditional": {
                "background_color": "#f5f5dc",
                "text_color": "#8b4513",
                "primary_color": "#d2691e",
                "secondary_color": "#228b22",
                "accent_color": "#dc143c",
                "border_color": "#deb887"
            }
        }
    
    def get_theme(self, theme_name: str = "traditional") -> Dict[str, str]:
        """获取主题"""
        return self.themes.get(theme_name, self.themes["traditional"])

class MultiEndInterface:
    """多端适配界面系统"""
    
    def __init__(self):
        self.theme_manager = UITheme()
        self.current_theme = "traditional"
        self.layouts = {
            "home": ResponsiveLayout("home"),
            "personalized_plan": ResponsiveLayout("personalized_plan"),
            "health_data": ResponsiveLayout("health_data"),
            "solar_term": ResponsiveLayout("solar_term"),
            "massage": ResponsiveLayout("massage"),  # 新增按摩页面
            "settings": ResponsiveLayout("settings")
        }
        self._initialize_ui_components()
    
    def _initialize_ui_components(self):
        """初始化UI组件"""
        # 初始化首页组件
        self._setup_home_page()
        
        # 初始化个性化方案页面组件
        self._setup_personalized_plan_page()
        
        # 初始化健康数据页面组件
        self._setup_health_data_page()
        
        # 初始化节气养生页面组件
        self._setup_solar_term_page()
        
        # 初始化按摩页面组件
        self._setup_massage_page()
        
        # 初始化设置页面组件
        self._setup_settings_page()
    
    def _setup_home_page(self):
        """设置首页组件"""
        home_layout = self.layouts["home"]
        
        # 添加组件
        home_layout.add_component(UIComponent(
            "header",
            "header",
            {
                "title": "节气养生智能规划",
                "subtitle": "未病先防，个性化养生",
                "show_logo": True,
                "show_user_profile": True
            }
        ))
        
        home_layout.add_component(UIComponent(
            "sidebar",
            "sidebar",
            {
                "navigation_items": [
                    {"id": "home", "label": "首页", "icon": "🏠"},
                    {"id": "personalized_plan", "label": "个性化方案", "icon": "📋"},
                    {"id": "health_data", "label": "健康数据", "icon": "📊"},
                    {"id": "solar_term", "label": "节气养生", "icon": "🌿"},
                    {"id": "massage", "label": "智能按摩", "icon": "💆"},
                    {"id": "settings", "label": "设置", "icon": "⚙️"}
                ]
            }
        ))
        
        home_layout.add_component(UIComponent(
            "health_dashboard",
            "dashboard",
            {
                "user_health_status": {
                    "constitution_type": "气虚质",
                    "health_score": 75,
                    "risk_level": "低",
                    "last_update": datetime.now().isoformat()
                },
                "widgets": [
                    {"id": "today_recommendation", "title": "今日推荐", "content": "多喝黄芪茶，适度运动"},
                    {"id": "current_solar_term", "title": "当前节气", "content": "小寒"},
                    {"id": "health_trend", "title": "健康趋势", "content": "稳步提升"}
                ]
            }
        ))
        
        home_layout.add_component(UIComponent(
            "quick_actions",
            "quick_actions",
            {
                "actions": [
                    {"id": "generate_plan", "label": "生成方案", "icon": "✨"},
                    {"id": "log_data", "label": "记录数据", "icon": "📝"},
                    {"id": "view_trends", "label": "查看趋势", "icon": "📈"}
                ]
            }
        ))
    
    def _setup_personalized_plan_page(self):
        """设置个性化方案页面组件"""
        plan_layout = self.layouts["personalized_plan"]
        
        plan_layout.add_component(UIComponent(
            "plan_header",
            "header",
            {
                "title": "个性化养生方案",
                "back_button": True,
                "share_button": True
            }
        ))
        
        plan_layout.add_component(UIComponent(
            "plan_details",
            "detail_card",
            {
                "plan_id": "plan_001",
                "generated_at": datetime.now().isoformat(),
                "valid_until": (datetime.now().replace(month=datetime.now().month + 1)).isoformat(),
                "health_focus": "冬季养生",
                "constitution_type": "气虚质",
                "current_solar_term": "小寒",
                "season": "冬季"
            }
        ))
        
        plan_layout.add_component(UIComponent(
            "diet_recommendations",
            "section",
            {
                "title": "饮食建议",
                "principle": "冬季饮食原则",
                "recommended_food": ["黄芪", "党参", "山药", "红枣", "银耳"],
                "avoid_food": ["生冷", "油腻", "辛辣刺激", "海鲜"],
                "recipes": [
                    {"id": "recipe_001", "name": "黄芪党参鸡汤", "ingredients": ["黄芪", "党参", "鸡肉", "红枣"]},
                    {"id": "recipe_002", "name": "山药粥", "ingredients": ["山药", "大米", "红枣"]}
                ]
            }
        ))
        
        plan_layout.add_component(UIComponent(
            "lifestyle_recommendations",
            "section",
            {
                "title": "生活方式建议",
                "exercise": "建议每天进行30分钟温和运动，如散步、太极拳",
                "sleep": "建议每天保持7-8小时睡眠，睡前避免使用电子设备",
                "emotion_management": "保持心情平和，避免抑郁",
                "clothing": "注意保暖，避免受凉"
            }
        ))
        
        plan_layout.add_component(UIComponent(
            "massage_recommendations",
            "section",
            {
                "title": "按摩建议",
                "points": ["足三里", "三阴交", "太渊", "鱼际", "肺俞"],
                "frequency": "每周3-4次",
                "technique": "轻柔按摩",
                "show_3d_model": True  # AR/VR端显示3D穴位模型
            }
        ))
    
    def _setup_health_data_page(self):
        """设置健康数据页面组件"""
        data_layout = self.layouts["health_data"]
        
        data_layout.add_component(UIComponent(
            "data_header",
            "header",
            {
                "title": "健康数据",
                "back_button": True,
                "add_button": True
            }
        ))
        
        data_layout.add_component(UIComponent(
            "data_overview",
            "dashboard",
            {
                "metrics": [
                    {"id": "fatigue", "label": "疲劳程度", "value": 0.5, "unit": "", "trend": "down"},
                    {"id": "sleep_quality", "label": "睡眠质量", "value": 0.7, "unit": "", "trend": "up"},
                    {"id": "stress_level", "label": "压力水平", "value": 0.3, "unit": "", "trend": "stable"},
                    {"id": "digestion", "label": "消化功能", "value": 0.6, "unit": "", "trend": "up"},
                    {"id": "immune_function", "label": "免疫功能", "value": 0.8, "unit": "", "trend": "stable"}
                ],
                "time_range": "近30天"
            }
        ))
        
        data_layout.add_component(UIComponent(
            "data_charts",
            "chart_container",
            {
                "charts": [
                    {"id": "trend_chart", "type": "line", "title": "健康趋势", "data": []},
                    {"id": "distribution_chart", "type": "pie", "title": "体质分布", "data": []}
                ]
            }
        ))
        
        data_layout.add_component(UIComponent(
            "data_log",
            "list",
            {
                "title": "数据记录",
                "items": [
                    {
                        "id": "log_001",
                        "date": "2026-01-12",
                        "fatigue": 0.5,
                        "sleep_quality": 0.7,
                        "stress_level": 0.3
                    },
                    {
                        "id": "log_002",
                        "date": "2026-01-11",
                        "fatigue": 0.6,
                        "sleep_quality": 0.6,
                        "stress_level": 0.4
                    }
                ]
            }
        ))
    
    def _setup_solar_term_page(self):
        """设置节气养生页面组件"""
        solar_layout = self.layouts["solar_term"]
        
        solar_layout.add_component(UIComponent(
            "solar_header",
            "header",
            {
                "title": "节气养生",
                "back_button": True,
                "search_button": True
            }
        ))
        
        solar_layout.add_component(UIComponent(
            "current_solar_term",
            "card",
            {
                "name": "小寒",
                "date": "2026-01-06 11:23:00",
                "end_date": "2026-01-20 04:39:00",
                "season": "冬季",
                "health_focus": "冬季养生",
                "description": "小寒是二十四节气中的第二十三个节气，标志着冬季时节的正式开始。"
            }
        ))
        
        solar_layout.add_component(UIComponent(
            "solar_term_list",
            "grid",
            {
                "title": "全年二十四节气",
                "solar_terms": [
                    {"id": "lichun", "name": "立春", "month": 2, "health_focus": "养肝护肝"},
                    {"id": "yushui", "name": "雨水", "month": 2, "health_focus": "养肝护肝"},
                    {"id": "jingzhe", "name": "惊蛰", "month": 3, "health_focus": "养肝护肝"},
                    {"id": "chunfen", "name": "春分", "month": 3, "health_focus": "养肝护肝"},
                    {"id": "qingming", "name": "清明", "month": 4, "health_focus": "养肝护肝"},
                    {"id": "guyu", "name": "谷雨", "month": 4, "health_focus": "养肝护肝"}
                    # 其他节气...
                ],
                "grid_columns": 3  # 桌面端3列，移动端1列
            }
        ))
        
        solar_layout.add_component(UIComponent(
            "solar_health_knowledge",
            "article",
            {
                "title": "小寒养生知识",
                "content": "小寒时节，天气寒冷，人体阳气内敛，养生重点在于养肾藏精...",
                "show_3d_visualization": True  # AR/VR端显示3D可视化
            }
        ))
    
    def _setup_settings_page(self):
        """设置页面组件"""
        settings_layout = self.layouts["settings"]
        
        settings_layout.add_component(UIComponent(
            "settings_header",
            "header",
            {
                "title": "设置",
                "back_button": True
            }
        ))
        
        settings_layout.add_component(UIComponent(
            "user_profile",
            "form",
            {
                "title": "用户信息",
                "fields": [
                    {"id": "user_id", "label": "用户ID", "type": "text", "value": "demo_user_001", "readonly": True},
                    {"id": "name", "label": "姓名", "type": "text", "value": "张三"},
                    {"id": "age", "label": "年龄", "type": "number", "value": 40},
                    {"id": "gender", "label": "性别", "type": "select", "options": ["男", "女"], "value": "男"},
                    {"id": "constitution_type", "label": "体质类型", "type": "select", "options": ["平和质", "气虚质", "阳虚质", "阴虚质", "痰湿质"], "value": "气虚质"}
                ]
            }
        ))
        
        settings_layout.add_component(UIComponent(
            "app_settings",
            "form",
            {
                "title": "应用设置",
                "fields": [
                    {"id": "theme", "label": "主题", "type": "select", "options": ["传统", "浅色", "深色"], "value": "传统"},
                    {"id": "notifications", "label": "通知", "type": "switch", "value": True},
                    {"id": "language", "label": "语言", "type": "select", "options": ["中文", "英文"], "value": "中文"},
                    {"id": "data_sharing", "label": "数据共享", "type": "switch", "value": False}
                ]
            }
        ))
    
    def _setup_massage_page(self):
        """设置按摩页面组件"""
        massage_layout = self.layouts["massage"]
        
        massage_layout.add_component(UIComponent(
            "massage_header",
            "header",
            {
                "title": "中医智能按摩",
                "subtitle": "个性化体质按摩方案",
                "back_button": True
            }
        ))
        
        massage_layout.add_component(UIComponent(
            "constitution_assessment",
            "section",
            {
                "title": "体质评估",
                "description": "完成体质评估，获取个性化按摩方案",
                "assessment_status": "已完成",
                "constitution_type": "气虚质",
                "assessment_date": "2026-01-13",
                "start_assessment_button": True,
                "assessment_details_button": True
            }
        ))
        
        massage_layout.add_component(UIComponent(
            "massage_plan",
            "card",
            {
                "title": "个性化按摩方案",
                "constitution_type": "气虚质",
                "recommended_points": ["百会", "风池", "肩井", "足三里", "三阴交"],
                "avoid_points": [],
                "preferred_techniques": ["轻柔按压", "温和按压", "揉捏"],
                "pressure_modification": 0.8,
                "duration_modification": 1.2,
                "recommended_frequency": "每周3-4次",
                "show_plan_details_button": True,
                "start_massage_button": True
            }
        ))
        
        massage_layout.add_component(UIComponent(
            "massage_execution",
            "section",
            {
                "title": "按摩执行",
                "status": "就绪",
                "current_step": 0,
                "total_steps": 0,
                "execution_controls": {
                    "start": True,
                    "pause": False,
                    "stop": False,
                    "emergency_stop": True
                },
                "massage_mode": "模拟模式",
                "available_modes": ["模拟模式", "真实机器人模式"]
            }
        ))
        
        massage_layout.add_component(UIComponent(
            "massage_history",
            "list",
            {
                "title": "按摩历史记录",
                "items": [
                    {
                        "id": "massage_001",
                        "date": "2026-01-12",
                        "duration": "30分钟",
                        "type": "个性化按摩",
                        "feedback": "良好"
                    },
                    {
                        "id": "massage_002",
                        "date": "2026-01-10",
                        "duration": "25分钟",
                        "type": "全身放松",
                        "feedback": "很好"
                    }
                ],
                "show_more_button": True
            }
        ))
    
    def render_page(self, page_id: str, device_type: DeviceType) -> Dict[str, Any]:
        """渲染指定页面"""
        if page_id not in self.layouts:
            return {"error": f"页面 {page_id} 不存在"}
        
        layout = self.layouts[page_id]
        
        # 根据设备类型选择合适的布局渲染器
        if device_type == DeviceType.AR_VR:
            # 为AR/VR端生成3D布局
            arvr_layout = ARVRLayout(f"{page_id}_arvr")
            # 复制核心组件到AR/VR布局
            for component in layout.components:
                arvr_layout.add_component(component)
            return arvr_layout.render(device_type)
        elif device_type == DeviceType.DESKTOP:
            # 使用桌面布局
            desktop_layout = DesktopLayout(f"{page_id}_desktop")
            for component in layout.components:
                desktop_layout.add_component(component)
            return desktop_layout.render(device_type)
        elif device_type == DeviceType.MOBILE:
            # 使用移动布局
            mobile_layout = MobileLayout(f"{page_id}_mobile")
            for component in layout.components:
                mobile_layout.add_component(component)
            return mobile_layout.render(device_type)
        else:
            # 默认使用响应式布局
            return layout.render(device_type)
    
    def update_component_content(self, page_id: str, component_id: str, new_content: Dict[str, Any]):
        """更新组件内容"""
        if page_id in self.layouts:
            component = self.layouts[page_id].get_component(component_id)
            if component:
                component.update_content(new_content)
                return True
        return False
    
    def set_theme(self, theme_name: str):
        """设置主题"""
        if theme_name in self.theme_manager.themes:
            self.current_theme = theme_name
            return True
        return False
    
    def get_theme(self) -> Dict[str, str]:
        """获取当前主题"""
        return self.theme_manager.get_theme(self.current_theme)
    
    def get_supported_devices(self) -> List[str]:
        """获取支持的设备类型"""
        return [device.value for device in DeviceType]
    
    def get_interaction_modes(self, device_type: DeviceType) -> List[str]:
        """获取设备支持的交互方式"""
        interaction_modes = {
            DeviceType.DESKTOP: [InteractionMode.MOUSE_KEYBOARD.value, InteractionMode.VOICE.value],
            DeviceType.MOBILE: [InteractionMode.TOUCH.value, InteractionMode.VOICE.value],
            DeviceType.AR_VR: [InteractionMode.SPATIAL.value, InteractionMode.VOICE.value]
        }
        return interaction_modes[device_type]

# 测试代码
if __name__ == "__main__":
    print("🎋 多端适配界面系统测试")
    print("=" * 60)
    
    # 创建多端适配界面系统
    interface = MultiEndInterface()
    
    # 测试渲染不同设备的首页
    print("\n📱 测试渲染移动端首页")
    mobile_home = interface.render_page("home", DeviceType.MOBILE)
    print(f"   布局类型: {mobile_home['layout_type']}")
    print(f"   设备类型: {mobile_home['device_type']}")
    print(f"   组件数量: {len(mobile_home['components'])}")
    
    print("\n🖥️  测试渲染桌面端首页")
    desktop_home = interface.render_page("home", DeviceType.DESKTOP)
    print(f"   布局类型: {desktop_home['layout_type']}")
    print(f"   设备类型: {desktop_home['device_type']}")
    print(f"   组件数量: {len(desktop_home['components'])}")
    
    print("\n🥽 测试渲染AR/VR端首页")
    arvr_home = interface.render_page("home", DeviceType.AR_VR)
    print(f"   布局类型: {arvr_home['layout_type']}")
    print(f"   设备类型: {arvr_home['device_type']}")
    print(f"   组件数量: {len(arvr_home['components'])}")
    print(f"   空间配置: {arvr_home.get('spatial_config')}")
    print(f"   AR/VR特性: {arvr_home.get('features')}")
    
    # 测试渲染个性化方案页面
    print("\n📋 测试渲染个性化方案页面")
    plan_page = interface.render_page("personalized_plan", DeviceType.MOBILE)
    print(f"   布局类型: {plan_page['layout_type']}")
    print(f"   设备类型: {plan_page['device_type']}")
    print(f"   组件数量: {len(plan_page['components'])}")
    
    # 测试渲染智能按摩页面
    print("\n💆 测试渲染智能按摩页面")
    massage_page = interface.render_page("massage", DeviceType.MOBILE)
    print(f"   布局类型: {massage_page['layout_type']}")
    print(f"   设备类型: {massage_page['device_type']}")
    print(f"   组件数量: {len(massage_page['components'])}")
    
    # 测试主题设置
    print("\n🎨 测试主题设置")
    print(f"   当前主题: {interface.current_theme}")
    interface.set_theme("dark")
    print(f"   设置主题为深色: {interface.get_theme()}")
    
    # 测试交互方式
    print("\n🤝 测试交互方式")
    for device in DeviceType:
        interaction_modes = interface.get_interaction_modes(device)
        print(f"   {device.value}支持的交互方式: {', '.join(interaction_modes)}")
    
    print("\n" + "=" * 60)
    print("🎉 多端适配界面系统测试完成！")
    print("=" * 60)
