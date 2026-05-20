# Apex 查询 QQ Bot 任务清单

> 使用 `bmad-superpowers-workflow` 规划。本文是详细任务清单，用于后续评估和排期，不代表立即开始编码。

## 优先级说明

- P0：项目启动和核心链路，必须先完成。
- P1：第一版核心查询功能，直接对应当前需求。
- P2：体验、稳定性和补充查询能力，第一版可按时间取舍。
- P3：后续增强，不影响第一版上线。

## P0 项目启动

- [x] 确认 Python 版本和包管理工具。
  - 当前环境：Python 3.13.0，pip 24.2。
  - 当前未安装：uv、poetry、pdm、pipx。

- [x] 初始化 NoneBot2 项目。
  - 下载并创建 NoneBot2 项目骨架。
  - 确认 Bot 可以在本地启动。
  - 已安装：nonebot2 2.5.0。
  - 已验证：`bot.py` 可启动，监听 `http://127.0.0.1:8080`。

- [x] 安装 QQ 接入相关依赖。
  - 安装 NoneBot2 OneBot v11 适配器。
  - 准备 NapCatQQ 运行环境。
  - 确认 NapCatQQ 与 NoneBot2 可以建立连接。
  - 已安装：nonebot-adapter-onebot 2.4.6。
  - 已验证：NapCatQQ 通过反向 WebSocket 连接到 NoneBot2，Bot `2262583393` connected。

- [x] 建立基础项目结构。
  - 配置入口文件。
  - 配置插件目录。
  - 配置服务层目录。
  - 配置测试目录。
  - 保留 `.env.example` 用于说明环境变量。
  - 已创建：`bot.py`、`pyproject.toml`、`src/apex_bot/plugins/ping.py`、`src/apex_bot/services/`、`src/apex_bot/models/`、`tests/`、`.env.example`。

- [x] 配置基础环境变量。
  - OneBot 连接地址。
  - Apex Legends Status API Key。
  - Cito API Key。
  - HTTP 请求超时时间。
  - 已创建：`.env.example`。
  - 已确认：OneBot 反向 WebSocket 地址为 `ws://127.0.0.1:8080/onebot/v11/ws`。
  - API Key 当前未填写，归入 P0 接口准备。

- [x] 建立最小可运行 Bot。
  - 实现一个 `/ping` 或 `/help` 基础命令。
  - 在 QQ 群或私聊中验证 Bot 能收到消息并回复。
  - 已实现：`/ping` 命令。
  - 已验证：插件可加载，QQ 消息链路可用，`/ping` 可回复。

## P0 接口准备

- [x] 申请 Apex Legends Status API Key。
  - 用于普通 Apex 查询。
  - 计划调用接口：
    - `/maprotation`
    - `/bridge`
    - `/nametouid`
    - `/predator`
    - `/servers`
    - `/news`

- [ ] 申请或确认 Cito API Key。
  - 用于 ALGS/职业赛事查询。
  - 优先确认是否支持：
    - ALGS events
    - ALGS standings
    - ALGS match / game results
    - ALGS teams
    - ALGS players

- [x] 手动验证 Apex Legends Status API。
  - 验证地图轮换接口返回字段。
  - 验证玩家查询接口返回字段。
  - 验证猎杀分数线接口返回字段。
  - 验证服务器状态接口返回字段。
  - 已验证：`/maprotation` 返回 HTTP 200。
  - 已验证：`/bridge` 可通过玩家名 `chalz` 和平台 `PC` 返回玩家信息。
  - 已验证：`/predator` 返回 HTTP 200。
  - 已验证：`/servers` 返回 HTTP 200。

- [x] 手动验证 Cito API。
  - 验证赛事列表或赛程接口返回字段。
  - 验证积分榜接口是否可用。
  - 验证比赛结果接口是否可用。
  - 验证队伍和选手接口是否可用。
  - 已验证：`/apex/algs/events` 可返回赛事列表。
  - 已验证：`/apex/algs/events/{seriesId}/scores` 可返回积分、击杀、比赛结果相关字段。
  - 队伍和选手细化查询后置。

## P1 普通 Apex 查询实现

- [x] 实现 Apex Legends Status API 客户端。
  - 统一处理 API Key。
  - 统一处理请求超时。
  - 统一处理非 200 响应。
  - 统一处理接口返回错误。
  - 已实现：`src/apex_bot/services/apex_status.py`。
  - 已验证：单元测试通过。

- [x] 实现 `/apexmap` 命令。
  - 调用 `/maprotation`。
  - 返回当前地图。
  - 返回剩余时间。
  - 返回下一张地图。
  - 已实现：`src/apex_bot/plugins/apex_basic.py`。

- [x] 实现 `/apexpred` 命令。
  - 调用 `/predator`。
  - 返回各平台猎杀分数线。
  - 返回更新时间或数据状态。
  - 已实现：`src/apex_bot/plugins/apex_basic.py`。

- [x] 实现 `/apexserver` 命令。
  - 调用 `/servers`。
  - 返回总体服务状态。
  - 返回主要平台或地区状态。
  - 已实现：`src/apex_bot/plugins/apex_basic.py`。

- [x] 实现 `/apex 玩家名 平台` 命令。
  - 调用 `/bridge`。
  - 支持玩家名查询。
  - 支持平台参数。
  - 返回玩家名称、等级、段位、当前传奇等可用信息。
  - 已实现：`src/apex_bot/plugins/apex_basic.py`。

- [ ] 实现玩家 UID 辅助查询。
  - 调用 `/nametouid`。
  - 当玩家名查询需要 UID 时自动补充。
  - 当无法匹配玩家时返回清晰提示。

