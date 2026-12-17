roster.csv 取自 [NBA Reference Scraper 球员索引](https://github.com/ricky1435/NBA-Reference-Scraper/blob/main/nba_players.csv)，保留本游戏原来实际加载的 1500 名扩展球员的姓名、生涯起止年和位置，省略其他个人字段。源表止于 2022 年，不据此推断当前效力球队或是否退役。评分为游戏估值。

history.js 记录 1443 个可唯一匹配的姓名。使用 [NBA ABA BAA Stats](https://www.kaggle.com/datasets/sumitrodatta/nba-aba-baa-stats) 的 Player Totals、Draft Pick History 及 Player Award Shares，按 player_id 关联。取 NBA 常规赛出场记录、赛季结束年所在年代、选秀年与常规赛 MVP，球队映射到当前 30 队，历史同名无法唯一对应时不猜测。历史资料截至 2024–25。冠军只标记比赛中心 12 队的代表首发，未标记不代表未获奖。

国家或地区取自 [NBA Players](https://www.kaggle.com/datasets/justinas/nba-players-data) 的 all_seasons.csv country 栏（1996–97 至 2022–23），仅保留姓名和字段可唯一对应的记录。该字段反映资料来源的地区归类，可能与国家队归属、国籍不同。无记录不参与相应限制和成就。

## V4.8 赛季卡

`seasons.js` 包含 224 人共 635 个版本。调用 `python tools/build_seasons.py <NBA-ABA-BAA-Stats.zip>` 可从上面的 NBA ABA BAA Stats 档案重建。按姓名、赛季结束年、球队三者同时匹配 Player Per Game，记录该队常规赛场次、年龄、主位和六项场均统计。2020–21 年罗斯只使用纽约的 35 场数据。来源列附数据集球员键和球队代码。球队变化按当年名称记录。

- 备选位置参考 Player Play By Play 的位置时间估算，通常采用至少 12% 的位置。无记录时不自动继承整个生涯的位置。2019–20 湖人詹姆斯采用 PG / SF，SF 为阵容角色判断。备选位置均属于游戏设定。
- 当季最佳阵容、防守阵容、全明星、常规赛 MVP 和年度最佳防守球员来自 End of Season Teams、All-Star Selections、Player Award Shares。号码、冠军、总决赛 MVP 和单项王按历史记录人工整理，仍待独立复核。未收录不表示未获奖。
- 八项能力均由开发者结合生涯特点与数据设定，没有官方评分授权或逐项核实。OVR 保留原卡等级，场均统计与能力值分开。原始存档 id 作为稳定 cardId 保留，旧编号不再用作展示名。旧版无可靠对应赛季时显示「赛季待核」与序号。
- 当前 635 幅为 AI 生成的静态球员插画，源图保存在 tools/atlas，由 tools/pixel-art.cjs 按赛季拆分打包。公开发布前仍需复核姓名、形象与素材使用权。

后续卡面沿用已确认的写实像素近景，参考 tools/atlas。每个赛季独立构图，核对发型、面部、身材、号码、球衣、持球手与视线。避免同脸套模、镜像、换色或仅替换背景。新增图集需按图中顺序显式登记 imageId，保持与存档编号解耦。

## 完整图库对应范围

pixel-target.csv 固定 V4.7 完整离线版的 1,389 个 cardId 与 954 个 playerId。按游戏 photoKey 规则以原清单球员姓名匹配，保留原来的全部版本。原文件计数为 1,002，曾供多张卡共用。新版目标按独立插画逐卡计数，不能用复用、镜像、换色、静物或照片填充。存档键不变。

构建后先运行 python tools/coverage.py 输出目录，再运行 python tools/pixel_progress.py 输出目录。remaining.csv 只列旧版有图但未完成独立像素插画的版本。运行 python tools/hall_sheet.py 输出目录 148 可按数据文件顺序预览第 149 张起的卡。

同队同赛季的不同旧卡共用赛季统计、号码、真实位置和荣誉，以特性名区分打法和独立插画。能力值为游戏估值。
