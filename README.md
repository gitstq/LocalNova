<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.8+-green.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License" />
  <img src="https://img.shields.io/badge/dependencies-zero-red.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Cross Platform" />
</p>

<h1 align="center">🚀 LocalNova</h1>

<p align="center">
  <strong>Lightweight Local Development Domain Intelligence Management Engine</strong><br/>
  轻量级本地开发域名智能管理引擎
</p>

<p align="center">
  <a href="#-简体中文">简体中文</a> ·
  <a href="#-繁體中文">繁體中文</a> ·
  <a href="#-english">English</a>
</p>

---

<a id="-简体中文"></a>

## 🎉 项目介绍

**LocalNova** 是一款轻量级本地开发域名智能管理引擎，专为解决开发者在本地开发中面临的端口管理痛点而设计。

### 💡 解决的痛点

每天开发时，你是否遇到过这些问题？

- ❌ `localhost:3000`、`localhost:3001`、`localhost:8080`……端口号难以记忆
- ❌ 多个项目同时开发时端口冲突频发
- ❌ 分享链接给同事时，端口号容易出错
- ❌ Cookie/跨域问题因端口不同而反复出现
- ❌ 每次启动项目都要回忆"这个项目跑在哪个端口来着？"

### ✨ LocalNova 的答案

```
http://myapp.localhost:19688  →  http://localhost:3000
http://api.localhost:19688    →  http://localhost:8080
http://admin.localhost:19688  →  http://localhost:5173
```

**一个命令，告别端口焦虑！**

### 🏷️ 自研差异化亮点

| 特性 | LocalNova | 其他同类工具 |
|---|---|---|
| **外部依赖** | ✅ 零依赖（纯Python标准库） | ❌ 需要Node.js/Go运行时 |
| **安装方式** | ✅ 单文件复制即用 | ❌ 需要npm/pip install |
| **框架检测** | ✅ 14+框架自动识别 | ⚠️ 仅支持部分框架 |
| **流量监控** | ✅ 内置实时统计仪表盘 | ❌ 无内置监控 |
| **多服务管理** | ✅ 同时管理多个项目 | ⚠️ 单项目限制 |
| **跨平台** | ✅ Windows/macOS/Linux | ⚠️ Windows支持有限 |

---

<a id="-核心特性"></a>

## ✨ 核心特性

- 🧠 **智能框架检测** — 自动识别 Next.js、Vite、Nuxt、Astro、React、Angular、Vue、Svelte、Django、Flask 等 **14+** 开发框架
- 🔗 **域名智能映射** — 将 `localhost:3000` 自动映射为 `myapp.localhost`，告别端口号记忆负担
- 🚦 **自动端口分配** — 智能分配空闲端口（4000-4999），彻底消除端口冲突
- 🔄 **轻量级反向代理** — 内置高性能HTTP反向代理，支持子域名路由到不同服务
- 📊 **实时流量监控** — 请求统计、响应时间分析、状态码分布、Top路径排行
- 🛠️ **多服务并行管理** — 同时运行多个开发服务，统一入口管理
- ⚙️ **YAML配置持久化** — 项目级和全局配置，一次设置永久生效
- 📦 **零外部依赖** — 纯Python标准库实现，单文件复制即用
- 💻 **精美TUI界面** — 彩色终端输出，服务状态一目了然
- 🌐 **跨平台兼容** — 完美支持 Windows、macOS、Linux

---

<a id="-快速开始"></a>

## 🚀 快速开始

### 📋 环境要求

- **Python 3.8+** （无需安装任何第三方库）

### 📥 安装

```bash
# 方式一：直接下载运行（推荐，零安装）
git clone https://github.com/gitstq/LocalNova.git
cd LocalNova
python3 run.py help

# 方式二：pip 安装
pip install .

# 安装后即可使用 localnova 命令
localnova help
```

### 🎯 基本使用

