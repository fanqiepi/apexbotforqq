# Apex Bot

一个基于 NoneBot2 的 QQ 查询 Bot，用于查询 Apex Legends 普通游戏信息和 ALGS 赛事信息。

> 本项目仅用于个人学习和技术验证，不用于商业用途或大规模公开服务。请遵守 QQ、NapCat、Apex Legends Status API、Cito API 等相关服务的使用规则。

## 功能

- 查询 Apex 地图轮换
- 查询猎杀分数线
- 查询服务器状态
- 通过玩家名或 UID 查询玩家公开信息
- 查询 ALGS 赛事列表
- 查询 ALGS 赛事积分/结果
- 查询最新一场已完成赛事的前 10 战队积分

## 命令

```text
/help
/apexmap
/apexpred
/apexserver
/apex 玩家名或UID 平台名
/algs schedule
/algs standings 赛事关键词或seriesId
/algs result 赛事关键词或seriesId
/apexmatch
```

平台参数支持：

```text
PC / PS4 / X1
steam / ps5 / xbox 等别名
```

## 本地运行

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install "nonebot2[fastapi]" nonebot-adapter-onebot
```

复制环境变量示例：

```powershell
Copy-Item .env.example .env
```

在 `.env` 中填写：

```env
APEX_STATUS_API_KEY=
CITO_API_KEY=
```

启动 Bot：

```powershell
.\.venv\Scripts\python.exe bot.py
```

NoneBot2 默认监听：

```text
http://127.0.0.1:8080
```

NapCatQQ 需要配置 WebSocket Client / 反向 WebSocket：

```text
ws://127.0.0.1:8080/onebot/v11/ws
```

## 本地 CLI 测试

不启动 QQ 也可以通过 CLI 测试接口：

```powershell
.\.venv\Scripts\python.exe -m src.apex_bot.cli help
.\.venv\Scripts\python.exe -m src.apex_bot.cli map
.\.venv\Scripts\python.exe -m src.apex_bot.cli pred
.\.venv\Scripts\python.exe -m src.apex_bot.cli server
.\.venv\Scripts\python.exe -m src.apex_bot.cli player chalz PC
.\.venv\Scripts\python.exe -m src.apex_bot.cli algs schedule
.\.venv\Scripts\python.exe -m src.apex_bot.cli apexmatch
```

## 测试

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## 注意

- `.env` 中包含 API Key，不要提交到远程仓库。
- Cito 免费额度为每月 500 次 API calls，频繁查询需要增加缓存或限流。
- Apex Legends Status API 账号可能需要绑定 Discord 后才能使用。
- NapCatQQ/OneBot 接入存在客户端兼容和账号风控风险。
