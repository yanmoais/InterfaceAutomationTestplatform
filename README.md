# 🚀 接口自动化测试平台

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.7%2B-blue" alt="Python">
  <img src="https://img.shields.io/badge/Flask-2.0.1-green" alt="Flask">
  <img src="https://img.shields.io/badge/Pytest-7.0-red" alt="Pytest">
</div>

## 📌 项目简介

一个基于Python Flask的金融业务接口自动化测试平台，集成：
- 多业务场景测试
- 数据库操作
- 压力测试
- 自动化报告生成

## 🛠️ 功能特性

| 功能模块 | 描述 |
|----------|------|
| 🔄 资金流测试 | 完整资金业务流程验证 |
| 🛡️ 风控测试 | 风险控制规则验证 |
| 💳 支付测试 | 支付业务流程测试 |
| 📊 数据断言 | 数据库结果验证 |
| ⚡ 压力测试 | 基于Locust的性能测试 |

## 🏗️ 项目结构

```bash
.
├── app.py                # 主应用入口
├── common/               # 核心业务API
├── config/               # 配置管理
├── routes/               # 路由模块
├── runscripts/           # 测试脚本
├── testcase/             # 测试用例
├── testdata/             # 测试数据
└── util_tools/           # 工具类库
```

## 🚦 快速开始

### 环境准备
```bash
# 安装依赖
pip install -r requirements.txt
```

### 启动应用
```bash
python app.py
```

### 运行测试
```bash
pytest testcase/
```

## ⚙️ 配置说明

配置文件位于 `config/` 目录：
- `config.json` - 应用配置
- `database_config.yaml` - 数据库配置
- `fund_provider_rates.yaml` - 资金方费率

## 📈 测试报告

测试报告生成在 `report/html/` 目录，包含：
- 测试结果统计
- 失败用例详情
- 执行时间线

## 📜 使用指南

1. 配置数据库连接信息
2. 准备测试数据
3. 执行测试脚本
4. 查看测试报告

## 🤝 贡献指南

欢迎提交Issue和PR！

## 📄 许可证

[MIT](LICENSE)