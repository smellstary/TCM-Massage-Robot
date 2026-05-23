
$sourceDir = "d:\Users\51498\.venv\Lib\site-packages\image_eval\__pycache__\.venv\Lib\site-packages"
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$zipPath = Join-Path $sourceDir "TCM_Massage_System_$timestamp.zip"

# 创建临时目录
$tempDir = Join-Path $sourceDir "temp_$timestamp"
New-Item -ItemType Directory -Path $tempDir -Force | Out-Null

# 复制需要的文件
$extensions = @("*.py", "*.html", "*.md", "*.ini", "*.txt")
$excludedFiles = @("package_tcm_system.py", "create_zip.py", "simple_zip.py", "compress_project.py", "create_tcm_package.py", "打包优化系统.py", "package_tcm.ps1")

Write-Host "正在收集文件..."
foreach ($ext in $extensions) {
    Get-ChildItem -Path $sourceDir -Filter $ext -File | Where-Object { $_.Name -notin $excludedFiles } | ForEach-Object {
        Copy-Item -Path $_.FullName -Destination $tempDir
        Write-Host "已复制: $($_.Name)"
    }
}

# 创建README.txt
$readmeContent = @"
TCM Massage System - 中医按摩系统
==================================

文件说明：
- *.py: Python源代码文件
- *.html: 网页界面文件
- *.md: Markdown文档
- *.ini: 配置文件
- *.txt: 文本文件

主要功能：
1. 中医按摩系统
2. 穴位定位与视觉定位
3. 压力传感器控制
4. 语音引导
5. 健康画像管理
6. 多端接口
7. 等等...

使用方法：
1. 解压到任意目录
2. 确保安装了requirements.txt中的依赖
3. 运行tcm_main.py或main.py启动系统

创建时间：$(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
"@
$readmePath = Join-Path $tempDir "README.txt"
Set-Content -Path $readmePath -Value $readmeContent -Encoding UTF8
Write-Host "已创建: README.txt"

# 压缩文件
Write-Host "`n正在创建压缩包..."
Compress-Archive -Path (Join-Path $tempDir "*") -DestinationPath $zipPath -Force

# 清理临时目录
Remove-Item -Path $tempDir -Recurse -Force

Write-Host "`n压缩包创建完成: $zipPath"
