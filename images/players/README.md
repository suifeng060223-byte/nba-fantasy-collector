# V3.9 本地球员照片

GitHub Pages 按相对路径读取同目录的 manifest.json。请通过 HTTP 打开游戏。直接打开 file:// 文件时浏览器可能禁止读取清单。

本次清单收录 951 名球员的独立头像，另有 35 名球员的 36 张比赛照。基础评分达到 98 的 34 张 GOAT 卡均有本地比赛照，涉及 15 名球员。部分历史球员使用可辨认本人的赛场、大学时期、执教或其他公开活动照片。统计只包含清单内的本地图片，在线回退结果不计入。

- name 使用卡牌的球员本名。匹配时忽略重音符号、空格及标点。不要用赛季卡名作为键。
- nbaId 对应同目录的数字编号.webp。头像来自 https://cdn.nba.com/headshots/nba/latest/260x190/{nbaId}.png ，转换为 WebP，已排除重复的默认剪影。编号参考 [nba_api 球员表](https://github.com/swar/nba_api/blob/master/src/nba_api/stats/library/data.py)，同名球员需单独核对。
- 其他头像用 portrait.file 指向 portraits/ 下的 WebP 文件。portrait.source 保存来源链接，portrait.credit 保存署名，portrait.license 在有许可链接时填写。每条记录使用 nbaId 或 portrait 其中一种头像来源。
- action.file 指向比赛照片。action.source 链接到 Wikimedia Commons 原文件说明页，列有作者、来源和各自的许可条件。详情页会随实际加载的图片更新来源链接。照片按球员匹配，不保证与卡牌赛季和球队相同。
- actionByCard 以完整卡名为键。指定照片加载失败时先回退至该球员的 action，再尝试头像。魔术师约翰逊 2K11 使用湖人时期运球照，2K15 使用 1987 年总决赛上篮照。奥拉朱旺 2K21 使用休斯敦大学对阵杜克大学的扣篮照。

## 新增头像来源

| 来源 | 数量 |
| --- | ---: |
| [Wikimedia Commons](https://commons.wikimedia.org/)，部分通过 [NBA Career Map](https://github.com/jsierrahoopshype/nba-career-map/blob/7ecf12a8491daf0806c5edd4ade01e948d0f92ff/data/commons_photos.json) 查找 | 358 |
| [NBA Headshots](https://github.com/Addison-McGhee/NBA_Headshots/tree/63ba6320ac388db5ae5565e27f2b65bbf820a3e4) | 99 |
| [ESPN](https://www.espn.com/nba/)，编号参考[球员 ID 表](https://github.com/djblechn-su/nba-player-team-ids) | 4 |

新增图片已等比缩小并转为 WebP。各张照片的来源、作者和已知许可见 [manifest.json](manifest.json)。适用 CC BY-SA 的图片沿用各自的相同许可。第三方照片权利归各自权利人，公开发布前请核对再分发授权，特别是 NBA、ESPN 和 GitHub 图库中的照片。

## 测试

在仓库根目录运行 `python tests/photos.py`，需安装 Python Playwright 和 Chromium。设置 NBA_CSV 为游戏所用 nba_players.csv 的本地路径可复测扩展卡库。测试拦截外部请求，在独立的浏览器上下文中使用模拟旧存档。

## V4.1 补充与更正

- 新增 8 张 Commons 比赛照。比赛照共 44 张，涉及 42 人。逐条记录了作者、原文件、CC 授权链接或公共领域说明。展示采用等比缩放或卡框适配，分享时请保留原作者、来源、许可并标明裁切排版等改动。BY-SA 的改编部分按相同许可提供。
- 基德基础卡用篮网照片。格文、巴克利和罗宾逊使用已注明时期的其他球队照片。摩西·马龙在伯德上篮时防守，面部被遮挡。不能从游戏版本推断图片赛季。
- 殿堂及 GOAT 只选比赛图片，加载失败会重试一次，最终用中性占位。以上规则替代 V3.9 的大头照回退。旧 NBA、ESPN 等来源的授权仍需在公开分发前确认。

V4.2 增加 3 名球员的 6 张照片及詹姆斯热火实拍。共 954 名球员，比赛照 48 张覆盖 45 人。普通照片栏也可能采用该球员的比赛或训练照片。按清单用途分开统计，不重复计为比赛照。