- [x] 实现普通查询结果格式化。
  - 控制 QQ 消息长度。
  - 优先展示最关键字段。
  - 对缺失字段做兜底显示。
  - 已实现：`src/apex_bot/formatting.py`。
  - 已验证：单元测试通过。

## P1 ALGS/职业赛事查询实现

- [x] 实现 Cito API 客户端。
  - 统一处理 API Key。
  - 统一处理请求超时。
  - 统一处理认证失败。
  - 统一处理额度不足。
  - 统一处理空结果。
  - 已实现：`src/apex_bot/services/algs.py`。
  - 已验证：单元测试通过。

- [x] 实现 `/algs schedule` 命令。
  - 查询近期 ALGS/职业赛事。
  - 返回赛事名称。
  - 返回赛区。
  - 返回阶段。
  - 返回比赛时间和状态。
  - 已实现：`src/apex_bot/plugins/algs.py`。

- [x] 实现 `/algs standings 赛事名` 命令。
  - 支持 seriesId 查询赛事。
  - 支持赛事关键词匹配。
  - 查询赛事积分榜。
  - 返回队伍排名、总分、击杀分、排名分等可用字段。
  - 已实现：`src/apex_bot/plugins/algs.py`。

- [x] 实现 `/algs result 赛事名` 命令。
  - 支持 seriesId 查询赛事。
  - 支持赛事关键词匹配。
  - 查询最近比赛结果。
  - 返回队伍排名、得分、击杀数、冠军队伍等可用字段。
  - 已实现：`src/apex_bot/plugins/algs.py`。

- [x] 实现 ALGS 查询结果格式化。
  - 控制单条消息长度。
  - 长榜单只展示前若干名。
  - 说明数据来源和更新时间。
  - 已实现：`src/apex_bot/formatting.py`。
  - 已验证：单元测试通过。

## P1 错误处理

- [ ] 定义统一错误提示。
  - 玩家不存在。
  - 平台参数错误。
  - 赛事名称无法匹配。
  - 查询结果为空。
  - 接口暂时不可用。
  - API Key 缺失或错误。
  - API 额度不足。

- [ ] 增加基础日志。
  - 记录命令名称。
  - 记录接口路径。
  - 记录响应状态。
  - 记录错误原因。

- [ ] 增加基础缓存。
  - 地图轮换短缓存。
  - 猎杀分数线短缓存。
  - 服务器状态短缓存。
  - ALGS 赛程和积分榜中短缓存。

## P2 补充功能

- [ ] 实现 `/algs team 队伍名` 命令。
  - 查询职业队伍信息。
  - 返回所属赛区、队员列表、近期赛事表现等可用字段。

- [ ] 实现 `/algs player 选手名` 命令。
  - 查询职业选手信息。
  - 返回所属队伍、赛区、近期表现等可用字段。

- [ ] 实现 `/apexnews` 命令。
  - 调用 `/news`。
  - 返回近期游戏新闻或公告。

- [ ] 增加别名匹配。
  - 常用队伍别名。
  - 常用选手别名。
  - 赛区简称。
  - 地图中文名。

- [ ] 增加 `/help` 命令。
  - 展示普通查询命令。
  - 展示 ALGS 查询命令。
  - 展示平台参数说明。

## P2 测试与验收

- [ ] 编写普通查询服务测试。
  - 地图轮换成功返回。
  - 玩家查询成功返回。
  - 玩家不存在。
  - 猎杀分数线成功返回。
  - 服务器状态成功返回。

- [ ] 编写 ALGS 查询服务测试。
  - 赛程查询成功返回。
  - 积分榜查询成功返回。
  - 比赛结果查询成功返回。
  - 赛事名称匹配不到。
  - 赛事名称匹配多个候选。

- [ ] 编写命令解析测试。
  - 正确解析玩家名和平台。
  - 正确解析赛事名。
  - 缺少参数时返回提示。

- [ ] 编写格式化测试。
  - 字段完整时格式正确。
  - 字段缺失时不会报错。
  - 返回内容长度适合 QQ 消息。

- [ ] 做真实链路验收。
  - 本地启动 NoneBot2。
  - 启动 NapCatQQ。
  - QQ 群或私聊发送命令。
  - 验证每个 P1 命令都有正确回复。

## P2 文档

- [ ] 编写启动说明。
  - 如何安装依赖。
  - 如何配置 `.env`。
  - 如何启动 NoneBot2。
  - 如何启动和连接 NapCatQQ。

- [ ] 编写接口配置说明。
  - Apex Legends Status API Key 获取方式。
  - Cito API Key 获取方式。
  - 必填环境变量。

- [ ] 编写命令说明。
  - 普通 Apex 查询命令。
  - ALGS 查询命令。
  - 参数示例。

## P3 后续增强

- [ ] 增加赛事订阅或开赛提醒。
- [ ] 增加指定群启用/禁用配置。
- [ ] 增加管理员命令。
- [ ] 增加持久化缓存。
  - 记录：Cito 免费额度为每月 500 次 API calls。
  - 后续需要针对 ALGS events 和 scores 增加本地持久化缓存。
  - events 接口应低频刷新，避免每次关键词查询都消耗额度。
  - scores 接口应按 seriesId 缓存，避免同一赛事被重复查询。
- [ ] 增加更多中文化映射。
- [ ] 增加更完整的 ALGS 历史数据查询。
- [ ] 评估是否需要接入 Battlefy 或 Liquipedia 作为补充数据源。
