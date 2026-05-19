# Apex 查询 QQ Bot 简要实现方案

> 本文用于方案评估，只保留关键技术选型和接口调用范围，不展开详细架构、代码结构或开发计划。

## 1. 技术选型

### Bot 框架

推荐使用：

- QQ 接入：NapCatQQ
- Bot 框架：NoneBot2
- 协议：OneBot v11
- 开发语言：Python

选择原因：

- 适合短期实现查询型 QQ Bot。
- NoneBot2 命令处理简单，适合快速接入多个查询接口。
- NapCatQQ 可对接 QQ 群聊和私聊场景。
- 后续如果需要增加订阅、缓存、别名匹配，也可以继续扩展。

备选方案：

- Koishi + NapCatQQ：适合偏 Node.js / TypeScript 技术栈，插件生态更强，但对当前查询型需求略重。

## 2. 接口选择

### 2.1 普通 Apex 查询

使用 Apex Legends Status API。

文档：

- https://apexlegendsapi.com/

接口域名：

```text
https://api.mozambiquehe.re
```

计划调用接口：

```text
GET /maprotation
用途：查询当前地图、下一张地图、剩余时间。

GET /bridge
用途：查询玩家公开信息、等级、段位、当前传奇等。

GET /nametouid
用途：通过玩家名查询 UID，作为玩家查询的辅助接口。

GET /predator
用途：查询各平台猎杀分数线。

GET /servers
用途：查询服务器状态。

GET /news
用途：查询游戏新闻，优先级较低。
```

### 2.2 ALGS/职业赛事查询

优先评估 Cito Apex Legends API。

文档：

- https://citoapi.com/apex-legends-api/
- https://citoapi.com/guides/apex-legends-api-python/

计划调用接口方向：

```text
ALGS events
用途：查询 ALGS/职业赛事列表和赛程。

ALGS standings
用途：查询指定赛事或阶段积分榜。

ALGS match / game results
用途：查询指定赛事的比赛结果。

ALGS teams
用途：查询职业队伍信息。

ALGS players
用途：查询职业选手信息。
```

说明：Cito 文档示例中包含 `https://api.citoapi.com/api/v1/apex/algs/events`，其余赛事接口需要在申请 API Key 后结合官方文档和实际返回字段确认。

## 3. 第一版功能对应关系

```text
/apexmap
调用：Apex Legends Status API /maprotation

/apex 玩家名 平台
调用：Apex Legends Status API /bridge，必要时配合 /nametouid

/apexpred
调用：Apex Legends Status API /predator

/apexserver
调用：Apex Legends Status API /servers

/algs schedule
调用：Cito API ALGS events

/algs standings 赛事名
调用：Cito API ALGS standings 相关接口

/algs result 赛事名
调用：Cito API ALGS match / game results 相关接口

/algs team 队伍名
调用：Cito API ALGS teams 相关接口

/algs player 选手名
调用：Cito API ALGS players 相关接口
```

## 4. 评估重点

后续评估时重点确认：

- Apex Legends Status API 的 Key、额度和来源声明要求。
- Cito API 的 Key、免费额度、ALGS 字段覆盖范围。
- Cito API 是否能稳定覆盖赛程、积分榜、比赛结果、队伍和选手。
- 是否需要中文化地图名、赛区名、赛事阶段名和传奇名。
- 第一版是否只启用核心命令，暂缓新闻、队伍、选手等低优先级查询。

