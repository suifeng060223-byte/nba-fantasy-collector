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
