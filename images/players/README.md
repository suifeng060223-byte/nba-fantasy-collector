# V3.9 本地球员照片

GitHub Pages 按相对路径读取同目录的 manifest.json。请通过 HTTP 打开游戏。直接打开 file:// 文件时浏览器可能禁止读取清单。

- name 使用卡牌的球员本名。匹配时忽略重音符号、空格及标点。不要用赛季卡名作为键。
- nbaId 对应同目录的数字编号.webp。头像来自 https://cdn.nba.com/headshots/nba/latest/260x190/{nbaId}.png ，转换为 WebP，已排除重复的默认剪影。编号参考 [nba_api 球员表](https://github.com/swar/nba_api/blob/master/src/nba_api/stats/library/data.py)，同名球员需单独核对。
- action.file 指向比赛照片。action.source 链接到 Wikimedia Commons 原文件说明页，列有作者、来源和各自的许可条件。详情页会随实际加载的图片更新来源链接。照片按球员匹配，不保证与卡牌赛季和球队相同。
- 第三方照片权利归各自权利人。公开发布前请核对 NBA 头像的再分发授权及各张比赛照的署名和许可要求。

在仓库根目录运行 `python tests/photos.py`，需安装 Python Playwright 和 Chromium。设置 NBA_CSV 为游戏所用 nba_players.csv 的本地路径可复测扩展卡库。测试拦截外部请求，在独立的浏览器上下文中使用模拟旧存档。
