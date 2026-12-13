roster.csv 取自 [NBA Reference Scraper 球员索引](https://github.com/ricky1435/NBA-Reference-Scraper/blob/main/nba_players.csv)，保留本游戏原来实际加载的 1500 名扩展球员的姓名、生涯起止年和位置，省略其他个人字段。源表止于 2022 年，不据此推断当前效力球队或是否退役。评分为游戏估值。

history.js 记录 1443 个可唯一匹配的姓名。使用 [NBA ABA BAA Stats](https://www.kaggle.com/datasets/sumitrodatta/nba-aba-baa-stats) 的 Player Totals、Draft Pick History 及 Player Award Shares，按 player_id 关联。取 NBA 常规赛出场记录、赛季结束年所在年代、选秀年与常规赛 MVP，球队映射到当前 30 队，历史同名无法唯一对应时不猜测。历史资料截至 2024–25。冠军只标记比赛中心 12 队的代表首发，未标记不代表未获奖。

国家或地区取自 [NBA Players](https://www.kaggle.com/datasets/justinas/nba-players-data) 的 all_seasons.csv country 栏（1996–97 至 2022–23），仅保留姓名和字段可唯一对应的记录。该字段反映资料来源的地区归类，可能与国家队归属、国籍不同。无记录不参与相应限制和成就。
