# 中医诊断按摩系统 - PowerShell打包脚本

$currentDir = Get-Location
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$zipFilename = "tcm_massage_system_$timestamp.zip"
$zipPath = Join-Path $currentDir $zipFilename

Write-Host "=" * 60
Write-Host "        中医诊断按摩系统 - 打包工具"
Write-Host "=" * 60
Write-Host ""
Write-Host "🔍 正在准备打包..."
Write-Host "📁 目标文件: $zipFilename"
Write-Host "-" * 60

# 核心文件列表
$coreFiles = @(
    "tcm_enhanced_system.py",
    "phase2_ml_visualization.py",
    "phase3_complete_system.py",
    "tcm_web_interface.html",
    "tcm_mobile_app.html",
    "test_enhanced_system.py",
    "test_phase2.py",
    "example_usage.py",
    "massage_learner.py",
    "massage_demo.py",
    "tcm_main.py",
    "README_TCM_INTEGRATION.md",
    "OPTIMIZATION_PHASE1.md",
    "PHASE2_SUMMARY.md",
    "PHASE2_COMPLETE.md",
    "PHASE3_COMPLETE.md",
    "PROJECT_SUMMARY.md",
    "FINAL_COMPLETE.md",
    "README_massage.md",
    "README_meridian.md",
    "requirements.txt",
    "massage_system.ini",
    "api_integration.py",
    "rest_api.py"
)

$filesToAdd = @()

# 检查并添加核心文件
Write-Host "`n📋 检查核心文件..."
foreach ($file in $coreFiles) {
    $filePath = Join-Path $currentDir $file
    if (Test-Path $filePath) {
        $filesToAdd += $filePath
        Write-Host "✅ 找到: $file"
    } else {
        Write-Host "⚠️ 未找到: $file"
    }
}

# 添加其他相关文件
Write-Host "`n🔍 扫描其他相关文件..."
$allFiles = Get-ChildItem -Path $currentDir -File

foreach ($file in $allFiles) {
    $fileName = $file.Name
    
    # 跳过已包含的文件
    if ($coreFiles -contains $fileName) {
        continue
    }
    
    # 添加Python文件
    if ($fileName -like "*.py" -and ($fileName -like "tcm*" -or $fileName -like "massage*" -or $fileName -like "test*")) {
        $filesToAdd += $file.FullName
        Write-Host "✅ 添加: $fileName"
    }
    
    # 添加文档文件
    if ($fileName -like "*.md" -or $fileName -like "*.txt" -or $fileName -like "*.ini") {
        if (-not ($filesToAdd -contains $file.FullName)) {
            $filesToAdd += $file.FullName
            Write-Host "✅ 添加: $fileName"
        }
    }
    
    # 添加HTML文件
    if ($fileName -like "*.html") {
        if (-not ($filesToAdd -contains $file.FullName)) {
            $filesToAdd += $file.FullName
            Write-Host "✅ 添加: $fileName"
        }
    }
}

# 创建README文件
Write-Host "`n📄 创建使用说明..."
$readmeContent = @"
中医诊断按摩系统
================

📦 版本：3.0 (完整三阶段)
📅 日期：$(Get-Date -Format "yyyy-MM-dd")

说明
----

本压缩包包含完整的中医诊断按摩系统，包含：

核心程序
--------
phase3_complete_system.py     - 第三阶段完整系统
phase2_ml_visualization.py    - 第二阶段系统
tcm_enhanced_system.py        - 第一阶段系统

Web界面
--------
tcm_mobile_app.html          - 移动端PWA应用（推荐）
tcm_web_interface.html       - 桌面端Web界面

测试文件
--------
test_phase2.py               - 第二阶段测试
test_enhanced_system.py      - 第一阶段测试

文档
--------
FINAL_COMPLETE.md            - 最终总结文档
PHASE3_COMPLETE.md           - 第三阶段文档
PHASE2_COMPLETE.md           - 第二阶段文档
其他*.md文件                 - 相关文档

其他文件
--------
requirements.txt             - Python依赖
massage_system.ini           - 配置文件

使用方法
--------

1. 快速使用（推荐）：
   直接双击打开 tcm_mobile_app.html 或 tcm_web_interface.html

2. Python API使用：
   确保安装了Python，然后运行
   from phase3_complete_system import Phase3IntegratedSystem
   system = Phase3IntegratedSystem()
   system.initialize("mobile")

3. 运行测试：
   pip install pytest
   pytest test_phase2.py -v

系统功能
--------

第一阶段：数据库、缓存、REST API、错误处理
第二阶段：机器学习、数据可视化、Web界面、单元测试
第三阶段：移动端PWA、AI助手、硬件集成、多模态诊断

联系方式
--------

更多问题请查看文档文件。
"@

$readmePath = Join-Path $currentDir "README_PACKAGE.txt"
Set-Content -Path $readmePath -Value $readmeContent -Encoding UTF8
$filesToAdd += $readmePath

# 创建压缩包
Write-Host "`n📦 正在创建压缩包..."

if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

# 使用PowerShell的Compress-Archive
Compress-Archive -Path $filesToAdd -DestinationPath $zipPath -CompressionLevel Optimal

# 删除临时README
Remove-Item $readmePath -Force

# 显示结果
$zipFile = Get-Item $zipPath
Write-Host "`n" + "=" * 60
Write-Host "🎉 打包完成!"
Write-Host "=" * 60
Write-Host "📦 文件: $zipFilename"
Write-Host "📄 文件数: $($filesToAdd.Count)"
Write-Host "📊 总大小: $([math]::Round($zipFile.Length / 1KB, 2)) KB"
Write-Host "📍 位置: $zipPath"
Write-Host "=" * 60
Write-Host "`n🎊 所有工作已完成!"
