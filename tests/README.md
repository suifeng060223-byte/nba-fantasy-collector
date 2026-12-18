# 本地验收

在仓库根目录执行以下命令。语法与引擎测试需要 Node.js，浏览器测试需要 Python Playwright 和 Chromium。WebKit 可通过环境变量 WEBKIT_BIN 指向 Playwright 兼容的 MiniBrowser 启动器。

```sh
for f in features/*.js matches/*.js data/*.js; do node --check "$f" || exit 1; done
node tests/engine.cjs
python tests/workshop.py
python tests/matches.py
python tests/photos.py
python tests/access.py
python tests/lineup.py
python tests/door.py
```

workshop.py 在 127.0.0.1 的随机端口启动临时静态站点，使用空白浏览器上下文。测试覆盖首战、存档导入、评分、卡片保护、分页、图鉴奖励、三种 PNG 海报和全部轮换资格。每场测试使用临时本地进度。首战时间从导航至第一次快速模拟完成，包含等待本地名单和图片清单，不含人工阅读时间。测试输出文件保存在系统临时目录。

matches.py 使用固定结果检验结算边界，并模拟 100 场非固定结果的比赛。engine.cjs 比较相同随机序列下的组合影响，断言每名球员与球队的投篮和比分关系。photos.py 使用真实图片解码，通过清单计算独立球员和版本覆盖。网络回退不计入本地覆盖。模拟屏幕不能替代实体手机上的性能、下载与分享测试。

用 `node tests/balance.cjs 300` 复测 V4.6 平衡性。相同的 2017 勇士首发模板，双方基础强度 87 和 90，默契一致。五种战术两两对阵各 300 场，固定随机种子。汇总时排除无固定克制的均衡对手，分别统计均衡、克制和被克制的 1200 场。另用相同球员模板和均衡打法对 12 关各测 300 场。这些测试用于比较参数变化，不代表所有玩家的胜率。

`access.py` 验证旧测试标记失效、正式存档兼容、10000 个抽卡概率区间采样、资源消耗、竞技场逆袭和已有领取标记的多档领取。`matches.py` 验证每日技术挑战、星级和周轮换的防重复结算。`engine.cjs` 还检验 300 场生涯累积、跨档加奖和金额上限。

## V4.7 离线包

按 [构建说明](../release/README.md) 生成文件。运行 `python tests/offline.py ../release47`。仅向浏览器提供入口 HTML，其他请求全部阻断并记录。Chromium 同时启用离线模拟，WebKit 保留入口文档拦截。逐张解码内嵌图片，验证全部殿堂及 GOAT 版本有动作照、首战、海报、署名和刷新读档。该测试不替代手机系统对 file 协议或 Shaper 容器存储的验证。

`python tests/shaper.py ../release47` 直接从 Shaper ZIP 提供静态资源，验证非根目录、安全区、就绪事件、模拟队名审核、无 SDK、照片解码、正式存档与比赛。

## V4.8 像素赛季试用

本地离线预览可直接运行 `python tools/local_pixel.py ../release48`，代替下方 build_shaper.py 和 pixel_preview.py 两步。此入口不执行 Shaper 发布扫描，仅供本地测试。再运行 tools/coverage.py 和 tools/pixel_progress.py，均传入 ../release48。

从仓库根目录运行下列命令。仓库中已经存放 809 份 PNG。仅重绘素材需要 Node.js 的 pngjs 模块。使用自己解压的 Shaper 技能包副本，不要将其中的凭证提交到仓库。最新构建会将同目录原有 h5 文件夹备份。

```sh
node tools/pixel-art.cjs
python tools/build_shaper.py /path/to/skills-workspace ../release48 --pixel-only
python tools/pixel_preview.py ../release48
python tests/pixel.py ../release48
node tests/version-effects.cjs
python tools/season_sheet.py ../release48
```

`--pixel-only` 仅打包 809 张原创图，其他卡片显示姓名缩写。单文件可在允许本地脚本和存档的浏览器中试用。预览包和正式发行版分开，不要将素材 ZIP 作为应用包上传。
