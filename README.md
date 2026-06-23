# FileCompressTool - 文件压缩工具

一个功能完整的文件压缩与解压工具，基于现代Web界面的美观设计。

## 📦 版本说明

### **Web 版本 (推荐)** - `filecompresstool_web.exe`
- 基于 HTML/CSS/JavaScript 的现代化界面
- 可自选界面风格
- 支持拖拽上传
- 自动打开浏览器

**使用方法：**
```bash
# 直接运行
dist\filecompresstool_web.exe
```

运行后会自动打开浏览器访问 http://127.0.0.1:5000

## 🎯 支持的功能

- ✅ 文件压缩 (ZIP, TAR.GZ)
- ✅ 文件夹压缩
- ✅ 文件解压
- ✅ 支持多文件同时压缩
- ✅ 拖拽操作
- ✅ 进度显示
- ✅ 完整的错误处理

## 📋 支持的文件格式

- 文本文件: `.txt`, `.html`, `.md`, `.xml`, `.json`
- 代码文件: `.c`, `.cpp`, `.h`, `.java`, `.py`, `.js`, `.php`
- Office文档: `.docx`, `.doc`, `.xlsx`, `.xls`, `.pptx`, `.ppt`
- 其他: 所有文件格式都支持

## 🔧 从源码运行

**安装依赖：**
```bash
pip install -r requirements.txt
```

**运行Web版本：**
```bash
python web_app.py
```

## 🏗️ 重新打包

**打包Web版本：**
```bash
build_web.bat
```

## 📁 项目结构

```
rar/
├── dist/                          # 编译后的可执行文件
│   └── filecompresstool_web.exe   # Web版本
├── templates/                     # Web界面模板
│   └── index.html
        setting.html              
├── compress_tool.py              # 核心压缩功能
├── web_app.py                    # Web应用
├── build_web.bat                 # 打包脚本
├── filecompresstool_web.spec     # PyInstaller配置
└── requirements.txt              # 依赖列表
```

## ⚙️ 系统要求

- Windows 10/11
- Python 3.8+ (仅从源码运行时需要)
- 无额外依赖（打包后的exe包含所有必要文件）

## 📝 注意事项

- Web版本需要保持终端运行，关闭终端会停止服务
- 压缩大文件可能需要较长时间，请耐心等待
- 输出文件会保存在程序同级目录下

---
**享受你的文件压缩体验！** 🚀
