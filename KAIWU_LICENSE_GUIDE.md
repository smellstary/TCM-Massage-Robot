# Kaiwu SDK License 生成指南

## 一、凭证信息

您提供的 Kaiwu SDK 凭证：

```
user_id: 132262260126007298
sdk_code: t07FUrO714gVzvUS37nVkjFClO3zD6
```

## 二、生成流程

### 1. 自动生成方式

运行以下命令触发 License 生成：

```bash
python simple_license_gen.py
```

### 2. 手动生成方式

创建一个简单的 Python 脚本 `manual_license_gen.py`：

```python
from kaiwu.cim import CIMOptimizer
import numpy as np

# 创建简单的 Ising 矩阵
ising = np.array([[0, 1], [1, 0]])

# 初始化 CIM 优化器
optimizer = CIMOptimizer(task_name_prefix="massage")
optimizer.set_matrix(ising)

# 运行优化 - 首次运行会提示输入凭证
result = optimizer.solve()
print("优化完成!")
```

运行脚本：
```bash
python manual_license_gen.py
```

## 三、预期输出

首次运行时，控制台会提示：

```
请输入 user_id: 
请输入 sdk_code: 
```

输入您提供的凭证：
- user_id: `132262260126007298`
- sdk_code: `t07FUrO714gVzvUS37nVkjFClO3zD6`

## 四、License 存储位置

License 文件会自动生成并保存在：

- **Windows**: `C:\Users\您的用户名\.kaiwu\license`
- **Linux/macOS**: `~/.kaiwu/license`

## 五、验证 License

运行以下命令验证 License 是否生成：

```bash
python check_license.py
```

预期输出：
```
==================================================
检查 Kaiwu SDK License 状态
==================================================
License目录: C:\Users\51498/.kaiwu
License文件: C:\Users\51498/.kaiwu\license
✅ License目录已存在
目录内容: ['license']
✅ License文件已生成
文件大小: XXX bytes
✅ License文件内容:
... (License内容预览) ...
==================================================
```

## 六、常见问题与解决方案

### 1. License 目录不存在

**问题**: `❌ License目录不存在`

**解决方案**: 
- 确保正确运行了 CIMOptimizer.solve() 方法
- 确保在控制台中正确输入了凭证
- 检查是否有足够的权限创建目录

### 2. 凭证输入错误

**问题**: 提示 "Invalid user_id or sdk_code"

**解决方案**: 
- 仔细检查凭证是否正确输入
- 注意区分大小写
- 确保没有多余的空格或换行
- 联系 Kaiwu 官方确认凭证有效性

### 3. 网络连接问题

**问题**: 提示 "Network error" 或 "Connection timeout"

**解决方案**: 
- 确保网络连接正常
- 检查防火墙设置，允许 Python 访问网络
- 尝试使用代理（如果需要）

### 4. SDK 版本不匹配

**问题**: 提示版本相关错误

**解决方案**: 
- 确保使用的 SDK 版本与凭证匹配
- 检查 SDK 版本：`python -c "import kaiwu; print(kaiwu.__version__)"`
- 更新 SDK 到最新版本

## 七、使用建议

1. **首次使用**：在开发环境中生成 License，确保凭证正确
2. **批量部署**：生成 License 后，可以将 `.kaiwu` 目录复制到其他机器
3. **定期检查**：定期验证 License 的有效性
4. **备份 License**：定期备份 `.kaiwu/license` 文件
5. **联系支持**：遇到问题及时联系 Kaiwu 官方技术支持

## 八、技术支持

- Kaiwu 官方网站：https://www.kaiwu.com
- 技术支持邮箱：support@kaiwu.com
- 客服热线：400-XXX-XXXX

---

如果您在生成 License 过程中遇到任何问题，请随时联系技术支持！