```bash
# 启动项目（自动检测框架、分配端口、注册域名）
python3 run.py dev ./my-react-app

# 输出示例：
#   🚀 LocalNova v1.0.0
#   Project:     my-react-app
#   Framework:   react
#   Port:        4000
#   Proxy Port:  19688
#   ✓ Service registered!
#   → http://my-react-app.localhost:19688
```

### 🔧 手动注册服务

```bash
# 注册 API 服务
python3 run.py add api 3001 "API Server" express

# 注册管理后台
python3 run.py add admin 5173 "Admin Panel" vite

# 查看所有服务
python3 run.py list

# 启动代理服务器
python3 run.py serve
```

---

<a id="-详细使用指南"></a>

## 📖 详细使用指南

### 🧠 自动框架检测

LocalNova 会自动检测你的项目使用的框架，并智能注入正确的启动参数：

| 框架 | 检测方式 | 自动注入参数 |
|---|---|---|
| Next.js | `next.config.js/ts` | `--port` `--hostname` |
| Vite | `vite.config.js/ts` | `--port` `--host` |
| Nuxt | `nuxt.config.js/ts` | `--port` `--host` |
| Astro | `astro.config.js/ts` | `--port` `--host` |
| React (CRA) | `package.json` dependencies | `PORT` 环境变量 |
| Angular | `angular.json` | `--port` `--host` |
| Vue CLI | `vue.config.js` | `--port` |
| SvelteKit | `svelte.config.js` | `--port` `--host` |
| Django | `manage.py` | 默认端口 |
| Flask | `requirements.txt` | `--port` `--host` |
| Express | `package.json` scripts | `PORT` 环境变量 |
| Remix | `remix.config.js` | `--port` |
| Gatsby | `gatsby-config.js/ts` | `--port` `--host` |
| Expo | `app.json/config.ts` | `--port` |

### 📊 流量监控

```bash
# 查看实时流量统计
python3 run.py stats

# 输出示例：
#   📊 Traffic Statistics
#   Total Requests:    156
#   Uptime:            320s
#   Req/sec:           0.49
#   Avg Duration:      23.5ms
#   P50 Duration:      12.0ms
#   P99 Duration:      156.3ms
#
#   Status Codes:
#     200: 142
#     304: 8
#     404: 6
```

### ⚙️ 配置管理

```bash
# 查看当前配置
python3 run.py config show

# 修改配置
python3 run.py config set verbose true
python3 run.py config set proxy_port 8080
python3 run.py config set auto_open_browser false

# 重置为默认配置
python3 run.py config reset
```

### 🖥️ Dashboard API

启动 `localnova serve` 后，可通过 API 获取服务状态：

```bash
# 健康检查
curl http://127.0.0.1:19688/api/health

# 服务列表
curl http://127.0.0.1:19688/api/services

# 流量统计
curl http://127.0.0.1:19688/api/stats
```

### 🏗️ 典型使用场景

**场景一：全栈开发（前端 + 后端）**

```bash
# 终端1：启动前端
python3 run.py dev ./frontend

# 终端2：注册后端API
python3 run.py add api 8080 "Backend API" express

# 终端3：启动代理
python3 run.py serve

# 现在可以同时访问：
# http://frontend.localhost:19688  → 前端应用
# http://api.localhost:19688      → 后端API
```

**场景二：微服务开发**

```bash
python3 run.py add user-service 3001 "User Service"
python3 run.py add order-service 3002 "Order Service"
python3 run.py add payment-service 3003 "Payment Service"
python3 run.py serve
```

---

<a id="-设计思路与迭代规划"></a>

## 💡 设计思路与迭代规划

### 🎨 设计理念

1. **零依赖哲学** — 不引入任何第三方库，确保最大兼容性和最小安装成本
2. **约定优于配置** — 自动检测框架和项目配置，减少手动设置
3. **渐进增强** — 简单场景一条命令搞定，复杂场景提供完整配置能力
4. **开发者体验优先** — 彩色输出、清晰错误提示、实时反馈

### 🔮 后续迭代计划

