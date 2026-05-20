def build_help_text() -> str:
    return "\n".join(
        [
            "Apex Bot 命令",
            "",
            "普通查询：",
            "/apexmap - 当前和下一张地图",
            "/apexpred - 猎杀分数线",
            "/apexserver - 服务器状态",
            "/apex 玩家名或UID 平台名 - 查询玩家信息",
            "",
            "平台参数：PC / PS4 / X1，也支持 steam、ps5、xbox 等别名",
            "",
            "ALGS 查询：",
            "/algs schedule - 近期赛事列表",
            "/algs standings 赛事关键词 - 查询积分",
            "/algs result 赛事关键词 - 查询结果",
            "/apexmatch - 最新赛事前 10 战队积分",
            "",
            "示例：",
            "/algs standings Asia Pacific South Group A vs B",
        ]
    )
