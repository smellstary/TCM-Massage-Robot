#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多设备控制器

功能：
1. 控制多端适配界面系统
2. 模拟不同设备的请求
3. 集成节气养生智能规划系统
4. 提供Web API接口
5. 演示多端适配功能
"""

import json
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from multi_end_interface import MultiEndInterface, DeviceType
from solar_term_health_planner import SolarTermHealthPlanner
from ai_expert_collaboration import AIExpertCollaborationFramework
from federated_learning_framework import FLHealthDataPrivacySystem

class MultiDeviceHandler(BaseHTTPRequestHandler):
    """处理多设备请求的HTTP处理器"""
    
    # 类变量，用于共享实例
    interface = None
    planner = None
    ai_collab = None
    fl_framework = None
    
    def _send_response(self, status_code, data):
        """发送HTTP响应"""
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8'))
    
    def do_GET(self):
        """处理GET请求"""
        try:
            # 解析路径和查询参数
            path = self.path.split('?')[0]
            query = {}
            if '?' in self.path:
                query_string = self.path.split('?')[1]
                for param in query_string.split('&'):
                    if '=' in param:
                        key, value = param.split('=', 1)
                        query[key] = value
            
            # 路由处理
            if path == '/api/devices':
                # 获取支持的设备类型
                devices = self.interface.get_supported_devices()
                self._send_response(200, {
                    'devices': devices,
                    'message': '支持的设备类型获取成功'
                })
                return
                
            elif path == '/api/pages':
                # 获取所有页面ID
                pages = list(self.interface.layouts.keys())
                self._send_response(200, {
                    'pages': pages,
                    'message': '页面列表获取成功'
                })
                return
                
            elif path.startswith('/api/pages/'):
                # 渲染指定页面
                page_id = path.split('/')[-1]
                device_type = query.get('device_type', 'desktop')
                
                # 转换设备类型
                device_type_map = {
                    'desktop': DeviceType.DESKTOP,
                    'mobile': DeviceType.MOBILE,
                    'ar_vr': DeviceType.AR_VR
                }
                
                if device_type not in device_type_map:
                    self._send_response(400, {
                        'error': f'不支持的设备类型: {device_type}',
                        'supported_devices': list(device_type_map.keys())
                    })
                    return
                
                # 渲染页面
                rendered_page = self.interface.render_page(page_id, device_type_map[device_type])
                self._send_response(200, {
                    'page': rendered_page,
                    'message': f'页面 {page_id} 渲染成功'
                })
                return
                
            elif path == '/api/themes':
                # 获取所有主题
                themes = list(self.interface.theme_manager.themes.keys())
                current_theme = self.interface.current_theme
                self._send_response(200, {
                    'themes': themes,
                    'current_theme': current_theme,
                    'message': '主题列表获取成功'
                })
                return
                
            elif path == '/api/interaction-modes':
                # 获取设备支持的交互方式
                device_type = query.get('device_type', 'desktop')
                device_type_map = {
                    'desktop': DeviceType.DESKTOP,
                    'mobile': DeviceType.MOBILE,
                    'ar_vr': DeviceType.AR_VR
                }
                
                if device_type not in device_type_map:
                    self._send_response(400, {
                        'error': f'不支持的设备类型: {device_type}',
                        'supported_devices': list(device_type_map.keys())
                    })
                    return
                
                interaction_modes = self.interface.get_interaction_modes(device_type_map[device_type])
                self._send_response(200, {
                    'interaction_modes': interaction_modes,
                    'device_type': device_type,
                    'message': '交互方式获取成功'
                })
                return
                
            elif path == '/api/health':
                # 健康检查
                self._send_response(200, {
                    'status': 'ok',
                    'timestamp': time.time(),
                    'services': {
                        'multi_end_interface': 'running',
                        'solar_term_health_planner': 'running',
                        'ai_expert_collaboration': 'running',
                        'federated_learning_framework': 'running'
                    }
                })
                return
                
            elif path == '/':
                # 主页面
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                html_content = '''
                <!DOCTYPE html>
                <html lang="zh-CN">
                <head>
                    <meta charset="UTF-8">
                    <meta name="viewport" content="width=device-width, initial-scale=1.0">
                    <title>节气养生智能规划 - 多端适配界面</title>
                    <style>
                        * {
                            margin: 0;
                            padding: 0;
                            box-sizing: border-box;
                        }
                        
                        body {
                            font-family: 'Microsoft YaHei', Arial, sans-serif;
                            background-color: #f5f5f5;
                            color: #333;
                            line-height: 1.6;
                        }
                        
                        .container {
                            max-width: 1200px;
                            margin: 0 auto;
                            padding: 20px;
                        }
                        
                        h1 {
                            color: #4a90e2;
                            text-align: center;
                            margin-bottom: 30px;
                            font-size: 2.5em;
                        }
                        
                        h2 {
                            color: #333;
                            margin: 20px 0 15px 0;
                            font-size: 1.5em;
                        }
                        
                        .device-section {
                            background: white;
                            border-radius: 8px;
                            padding: 20px;
                            margin: 20px 0;
                            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                        }
                        
                        .device-buttons {
                            display: flex;
                            gap: 15px;
                            margin: 20px 0;
                            flex-wrap: wrap;
                        }
                        
                        button {
                            background-color: #4a90e2;
                            color: white;
                            border: none;
                            padding: 12px 20px;
                            border-radius: 4px;
                            cursor: pointer;
                            font-size: 16px;
                            transition: background-color 0.3s;
                        }
                        
                        button:hover {
                            background-color: #357abd;
                        }
                        
                        button:active {
                            transform: translateY(1px);
                        }
                        
                        .api-endpoint {
                            background-color: #e8f4f8;
                            padding: 15px;
                            border-radius: 4px;
                            margin: 10px 0;
                            font-family: monospace;
                        }
                        
                        .response-area {
                            background-color: #f0f0f0;
                            padding: 15px;
                            border-radius: 4px;
                            margin: 15px 0;
                            max-height: 400px;
                            overflow-y: auto;
                            font-family: monospace;
                            white-space: pre-wrap;
                        }
                        
                        .instructions {
                            background-color: #fff3cd;
                            padding: 15px;
                            border-radius: 4px;
                            margin: 20px 0;
                            border-left: 4px solid #ffc107;
                        }
                        
                        .demo-links {
                            display: grid;
                            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                            gap: 15px;
                            margin: 20px 0;
                        }
                        
                        .demo-link {
                            background-color: #e3f2fd;
                            padding: 15px;
                            border-radius: 4px;
                            text-decoration: none;
                            color: #1976d2;
                            transition: background-color 0.3s;
                        }
                        
                        .demo-link:hover {
                            background-color: #bbdefb;
                        }
                        
                        .section {
                            margin: 30px 0;
                        }
                    </style>
                </head>
                <body>
                    <div class="container">
                        <h1>🎋 节气养生智能规划 - 多端适配界面演示</h1>
                        
                        <div class="instructions">
                            <h3>使用说明：</h3>
                            <ul>
                                <li>本系统支持桌面端、移动端和AR/VR端的适配</li>
                                <li>点击下方按钮测试不同设备的页面渲染</li>
                                <li>使用API端点可以集成到各种前端框架中</li>
                            </ul>
                        </div>
                        
                        <div class="section">
                            <h2>🌐 可用API端点</h2>
                            <div class="api-endpoint">GET /api/devices - 获取支持的设备类型</div>
                            <div class="api-endpoint">GET /api/pages - 获取所有页面列表</div>
                            <div class="api-endpoint">GET /api/pages/{page_id}?device_type={device_type} - 渲染指定页面</div>
                            <div class="api-endpoint">GET /api/themes - 获取所有主题</div>
                            <div class="api-endpoint">GET /api/interaction-modes?device_type={device_type} - 获取设备支持的交互方式</div>
                            <div class="api-endpoint">GET /api/health - 健康检查</div>
                        </div>
                        
                        <div class="section">
                            <h2>📱 设备类型演示</h2>
                            <div class="device-buttons">
                                <button onclick="renderPage('home', 'desktop')">桌面端 - 首页</button>
                                <button onclick="renderPage('home', 'mobile')">移动端 - 首页</button>
                                <button onclick="renderPage('home', 'ar_vr')">AR/VR端 - 首页</button>
                            </div>
                            <div class="device-buttons">
                                <button onclick="renderPage('personalized_plan', 'desktop')">桌面端 - 个性化方案</button>
                                <button onclick="renderPage('personalized_plan', 'mobile')">移动端 - 个性化方案</button>
                                <button onclick="renderPage('personalized_plan', 'ar_vr')">AR/VR端 - 个性化方案</button>
                            </div>
                            <div class="device-buttons">
                                <button onclick="renderPage('health_data', 'desktop')">桌面端 - 健康数据</button>
                                <button onclick="renderPage('health_data', 'mobile')">移动端 - 健康数据</button>
                                <button onclick="renderPage('health_data', 'ar_vr')">AR/VR端 - 健康数据</button>
                            </div>
                        </div>
                        
                        <div class="section">
                            <h2>📋 响应结果</h2>
                            <div class="response-area" id="responseArea">点击上方按钮查看渲染结果...</div>
                        </div>
                        
                        <div class="section">
                            <h2>🔗 快速访问链接</h2>
                            <div class="demo-links">
                                <a href="/api/pages/home?device_type=desktop" class="demo-link" target="_blank">
                                    桌面端首页 API
                                </a>
                                <a href="/api/pages/home?device_type=mobile" class="demo-link" target="_blank">
                                    移动端首页 API
                                </a>
                                <a href="/api/pages/home?device_type=ar_vr" class="demo-link" target="_blank">
                                    AR/VR端首页 API
                                </a>
                                <a href="/api/devices" class="demo-link" target="_blank">
                                    支持的设备类型
                                </a>
                                <a href="/api/pages" class="demo-link" target="_blank">
                                    所有页面列表
                                </a>
                                <a href="/api/health" class="demo-link" target="_blank">
                                    健康检查
                                </a>
                            </div>
                        </div>
                    </div>
                    
                    <script>
                        function renderPage(pageId, deviceType) {
                            const button = event.target;
                            const originalText = button.textContent;
                            button.textContent = '渲染中...';
                            button.disabled = true;
                            
                            fetch(`/api/pages/${pageId}?device_type=${deviceType}`)
                                .then(response => response.json())
                                .then(data => {
                                    const responseArea = document.getElementById('responseArea');
                                    responseArea.textContent = JSON.stringify(data, null, 2);
                                })
                                .catch(error => {
                                    const responseArea = document.getElementById('responseArea');
                                    responseArea.textContent = '错误: ' + error.message;
                                })
                                .finally(() => {
                                    button.textContent = originalText;
                                    button.disabled = false;
                                });
                        }
                    </script>
                </body>
                </html>
                '''
                self.wfile.write(html_content.encode('utf-8'))
                return
                
            else:
                # 未知路径
                self._send_response(404, {
                    'error': f'未知路径: {path}',
                    'message': '请求的资源不存在'
                })
                return
                
        except Exception as e:
            self._send_response(500, {
                'error': str(e),
                'message': '服务器内部错误'
            })
            return
    
    def do_POST(self):
        """处理POST请求"""
        try:
            # 解析请求体
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            request_data = json.loads(post_data.decode('utf-8'))
            
            # 解析路径
            path = self.path
            
            # 路由处理
            if path == '/api/set-theme':
                # 设置主题
                theme_name = request_data.get('theme_name')
                if not theme_name:
                    self._send_response(400, {
                        'error': '主题名称不能为空',
                        'message': '请提供有效的主题名称'
                    })
                    return
                
                success = self.interface.set_theme(theme_name)
                if success:
                    self._send_response(200, {
                        'success': True,
                        'current_theme': self.interface.current_theme,
                        'message': f'主题设置为 {theme_name} 成功'
                    })
                else:
                    self._send_response(400, {
                        'success': False,
                        'error': f'不支持的主题: {theme_name}',
                        'supported_themes': list(self.interface.theme_manager.themes.keys()),
                        'message': '主题设置失败'
                    })
                return
                
            elif path == '/api/update-component':
                # 更新组件内容
                page_id = request_data.get('page_id')
                component_id = request_data.get('component_id')
                new_content = request_data.get('new_content')
                
                if not page_id or not component_id or not new_content:
                    self._send_response(400, {
                        'error': '缺少必要参数',
                        'message': '请提供 page_id, component_id 和 new_content'
                    })
                    return
                
                success = self.interface.update_component_content(page_id, component_id, new_content)
                if success:
                    self._send_response(200, {
                        'success': True,
                        'message': f'组件 {component_id} 更新成功'
                    })
                else:
                    self._send_response(400, {
                        'success': False,
                        'error': f'页面 {page_id} 或组件 {component_id} 不存在',
                        'message': '组件更新失败'
                    })
                return
                
            else:
                # 未知路径
                self._send_response(404, {
                    'error': f'未知路径: {path}',
                    'message': '请求的资源不存在'
                })
                return
                
        except json.JSONDecodeError:
            self._send_response(400, {
                'error': '无效的JSON格式',
                'message': '请求体必须是有效的JSON格式'
            })
            return
        except Exception as e:
            self._send_response(500, {
                'error': str(e),
                'message': '服务器内部错误'
            })
            return

def run_server(host='0.0.0.0', port=8000):
    """运行多设备控制器服务器"""
    # 初始化各系统
    MultiDeviceHandler.interface = MultiEndInterface()
    MultiDeviceHandler.planner = SolarTermHealthPlanner()
    MultiDeviceHandler.ai_collab = AIExpertCollaborationFramework()
    MultiDeviceHandler.fl_framework = FLHealthDataPrivacySystem()
    
    # 创建HTTP服务器
    server = HTTPServer((host, port), MultiDeviceHandler)
    print(f"🚀 多端适配界面控制器启动成功")
    print(f"📡 服务器地址: http://{host}:{port}")
    print(f"🌐 演示页面: http://{host}:{port}/")
    print(f"🔧 API根路径: http://{host}:{port}/api")
    print(f"\n按 Ctrl+C 停止服务器")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"\n🛑 服务器已停止")
        server.server_close()

# 主函数
if __name__ == "__main__":
    run_server()