- [ ] **HTTPS 支持** — 自动生成本地CA证书，支持 `https://myapp.localhost`
- [ ] **Docker 集成** — 自动发现 Docker 容器服务并注册路由
- [ ] **Web Dashboard** — 浏览器内可视化服务管理和流量监控
- [ ] **VS Code 插件** — 一键启动并打开浏览器
- [ ] **服务发现** — 团队内网服务互相发现与访问
- [ ] **请求录制回放** — 记录API请求，支持回放用于调试
- [ ] **智能域名建议** — 基于 `package.json` 自动推断最佳域名

---

<a id="-打包与部署指南"></a>

## 📦 打包与部署指南

### 🐍 作为Python包安装

```bash
git clone https://github.com/gitstq/LocalNova.git
cd LocalNova
pip install .

# 全局命令可用
localnova dev ./my-project
```

### 📁 单文件部署

```bash
# 直接复制 src/localnova.py 到任意位置
cp src/localnova.py /usr/local/bin/localnova
chmod +x /usr/local/bin/localnova

# 或者在项目中引用
import sys
sys.path.insert(0, "path/to/src")
from localnova import main
main()
```

### 🐳 Docker 部署（规划中）

```dockerfile
FROM python:3.11-slim
COPY src/ /app/src/
COPY run.py /app/
WORKDIR /app
CMD ["python3", "run.py", "serve"]
```

---

<a id="-贡献指南"></a>

## 🤝 贡献指南

我们欢迎所有形式的贡献！无论是提交Bug、改进文档还是添加新功能。

### 📝 提交规范

请遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

```
feat: 新增功能
fix: 修复问题
docs: 文档更新
refactor: 代码重构
test: 测试相关
chore: 构建/工具链更新
```

### 🔄 贡献流程

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交改动：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 Pull Request

### 🐛 Issue 反馈

请使用 [GitHub Issues](https://github.com/gitstq/LocalNova/issues) 提交Bug或功能建议，包含：

- 问题描述
- 复现步骤
- 期望行为
- 实际行为
- 环境信息（OS、Python版本）

---

<a id="-开源协议"></a>

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2026 LocalNova Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

---

<a id="-繁體中文"></a>

## 🎉 專案介紹

**LocalNova** 是一款輕量級本地開發域名智慧管理引擎，專為解決開發者在本地開發中面臨的端口管理痛點而設計。

### 💡 解決的痛點

每天開發時，你是否遇到過這些問題？

- ❌ `localhost:3000`、`localhost:3001`、`localhost:8080`……端口號難以記憶
- ❌ 多個專案同時開發時端口衝突頻發
- ❌ 分享連結給同事時，端口號容易出錯
- ❌ Cookie/跨域問題因端口不同而反覆出現
- ❌ 每次啟動專案都要回憶「這個專案跑在哪個端口來著？」

### ✨ LocalNova 的答案

```
http://myapp.localhost:19688  →  http://localhost:3000
http://api.localhost:19688    →  http://localhost:8080
http://admin.localhost:19688  →  http://localhost:5173
```

**一個命令，告別端口焦慮！**

### 🏷️ 自研差異化亮點

| 特性 | LocalNova | 其他同類工具 |
|---|---|---|
| **外部依賴** | ✅ 零依賴（純Python標準庫） | ❌ 需要Node.js/Go執行時 |
| **安裝方式** | ✅ 單檔案複製即用 | ❌ 需要npm/pip install |
| **框架檢測** | ✅ 14+框架自動識別 | ⚠️ 僅支援部分框架 |
| **流量監控** | ✅ 內建即時統計儀表盤 | ❌ 無內建監控 |
| **多服務管理** | ✅ 同時管理多個專案 | ⚠️ 單專案限制 |
| **跨平台** | ✅ Windows/macOS/Linux | ⚠️ Windows支援有限 |

---

## ✨ 核心特性

- 🧠 **智慧框架檢測** — 自動識別 Next.js、Vite、Nuxt、Astro、React、Angular、Vue、Svelte、Django、Flask 等 **14+** 開發框架
- 🔗 **域名智慧映射** — 將 `localhost:3000` 自動映射為 `myapp.localhost`，告別端口號記憶負擔
- 🚦 **自動端口分配** — 智慧分配空閒端口（4000-4999），徹底消除端口衝突
- 🔄 **輕量級反向代理** — 內建高效能HTTP反向代理，支援子域名路由到不同服務
- 📊 **即時流量監控** — 請求統計、回應時間分析、狀態碼分佈、Top路徑排行
- 🛠️ **多服務並行管理** — 同時執行多個開發服務，統一入口管理
- ⚙️ **YAML配置持久化** — 專案級和全域配置，一次設定永久生效
- 📦 **零外部依賴** — 純Python標準庫實現，單檔案複製即用
- 💻 **精美TUI介面** — 彩色終端輸出，服務狀態一目了然
- 🌐 **跨平台相容** — 完美支援 Windows、macOS、Linux

---

## 🚀 快速開始

### 📋 環境要求

- **Python 3.8+** （無需安裝任何第三方庫）

### 📥 安裝

```bash
# 方式一：直接下載運行（推薦，零安裝）
git clone https://github.com/gitstq/LocalNova.git
cd LocalNova
python3 run.py help

# 方式二：pip 安裝
pip install .
```

### 🎯 基本使用

```bash
# 啟動專案（自動檢測框架、分配端口、註冊域名）
python3 run.py dev ./my-react-app

# 手動註冊服務
python3 run.py add api 3001 "API Server" express

# 查看所有服務
python3 run.py list

# 啟動代理伺服器
python3 run.py serve
```

---

## 📖 詳細使用指南

### 🧠 自動框架檢測

LocalNova 會自動檢測你的專案使用的框架，並智慧注入正確的啟動參數。支援 Next.js、Vite、Nuxt、Astro、React、Angular、Vue、SvelteKit、Django、Flask、Express、Remix、Gatsby、Expo 等 14+ 框架。

### 📊 流量監控

```bash
# 查看即時流量統計
python3 run.py stats
```

### ⚙️ 配置管理

```bash
# 查看當前配置
python3 run.py config show

# 修改配置
python3 run.py config set verbose true
python3 run.py config set proxy_port 8080

# 重置為預設配置
python3 run.py config reset
```

### 🏗️ 典型使用場景

**場景一：全端開發（前端 + 後端）**

```bash
# 終端1：啟動前端
python3 run.py dev ./frontend

# 終端2：註冊後端API
python3 run.py add api 8080 "Backend API" express

# 終端3：啟動代理
python3 run.py serve
```

---

## 💡 設計思路與迭代規劃

### 🎨 設計理念

1. **零依賴哲學** — 不引入任何第三方庫，確保最大相容性和最小安裝成本
2. **約定優於配置** — 自動檢測框架和專案配置，減少手動設定
3. **漸進增強** — 簡單場景一條命令搞定，複雜場景提供完整配置能力
4. **開發者體驗優先** — 彩色輸出、清晰錯誤提示、即時回饋

### 🔮 後續迭代計劃

- [ ] **HTTPS 支援** — 自動產生本地CA憑證
- [ ] **Docker 整合** — 自動發現 Docker 容器服務並註冊路由
- [ ] **Web Dashboard** — 瀏覽器內視覺化服務管理和流量監控
- [ ] **VS Code 外掛** — 一鍵啟動並開啟瀏覽器

---

## 📦 打包與部署指南

```bash
# 作為Python套件安裝
pip install .

# 單檔案部署
cp src/localnova.py /usr/local/bin/localnova
chmod +x /usr/local/bin/localnova
```

---

## 🤝 貢獻指南

歡迎所有形式的貢獻！請遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範提交程式碼。

1. Fork 本倉庫
2. 建立特性分支：`git checkout -b feature/amazing-feature`
3. 提交變更：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 Pull Request

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

---

<a id="-english"></a>

## 🎉 Introduction

**LocalNova** is a lightweight local development domain intelligence management engine designed to solve the port management pain points developers face every day.

### 💡 The Problem

- ❌ `localhost:3000`, `localhost:3001`, `localhost:8080`... too many ports to remember
- ❌ Port conflicts when running multiple projects simultaneously
- ❌ Sharing URLs with team members often leads to wrong port numbers
- ❌ Cookie/cross-origin issues caused by different ports
- ❌ "Wait, which port was this project running on?"

### ✨ The LocalNova Solution

```
http://myapp.localhost:19688  →  http://localhost:3000
http://api.localhost:19688    →  http://localhost:8080
http://admin.localhost:19688  →  http://localhost:5173
```

**One command. Zero port anxiety!**

### 🏷️ Differentiation Highlights

| Feature | LocalNova | Similar Tools |
|---|---|---|
| **External Dependencies** | ✅ Zero (pure Python stdlib) | ❌ Requires Node.js/Go runtime |
| **Installation** | ✅ Single file copy | ❌ Requires npm/pip install |
| **Framework Detection** | ✅ 14+ frameworks | ⚠️ Limited framework support |
| **Traffic Monitoring** | ✅ Built-in real-time stats | ❌ No built-in monitoring |
| **Multi-service** | ✅ Manage multiple projects | ⚠️ Single project limit |
| **Cross-platform** | ✅ Windows/macOS/Linux | ⚠️ Limited Windows support |

---

## ✨ Core Features

- 🧠 **Smart Framework Detection** — Auto-detects **14+** frameworks: Next.js, Vite, Nuxt, Astro, React, Angular, Vue, Svelte, Django, Flask, and more
- 🔗 **Intelligent Domain Mapping** — Maps `localhost:3000` to `myapp.localhost` automatically
- 🚦 **Auto Port Allocation** — Intelligently assigns free ports (4000-4999), zero conflicts
- 🔄 **Lightweight Reverse Proxy** — Built-in HTTP reverse proxy with subdomain routing
- 📊 **Real-time Traffic Monitoring** — Request stats, response time analysis, status code distribution, top paths
- 🛠️ **Multi-service Management** — Run and manage multiple dev services simultaneously
- ⚙️ **YAML Config Persistence** — Project-level and global configuration
- 📦 **Zero External Dependencies** — Pure Python standard library, copy-and-run
- 💻 **Beautiful TUI** — Colorful terminal output with clear service status
- 🌐 **Cross-platform** — Full support for Windows, macOS, and Linux

---

## 🚀 Quick Start

### 📋 Requirements

- **Python 3.8+** (no third-party libraries needed)

### 📥 Installation

```bash
# Option 1: Clone and run (recommended, zero install)
git clone https://github.com/gitstq/LocalNova.git
cd LocalNova
python3 run.py help

# Option 2: pip install
pip install .

# Then use the `localnova` command globally
localnova help
```

### 🎯 Basic Usage

```bash
# Start a project (auto-detects framework, allocates port, registers domain)
python3 run.py dev ./my-react-app

# Output:
#   🚀 LocalNova v1.0.0
#   Project:     my-react-app
#   Framework:   react
#   Port:        4000
#   Proxy Port:  19688
#   ✓ Service registered!
#   → http://my-react-app.localhost:19688
```

### 🔧 Manual Service Registration

```bash
# Register an API service
python3 run.py add api 3001 "API Server" express

# Register an admin panel
python3 run.py add admin 5173 "Admin Panel" vite

# List all services
python3 run.py list

# Start the proxy server
python3 run.py serve
```

---

## 📖 Detailed Guide

### 🧠 Auto Framework Detection

LocalNova automatically detects your project's framework and injects the correct startup parameters:

| Framework | Detection Method | Auto-injected Args |
|---|---|---|
| Next.js | `next.config.js/ts` | `--port` `--hostname` |
| Vite | `vite.config.js/ts` | `--port` `--host` |
| Nuxt | `nuxt.config.js/ts` | `--port` `--host` |
| Astro | `astro.config.js/ts` | `--port` `--host` |
| React (CRA) | `package.json` deps | `PORT` env var |
| Angular | `angular.json` | `--port` `--host` |
| Vue CLI | `vue.config.js` | `--port` |
| SvelteKit | `svelte.config.js` | `--port` `--host` |
| Django | `manage.py` | default port |
| Flask | `requirements.txt` | `--port` `--host` |
| Express | `package.json` scripts | `PORT` env var |
| Remix | `remix.config.js` | `--port` |
| Gatsby | `gatsby-config.js/ts` | `--port` `--host` |
| Expo | `app.json/config.ts` | `--port` |

### 📊 Traffic Monitoring

```bash
# View real-time traffic statistics
python3 run.py stats

# Output:
#   📊 Traffic Statistics
#   Total Requests:    156
#   Uptime:            320s
#   Req/sec:           0.49
#   Avg Duration:      23.5ms
#   P50 Duration:      12.0ms
#   P99 Duration:      156.3ms
```

### ⚙️ Configuration

```bash
# View current config
python3 run.py config show

# Update config
python3 run.py config set verbose true
python3 run.py config set proxy_port 8080
python3 run.py config set auto_open_browser false

# Reset to defaults
python3 run.py config reset
```

### 🖥️ Dashboard API

After starting `localnova serve`, access the API:

```bash
# Health check
curl http://127.0.0.1:19688/api/health

# Service list
curl http://127.0.0.1:19688/api/services

# Traffic stats
curl http://127.0.0.1:19688/api/stats
```

### 🏗️ Common Scenarios

**Scenario 1: Full-stack Development (Frontend + Backend)**

```bash
# Terminal 1: Start frontend
python3 run.py dev ./frontend

# Terminal 2: Register backend API
python3 run.py add api 8080 "Backend API" express

# Terminal 3: Start proxy
python3 run.py serve

# Now access:
# http://frontend.localhost:19688  → Frontend app
# http://api.localhost:19688      → Backend API
```

**Scenario 2: Microservices Development**

```bash
python3 run.py add user-service 3001 "User Service"
python3 run.py add order-service 3002 "Order Service"
python3 run.py add payment-service 3003 "Payment Service"
python3 run.py serve
```

---

## 💡 Design Philosophy & Roadmap

### 🎨 Design Principles

1. **Zero Dependency** — No third-party libraries, maximum compatibility
2. **Convention over Configuration** — Auto-detect frameworks, minimize manual setup
3. **Progressive Enhancement** — Simple cases: one command. Complex cases: full config
4. **Developer Experience First** — Colorful output, clear errors, real-time feedback

### 🔮 Roadmap

- [ ] **HTTPS Support** — Auto-generate local CA certificates
- [ ] **Docker Integration** — Auto-discover container services
- [ ] **Web Dashboard** — Browser-based service management UI
- [ ] **VS Code Extension** — One-click start and browser open
- [ ] **Service Discovery** — Team LAN service discovery
- [ ] **Request Recording** — Record and replay API requests for debugging
- [ ] **Smart Domain Suggestions** — Auto-infer best domain from `package.json`

---

## 📦 Packaging & Deployment

### 🐍 Install as Python Package

```bash
git clone https://github.com/gitstq/LocalNova.git
cd LocalNova
pip install .

# Global command available
localnova dev ./my-project
```

### 📁 Single File Deployment

```bash
# Copy the core module anywhere
cp src/localnova.py /usr/local/bin/localnova
chmod +x /usr/local/bin/localnova

# Or import in your project
import sys
sys.path.insert(0, "path/to/src")
from localnova import main
main()
```

---

## 🤝 Contributing

Contributions of all kinds are welcome! Please follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: new feature
fix: bug fix
docs: documentation update
refactor: code refactoring
test: test related
chore: build/tooling update
```

### 🔄 Workflow

1. Fork this repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'feat: add amazing feature'`
4. Push branch: `git push origin feature/amazing-feature`
5. Submit a Pull Request

### 🐛 Bug Reports

Please use [GitHub Issues](https://github.com/gitstq/LocalNova/issues) with:

- Problem description
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment info (OS, Python version)

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
