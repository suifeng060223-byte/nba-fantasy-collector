"""Build the season catalog. Pass an NBA ABA BAA Stats archive as argument."""
import csv
import io
import json
import sys
from zipfile import ZipFile

# player, end year, team, uniform, legacy suffix (* = chemistry), attributes, activation, title
# Finish, jumper, playmaking, defense, strength, pace, rebounding and three are game estimates.
spec = """
LeBron_James 2009 CLE 23 11 99 85 93 97 94 99 90 82 run 开路先锋
LeBron_James 2020 LAL 23 19 95 87 99 88 97 86 92 85 pass 高位指挥
Kobe_Bryant 2000 LAL 8 17 96 88 82 94 79 98 77 79 drive 飞身切入
Kobe_Bryant 2009 LAL 24 10 93 99 87 95 86 90 80 87 clutch 关键后仰
Michael_Jordan 1988 CHI 23 18 99 94 87 99 89 99 81 68 drive 空中换手
Michael_Jordan 1996 CHI 23 * 96 99 84 98 95 91 88 88 mid 背身后仰
Shaquille_O’Neal 1995 ORL 32 08 98 60 70 91 96 85 97 35 run 禁区快下
Shaquille_O’Neal 2001 LAL 34 * 99 65 81 93 99 71 99 30 post 重锤低位
Stephen_Curry 2016 GSW 30 16 91 99 94 83 68 95 72 99 deep 超远发炮
Stephen_Curry 2022 GSW 30 20 92 97 91 87 80 91 77 97 cut 绕掩护投射
Kevin_Durant 2014 OKC 35 16 97 97 87 85 78 94 87 95 run 长步疾攻
Kevin_Durant 2017 GSW 35 20 95 98 84 94 85 89 91 92 guard 弱侧协防
Derrick_Rose 2011 CHI 1 17 97 83 91 81 82 99 68 80 drive 极速变向
Derrick_Rose 2021 NYK 4 21 85 90 88 77 76 85 64 86 mid 变速急停
Dwyane_Wade 2006 MIA 3 06 99 88 90 92 89 98 80 66 drive 迷踪步
Dwyane_Wade 2013 MIA 3 * 95 89 86 94 91 90 79 64 cut 弱侧空切
Tracy_McGrady 2003 ORL 1 18 97 96 87 86 82 97 83 94 deep 干拔远投
Tracy_McGrady 2008 HOU 1 * 88 92 94 84 86 85 81 82 pass 挡拆分球
Allen_Iverson 2001 PHI 3 08 95 92 85 84 63 99 65 82 drive 交叉突破
Allen_Iverson 2008 DEN 3 16 90 93 93 78 65 94 60 86 pass 突分串联
Yao_Ming 2003 HOU 11 12 86 83 68 86 83 65 86 36 cut 高位顺下
Yao_Ming 2009 HOU 11 16 96 92 74 92 97 54 94 40 post 低位翻身
Tim_Duncan 2003 SAS 21 25 98 92 86 98 96 79 98 49 post 擦板强攻
Tim_Duncan 2014 SAS 21 13 91 88 89 96 95 62 93 42 guard 沉退护筐
Dirk_Nowitzki 2003 DAL 41 14 88 95 76 78 79 83 91 94 deep 追身远射
Dirk_Nowitzki 2011 DAL 41 22 91 99 80 80 88 72 85 90 clutch 金鸡独立
Kevin_Garnett 2004 MIN 21 12 95 94 90 97 91 87 99 74 pass 高位策应
Kevin_Garnett 2008 BOS 5 06 93 92 84 99 95 79 92 63 guard 协防扫荡
Chris_Paul 2008 NOH 3 08 92 92 98 93 71 97 67 85 run 抢断快攻
Chris_Paul 2021 PHO 3 21 82 98 99 87 78 78 63 89 mid 蛇形急停
Steve_Nash 2003 DAL 13 22 84 94 93 68 61 92 52 96 deep 挡拆抢投
Steve_Nash 2006 PHO 13 15 89 98 99 67 65 89 61 97 pass 七秒调度
Vince_Carter 2001 TOR 15 21 99 90 80 85 85 98 81 91 drive 滑翔劈扣
Vince_Carter 2007 NJN 15 13 92 93 87 79 88 88 82 88 mid 急停跳投
James_Harden 2012 OKC 13 11 90 85 83 76 81 93 66 92 cut 弱侧接应
James_Harden 2018 HOU 13 18 96 96 97 79 92 89 77 97 deep 后撤步三分
Wilt_Chamberlain 1962 PHW 13 26 99 84 67 93 98 95 99 30 post 禁区强取
Wilt_Chamberlain 1967 PHI 13 11 97 75 94 97 99 88 98 30 pass 高位分配
Wilt_Chamberlain 1972 LAL 13 15 93 66 84 99 99 78 97 30 guard 篮下封锁
Wilt_Chamberlain 1973 LAL 13 - 95 62 85 96 98 72 96 30 cut 顺下接应
Giannis_Antetokounmpo 2019 MIL 34 19 98 79 89 94 94 99 96 70 run 长步反击
Giannis_Antetokounmpo 2021 MIL 34 15 99 82 86 97 98 95 95 69 drive 强突攻筐
Nikola_Jokic 2021 DEN 15 18 94 95 99 81 93 69 93 89 pass 弧顶发牌
Nikola_Jokic 2022 DEN 15 22 98 97 97 87 96 70 99 83 post 低位抛投
Magic_Johnson 1987 LAL 32 15 95 89 99 84 89 95 85 65 pass 快攻长传
Magic_Johnson 1990 LAL 32 11 91 92 98 82 93 88 88 89 deep 弧顶远投
Larry_Bird 1986 BOS 33 18 90 99 95 89 85 79 94 98 deep 接球远投
Larry_Bird 1984 BOS 33 14 93 96 91 93 88 84 97 75 clutch 末节攻坚
Hakeem_Olajuwon 1995 HOU 34 17 99 95 84 96 95 87 93 46 post 梦幻脚步
Hakeem_Olajuwon 1994 HOU 34 21 97 93 81 99 96 89 96 50 guard 禁区封盖
Bill_Russell 1962 BOS 6 06 91 71 79 99 95 93 99 30 guard 追身封盖
Bill_Russell 1969 BOS 6 23 79 67 91 97 94 82 96 30 pass 篮板长传
Karl_Malone 1990 UTA 32 19 98 86 74 86 98 92 95 48 run 铁臂快下
Karl_Malone 1997 UTA 32 23 95 96 86 93 99 81 93 47 mid 挡拆外弹
Kawhi_Leonard 2016 SAS 2 25 91 91 76 99 88 89 82 96 guard 侧翼封锁
Kawhi_Leonard 2019 TOR 2 10 96 98 83 95 94 86 88 89 clutch 底角绝杀
Charles_Barkley 1987 PHI 34 16 98 81 81 83 98 89 99 59 run 篮板推进
Charles_Barkley 1993 PHO 34 20 97 89 89 85 99 84 97 74 post 强力背打
Scottie_Pippen 1994 CHI 33 10 95 87 91 99 87 96 91 79 run 抢断反击
Scottie_Pippen 2000 POR 33 25 83 85 94 95 90 83 83 82 guard 协防轮转
David_Robinson 1992 SAS 50 16 96 84 76 99 95 94 96 39 guard 凌空拦截
David_Robinson 1999 SAS 50 12 90 85 74 96 97 78 92 35 cut 双塔顺下
John_Stockton 1990 UTA 12 26 87 91 99 94 70 93 53 89 pass 挡拆穿针
John_Stockton 1997 UTA 12 22 84 95 98 89 76 84 57 94 clutch 弧顶决胜
Ray_Allen 2001 MIL 34 25 93 94 85 78 78 93 73 98 drive 加速切入
Ray_Allen 2008 BOS 20 21 83 95 80 83 81 85 64 99 deep 无球绕出
Carmelo_Anthony 2007 DEN 15 16 96 92 79 76 89 91 77 76 drive 强侧突破
Carmelo_Anthony 2013 NYK 7 20 93 98 74 75 94 84 86 93 mid 三威胁干拔
Kobe_Bryant 2006 LAL 8 - 96 99 85 93 87 96 76 89 mid 连续干拔
Kobe_Bryant 2001 LAL 8 * 98 91 86 94 83 99 79 80 drive 滑翔突破
Kobe_Bryant 2010 LAL 24 25 92 99 87 94 89 88 80 85 clutch 末节接管
Kobe_Bryant 2014 LAL 24 14 77 85 90 72 82 68 73 65 pass 低位分球
Shaquille_O’Neal 2000 LAL 34 - 99 66 82 97 99 78 99 30 post 禁区霸主
Shaquille_O’Neal 1998 LAL 34 13 98 62 74 91 97 86 94 30 run 快下暴扣
Shaquille_O’Neal 2006 MIA 32 17 96 60 76 88 98 64 89 30 post 低位强打
Shaquille_O’Neal 2011 BOS 36 20 97 49 66 75 95 45 75 30 cut 掩护顺下
George_Gervin 1980 SAS 44 13 98 95 76 73 69 96 73 78 drive 冰人挑篮
George_Gervin 1982 SAS 44 08 95 98 74 70 72 91 68 60 mid 急停抛射
Michael_Jordan 1997 CHI 23 - 97 99 86 96 94 93 84 89 mid 低位后仰
Michael_Jordan 1990 CHI 23 22 99 95 90 97 90 99 87 87 run 长驱直入
LeBron_James 2012 MIA 6 - 99 88 92 99 98 97 94 82 drive 坦克突破
LeBron_James 2018 CLE 23 15 98 93 99 83 97 91 93 90 pass 跨场调度
Kareem_Abdul-Jabbar 1971 MIL 33 20 99 93 78 95 91 86 98 30 post 无解天勾
Kareem_Abdul-Jabbar 1985 LAL 33 - 95 96 84 85 90 65 80 30 clutch 老将定局
Michael_Jordan 1991 CHI 23 26 99 97 94 99 91 98 85 76 drive 空中拉杆
Michael_Jordan 1998 CHI 23 11 94 99 84 94 95 89 81 72 clutch 最后一投
Kareem_Abdul-Jabbar 1980 LAL 33 24 98 95 89 98 95 79 94 30 pass 高位传导
Kareem_Abdul-Jabbar 1974 MIL 33 08 97 94 86 97 94 84 96 30 guard 长臂护筐
Allen_Iverson 2005 PHI 3 24 94 91 95 80 65 97 62 84 pass 穿缝分球
Bill_Russell 1958 BOS 6 12 88 65 66 98 94 95 99 30 guard 高点封阻
Bill_Russell 1965 BOS 6 19 85 70 93 99 97 88 99 30 pass 防反发牌
Bill_Russell 1963 BOS 6 - 90 69 85 99 96 91 99 30 run 纵贯快下
Damian_Lillard 2020 POR 0 15 91 96 94 72 75 94 65 99 deep 超远急停
Dirk_Nowitzki 2018 DAL 41 18 75 94 72 67 85 52 77 96 deep 高位外拆
Dirk_Nowitzki 2002 DAL 41 26 91 93 72 79 76 86 92 92 run 长腿快下
Dirk_Nowitzki 2007 DAL 41 - 92 99 84 81 86 78 90 96 mid 高点跳投
Dwyane_Wade 2012 MIA 3 12 96 89 87 96 88 94 78 66 drive 强侧突袭
Giannis_Antetokounmpo 2017 MIL 34 11 94 76 86 91 87 98 88 65 cut 长臂空接
Giannis_Antetokounmpo 2023 MIL 34 23 99 80 90 94 99 93 97 63 pass 夹击分球
Giannis_Antetokounmpo 2020 MIL 34 - 98 81 88 99 97 96 99 73 guard 扫荡护筐
Hakeem_Olajuwon 1986 HOU 34 13 98 84 69 96 92 92 96 35 cut 高空接力
Hakeem_Olajuwon 1997 HOU 34 25 94 95 82 94 97 78 90 43 mid 转身跳投
Hakeem_Olajuwon 1993 HOU 34 - 97 94 82 99 95 88 98 50 post 虚晃勾手
James_Harden 2026 CLE 1 26 85 89 96 73 91 73 72 90 pass 挡拆喂球
Jayson_Tatum 2022 BOS 0 08 93 92 85 91 86 91 87 90 drive 长步切入
Jayson_Tatum 2024 BOS 0 24 94 94 89 93 91 87 91 94 deep 侧翼干拔
Jerry_West 1970 LAL 44 - 94 99 93 93 74 96 67 80 clutch 关键跳投
Joel_Embiid 2023 PHI 21 06 99 97 82 95 99 79 94 82 mid 面筐跳投
Joel_Embiid 2021 PHI 21 12 97 94 73 97 98 80 96 87 post 强侧要位
Julius_Erving 1981 PHI 6 13 99 88 86 93 87 98 85 62 run 飞跃禁区
Julius_Erving 1983 PHI 6 17 97 91 84 94 90 93 84 65 drive 拉杆挑篮
Kareem_Abdul-Jabbar 1977 LAL 33 12 99 95 84 98 94 80 97 30 post 高点勾手
Kareem_Abdul-Jabbar 1987 LAL 33 16 93 94 77 82 88 58 72 30 cut 顺下接球
Kevin_Durant 2008 SEA 35 06 88 87 71 72 63 94 70 79 drive 新秀长步
Kevin_Durant 2012 OKC 35 12 96 97 80 86 76 96 88 94 deep 急停拔起
Kevin_Durant 2022 BRK 7 - 92 99 91 84 84 83 83 92 mid 错位单打
Kobe_Bryant 2008 LAL 24 21 96 98 91 96 87 95 82 89 clutch 迎防强投
Larry_Bird 1981 BOS 33 10 89 93 88 88 83 86 97 74 run 抢板推进
Larry_Bird 1988 BOS 33 22 92 99 96 82 89 76 91 97 pass 弱侧穿针
Larry_Bird 1985 BOS 33 - 94 98 94 90 88 82 95 95 mid 脚步错位
Luka_Doncic 2019 DAL 77 10 88 86 92 71 85 88 86 82 drive 节奏突破
Luka_Doncic 2021 DAL 77 21 94 92 98 75 91 85 89 89 deep 后撤远射
Luka_Doncic 2025 LAL 77 25 91 94 97 76 93 80 88 88 clutch 末节变速
Luka_Doncic 2024 DAL 77 - 96 97 99 79 94 82 92 96 pass 牵制长传
Moses_Malone 1982 HOU 24 10 98 81 62 87 98 80 99 35 cut 前场冲抢
Moses_Malone 1983 PHI 2 25 97 83 67 93 99 78 99 34 post 禁区卡位
Nikola_Jokic 2017 DEN 15 14 90 89 95 73 89 75 93 82 pass 新星策应
Nikola_Jokic 2026 DEN 15 26 97 98 99 84 98 65 98 91 mid 高弧抛投
Oscar_Robertson 1962 CIN 14 10 96 94 99 83 91 93 95 70 drive 全能突破
Magic_Johnson 1980 LAL 32 19 96 84 94 90 85 98 91 57 run 疾速推进
Magic_Johnson 1984 LAL 32 26 92 87 99 86 88 96 88 60 pass 不看人妙传
Magic_Johnson 1989 LAL 32 - 93 95 99 83 92 89 90 82 clutch 决胜控场
LeBron_James 2006 CLE 23 06 99 87 90 83 92 99 84 83 run 全场加速
LeBron_James 2023 LAL 6 23 96 89 96 83 98 83 89 78 pass 指挥落位
Michael_Jordan 1987 CHI 23 14 99 92 83 96 86 99 78 60 drive 空中折叠
Nikola_Jokic 2023 DEN 15 - 99 96 99 86 97 72 97 90 pass 冠军中枢
Oscar_Robertson 1971 MIL 1 14 87 96 96 80 93 82 74 72 mid 稳健急停
Shai_Gilgeous-Alexander 2021 OKC 2 21 94 91 88 80 76 94 70 95 drive 变速切入
Shaquille_O’Neal 1994 ORL 32 24 99 56 69 95 97 87 99 30 cut 腾空砸扣
Stephen_Curry 2012 GSW 30 12 80 95 88 73 60 93 52 98 pass 绕挡突分
Stephen_Curry 2024 GSW 30 24 88 98 89 76 81 89 67 99 clutch 关键远射
Stephen_Curry 2021 GSW 30 - 93 99 92 79 78 94 76 99 deep 超远抢投
Tim_Duncan 2010 SAS 21 10 94 90 84 95 97 70 95 40 mid 正面打板
Tim_Duncan 1999 SAS 21 17 97 88 77 98 92 85 97 44 cut 强侧顺下
Tim_Duncan 2007 SAS 21 21 96 91 86 99 97 75 94 38 guard 篮下协防
Tim_Duncan 2002 SAS 21 - 99 93 83 97 95 81 99 50 post 转身擦板
Wilt_Chamberlain 1964 SFW 13 18 99 86 81 95 99 91 99 30 post 长臂挑射
Wilt_Chamberlain 1968 PHI 13 22 96 74 99 98 99 85 99 30 pass 内线发牌
Victor_Wembanyama 2024 SAS 1 24 92 86 77 97 78 85 95 83 guard 长臂封锁
Devin_Booker 2022 PHO 1 - 89 97 86 80 80 89 70 92 mid 掩护急停
Donovan_Mitchell 2021 UTA 45 - 95 91 85 79 84 97 65 92 drive 弹射突破
Elgin_Baylor 1967 LAL 22 - 97 91 79 84 89 93 95 57 run 飞跃前场
Jason_Kidd 2002 NJN 5 - 80 81 99 95 84 93 86 82 pass 纵贯长传
Anthony_Edwards 2024 MIN 5 - 97 89 84 88 90 98 75 88 drive 急速攻筐
Kyrie_Irving 2016 CLE 2 - 96 94 86 75 72 96 56 88 clutch 决胜变向
Pau_Gasol 2010 LAL 16 - 94 89 84 87 90 73 96 47 post 低位勾手
Patrick_Ewing 1994 NYK 33 - 94 90 67 97 95 74 96 39 guard 篮下屏障
Reggie_Miller 1995 IND 31 - 83 96 74 79 65 90 58 98 deep 绕掩护三分
Paul_Pierce 2008 BOS 34 * 90 94 84 89 88 83 77 94 clutch 末节单打
Russell_Westbrook 2017 OKC 0 - 97 87 98 82 89 99 93 84 run 篮板推进
Paul_George 2014 IND 24 - 91 90 78 96 83 92 82 89 guard 侧翼锁防
Ja_Morant 2022 MEM 12 - 98 85 93 73 73 99 75 81 drive 滞空拉杆
Trae_Young 2022 ATL 11 - 89 95 98 61 59 94 57 95 pass 抛传二选一
Jalen_Brunson 2024 NYK 11 - 92 96 91 76 84 88 60 95 mid 转身急停
Dwight_Howard 2011 ORL 12 - 98 56 62 99 99 86 99 30 guard 篮下禁飞
Dominique_Wilkins 1986 ATL 21 - 99 91 73 78 91 98 84 52 run 战斧快攻
Jimmy_Butler 2023 MIA 22 23 95 90 89 96 92 89 78 79 clutch 强硬突分
Manu_Ginobili 2005 SAS 20 - 94 89 88 89 79 92 70 89 drive 蛇形突破
Tony_Parker 2007 SAS 9 - 98 89 92 76 71 99 55 75 drive 禁区抛投
Penny_Hardaway 1996 ORL 1 - 95 88 96 86 82 95 67 80 pass 错位分球
Tyrese_Haliburton 2024 IND 0 24 85 92 99 75 68 91 65 91 pass 快攻分配
DeAaron_Fox 2023 SAC 5 - 95 94 89 78 77 99 65 79 clutch 变速绝杀
Zion_Williamson 2021 NOP 1 - 99 73 80 73 99 92 83 65 drive 冲撞终结
Shawn_Kemp 1996 SEA 40 - 98 81 69 91 96 94 95 52 cut 空中接力
Gary_Payton 1996 SEA 20 - 89 86 93 99 86 93 68 81 guard 贴身抢断
Jaylen_Brown 2024 BOS 7 14 95 91 78 92 91 94 76 85 cut 弱侧冲刺
Dennis_Rodman 1996 CHI 91 13 81 49 74 98 94 86 99 35 guard 篮下缠斗
Grant_Hill 1997 DET 33 17 96 86 96 87 86 96 91 67 run 持球推进
Bam_Adebayo 2024 MIA 13 24 92 84 83 97 95 87 94 66 guard 全场换防
LaMelo_Ball 2025 CHO 1 14 86 87 96 70 71 92 74 88 pass 跨场连线
Chauncey_Billups 2004 DET 1 23 83 91 91 89 87 84 62 93 clutch 稳健攻坚
Ben_Wallace 2004 DET 3 26 84 42 61 99 99 82 99 30 guard 铁壁封盖
Klay_Thompson 2017 GSW 11 * 84 94 72 93 82 86 62 99 deep 接球速射
Blake_Griffin 2014 LAC 32 * 99 82 85 81 97 93 91 64 cut 暴力空接
Chris_Bosh 2012 MIA 1 - 91 93 73 90 87 82 86 68 mid 挡拆外弹
Brandon_Roy 2009 POR 7 - 93 94 89 81 83 91 71 89 clutch 节奏急停
Paolo_Banchero 2024 ORL 5 12 93 86 86 81 94 86 83 82 post 持球背打
Chet_Holmgren 2024 OKC 7 15 92 87 73 94 74 82 85 89 guard 延误封盖
Jamal_Murray 2023 DEN 27 * 88 95 89 80 79 91 67 94 deep 挡拆远投
Yao_Ming 2007 HOU 11 - 97 94 73 94 96 59 91 35 guard 高点拦截
Tracy_McGrady 2002 ORL 1 - 98 93 89 89 83 98 86 85 run 大步滑翔
Allen_Iverson 2002 PHI 3 - 96 90 88 86 64 99 65 74 run 抢断加速
Dwyane_Wade 2009 MIA 3 - 99 93 94 95 90 98 76 79 drive 闪电变向
Jayson_Tatum 2023 BOS 0 - 94 96 86 91 89 90 92 91 run 侧翼推进
Joel_Embiid 2022 PHI 21 - 98 96 83 93 99 78 98 86 post 低位翻身
Kevin_Garnett 2003 MIN 21 - 95 95 92 98 90 90 98 77 guard 扑防扫荡
Devin_Booker 2016 PHO 1 16 79 86 75 63 65 85 53 84 cut 弱侧接应
Dwyane_Wade 2016 MIA 3 16 91 90 86 82 87 83 74 56 clutch 读秒抛投
Dwight_Howard 2020 LAL 39 20 94 44 54 91 96 71 95 33 cut 顺下接力
Steve_Nash 2011 PHO 13 11 82 97 99 61 62 83 55 93 mid 蛇形急停
Anthony_Edwards 2022 MIN 1 22 93 84 75 78 87 96 69 87 run 抢先冲筐
Bam_Adebayo 2020 MIA 13 20 91 77 86 95 91 83 93 42 pass 肘区手递手
Carmelo_Anthony 2012 NYK 7 12 90 94 78 73 89 86 81 85 post 背身试探
Chris_Paul 2014 LAC 3 * 87 95 99 96 73 92 65 88 guard 压迫持球
DeAaron_Fox 2021 SAC 5 21 96 85 92 76 72 99 58 77 drive 闪切挑篮
Devin_Booker 2020 PHO 1 20 91 95 88 70 78 88 67 90 clutch 园区绝杀
Dirk_Nowitzki 2010 DAL 41 10 88 98 75 80 86 74 87 94 post 转身高投
Donovan_Mitchell 2023 CLE 45 23 95 92 85 79 85 96 67 95 deep 超远拔起
Dwyane_Wade 2019 MIA 3 19 87 86 85 75 82 78 69 78 pass 告别巡演
Jayson_Tatum 2020 BOS 0 20 89 92 77 90 81 88 86 94 mid 侧撤干拔
Joel_Embiid 2019 PHI 21 19 96 88 76 96 98 76 99 77 guard 禁区封锁
John_Stockton 1998 UTA 12 * 84 91 99 88 69 84 51 91 cut 交叉反跑
Karl_Malone 1998 UTA 32 * 97 93 82 92 99 83 95 52 post 铁肘背打
Kawhi_Leonard 2021 LAC 2 21 94 97 84 96 92 86 83 92 pass 夹击分球
Kevin_Durant 2023 PHO 35 23 93 99 84 86 82 84 81 97 cut 无球高点
LeBron_James 2013 MIA 6 * 99 96 97 98 99 98 92 94 cut 底线空接
Manu_Ginobili 2006 SAS 20 06 93 87 86 86 77 90 68 89 pass 穿针妙传
Paul_George 2024 LAC 13 24 86 93 80 91 84 85 76 97 deep 侧翼冷箭
Paul_Pierce 2013 BOS 34 13 84 91 86 80 87 73 79 90 pass 老将调度
Ray_Allen 2010 BOS 20 10 86 94 73 80 75 85 58 96 cut 绕桩反切
Russell_Westbrook 2012 OKC 0 * 97 86 87 82 87 99 71 74 drive 雷霆强突
Scottie_Pippen 1996 CHI 33 * 94 86 92 99 90 94 84 87 pass 侧翼发牌
Shai_Gilgeous-Alexander 2025 OKC 2 25 99 99 93 94 85 96 76 91 clutch 冠军节奏
Stephen_Curry 2017 GSW 30 * 94 97 95 82 71 94 69 99 run 转换追身
Tony_Parker 2014 SAS 9 * 95 93 94 75 70 96 49 87 mid 急停抛射
Trae_Young 2021 ATL 11 21 88 91 99 57 59 94 58 90 clutch 客场消音
Yao_Ming 2008 HOU 11 08 96 95 70 91 98 56 96 36 mid 罚球线高投
Zion_Williamson 2023 NOP 1 23 99 72 83 78 99 92 84 65 run 重型快攻
Damian_Lillard 2024 MIL 0 - 89 92 92 68 76 90 63 95 pass 挡拆喂球
David_Robinson 1995 SAS 50 - 98 88 79 99 96 93 97 51 run 中锋一条龙
Derrick_Rose 2010 CHI 1 - 96 88 87 75 78 99 61 66 run 风城快下
James_Harden 2025 LAC 1 - 87 90 99 76 87 79 78 92 clutch 读秒点名
Jimmy_Butler 2020 MIA 22 - 93 86 94 95 91 87 83 63 pass 强侧策应
Julius_Erving 1980 PHI 6 - 99 85 83 92 89 97 87 58 cut 空中漫步
Moses_Malone 1985 PHI 2 - 96 78 59 87 99 74 99 34 guard 禁区卡位
Oscar_Robertson 1972 MIL 1 - 87 92 97 81 89 82 72 54 pass 高位串联
Paul_Pierce 2002 BOS 34 - 94 93 76 86 87 90 82 95 drive 迎击突破
Shai_Gilgeous-Alexander 2024 OKC 2 - 98 98 91 93 84 95 78 86 mid 节奏停顿
Steve_Nash 2005 PHO 13 - 90 97 99 65 62 92 58 98 run 七秒推进
Victor_Wembanyama 2025 SAS 1 - 95 88 82 99 81 86 97 90 deep 弧顶长炮
Vince_Carter 2000 TOR 15 - 99 90 79 82 86 99 78 92 run 风车起飞
Tyrese_Haliburton 2025 IND 0 - 87 91 99 78 71 93 64 93 clutch 逆转时刻
Carmelo_Anthony 2014 NYK 7 - 92 97 76 77 93 82 90 96 deep 三威胁远射
Charles_Barkley 1994 PHO 34 - 98 86 82 81 99 86 99 71 drive 冲撞禁区
Pau_Gasol 2011 LAL 16 11 93 92 86 88 89 72 95 50 pass 高位分切
Tony_Parker 2011 SAS 9 11 94 88 91 74 68 98 52 81 run 疾速推进
Manu_Ginobili 2012 SAS 20 12 90 93 88 82 77 84 71 97 deep 左手追射
Kawhi_Leonard 2020 LAC 2 - 95 98 83 97 93 87 86 91 mid 肘区急停
Karl_Malone 1999 UTA 32 - 95 94 84 95 99 79 96 45 guard 强侧封堵
George_Gervin 1979 SAS 44 - 99 96 73 71 68 97 72 64 run 飞身挑筐
Scottie_Pippen 1992 CHI 33 - 96 88 91 98 88 97 86 62 cut 底线暴扣
John_Stockton 1992 UTA 12 - 88 92 99 96 72 94 57 90 guard 贴身断球
Russell_Westbrook 2023 LAC 0 23 89 80 94 76 85 94 79 79 pass 突分调度
Trae_Young 2025 ATL 11 25 86 89 99 60 61 92 57 92 deep 超远牵制
DeAaron_Fox 2025 SAC 5 25 95 90 87 83 77 99 68 80 run 追风快下
Ray_Allen 2011 BOS 20 - 84 96 74 79 76 84 61 99 clutch 读秒追射
Giannis_Antetokounmpo 2026 MIL 34 26 99 83 90 89 99 92 95 75 post 转轴强起
Ja_Morant 2026 MEM 12 26 88 76 95 69 72 95 59 61 pass 腾空送球
Tracy_McGrady 2010 HOU 3 10 71 78 74 64 74 65 60 62 mid 试探急停
Tony_Parker 2015 SAS 9 15 89 91 88 72 68 90 47 89 pass 突分找空位
Patrick_Ewing 1990 NYK 33 19 97 92 69 99 96 79 97 34 post 禁区翻身
Reggie_Miller 2000 IND 31 22 80 95 77 75 64 85 54 97 clutch 决胜绕屏
Penny_Hardaway 1995 ORL 1 14 96 86 95 83 81 97 70 81 drive 长步变向
Grant_Hill 2000 DET 33 13 98 91 88 83 87 96 81 82 drive 侧翼撕裂
Kyrie_Irving 2024 DAL 11 11 95 97 89 76 75 94 66 96 mid 换手急停
Ben_Wallace 2003 DET 3 22 86 40 63 99 99 84 99 27 cut 空切补扣
Chauncey_Billups 2006 DET 1 19 84 91 96 90 88 82 60 97 pass 高位指挥官
Jaylen_Brown 2023 BOS 7 10 96 92 76 86 91 95 80 85 run 侧翼疾驰
Bill_Russell 1961 BOS 6 15 90 69 78 99 95 94 99 28 cut 飞身接应
Elgin_Baylor 1962 LAL 22 06 99 94 82 84 91 96 99 56 drive 滞空挑筐
Pau_Gasol 2009 LAL 16 19 95 90 83 89 89 76 94 42 mid 轴心跳投
Dennis_Rodman 1998 CHI 91 08 78 45 79 96 95 82 99 34 pass 抢板长传
LaMelo_Ball 2022 CHO 2 10 85 86 95 74 69 94 79 91 deep 追身远投
Dwight_Howard 2013 LAL 12 16 96 50 59 94 99 81 98 29 post 背身重扣
Donovan_Mitchell 2025 CLE 45 19 93 91 88 84 86 95 70 91 run 突袭前场
Jalen_Brunson 2025 NYK 11 18 93 97 94 74 86 87 55 92 clutch 关键左手
Allen_Iverson 2006 PHI 3 13 95 94 93 80 62 99 54 82 mid 急刹跳投
Anthony_Edwards 2025 MIN 5 18 95 93 84 86 91 96 79 97 deep 弧顶拔射
Carmelo_Anthony 2011 NYK 7 24 95 97 78 74 90 87 82 94 clutch 末攻三威胁
Charles_Barkley 1995 PHO 34 24 96 88 84 83 99 82 99 75 cut 篮下补位
Chris_Paul 2024 GSW 3 17 74 91 98 83 72 74 59 86 pass 二阵调度
Damian_Lillard 2025 MIL 0 11 90 94 90 68 75 89 68 96 clutch 远距读秒
David_Robinson 1994 SAS 50 20 99 90 88 98 97 94 98 54 post 左手背打
DeAaron_Fox 2020 SAC 5 17 94 81 90 76 69 99 61 73 pass 极速分球
Derrick_Rose 2009 CHI 1 13 95 83 89 72 75 99 62 62 pass 新秀突分
Devin_Booker 2024 PHO 1 12 89 97 93 78 81 87 68 91 pass 双人包夹出球
Donovan_Mitchell 2024 CLE 45 15 94 92 90 85 84 94 77 91 mid 横撤急停
Dwyane_Wade 2011 MIA 3 23 99 89 86 95 92 97 85 75 run 双翼提速
Elgin_Baylor 1963 LAL 22 23 99 95 84 83 91 95 98 55 cut 空中换手
George_Gervin 1978 SAS 44 17 99 95 72 76 67 97 76 60 cut 长臂接应
Hakeem_Olajuwon 1990 HOU 34 08 97 85 69 99 96 89 99 44 run 长步追击
Ja_Morant 2023 MEM 12 18 98 85 95 76 75 99 75 78 run 腾空反击
Jalen_Brunson 2023 NYK 11 14 93 94 89 72 82 88 59 95 drive 低身切入
James_Harden 2024 LAC 1 22 85 89 98 78 88 83 76 93 drive 节奏突进
Jayson_Tatum 2025 BOS 0 13 95 94 91 92 91 89 95 89 pass 强侧吸引
Jimmy_Butler 2022 MIA 22 06 94 90 88 97 92 87 82 64 drive 对抗终结
Joel_Embiid 2018 PHI 21 16 95 88 76 95 95 79 97 79 drive 面筐突破
John_Stockton 1995 UTA 12 11 89 95 99 94 72 89 55 95 run 反击领航
Julius_Erving 1977 PHI 6 21 98 84 83 89 87 98 88 58 post 低位转体
Karl_Malone 1995 UTA 32 06 98 94 78 90 99 87 96 59 cut 掩护顺下
Kawhi_Leonard 2024 LAC 2 14 93 98 80 96 91 85 84 96 deep 侧翼定点
Kevin_Garnett 2010 BOS 5 16 89 94 84 94 89 81 86 48 mid 高位接投
Larry_Bird 1987 BOS 33 25 93 99 98 87 86 78 93 98 post 背框巧投
Luka_Doncic 2022 DAL 77 17 96 93 99 78 95 83 92 88 post 错位碾入
Magic_Johnson 1988 LAL 32 22 95 89 99 85 92 91 86 59 post 小勾手
Manu_Ginobili 2008 SAS 20 23 96 91 90 89 82 93 75 96 clutch 替补决胜
Moses_Malone 1984 PHI 2 14 97 77 60 87 99 76 99 32 run 前场抢点
Nikola_Jokic 2025 DEN 15 10 99 98 99 84 99 79 99 96 deep 外拆远投
Oscar_Robertson 1974 MIL 1 18 82 90 95 80 88 75 66 55 post 高大后卫
Patrick_Ewing 1993 NYK 33 15 95 92 67 98 97 75 98 39 mid 中距高投
Pau_Gasol 2012 LAL 16 15 90 90 85 86 87 71 96 55 cut 沿底线切入
Paul_George 2021 LAC 13 13 91 94 88 93 85 88 84 95 drive 换手攻框
Paul_Pierce 2009 BOS 34 24 90 95 80 90 89 80 77 95 mid 罚球线后仰
Penny_Hardaway 1997 ORL 1 10 94 92 92 87 81 92 69 82 mid 高位错投
Ray_Allen 2009 BOS 20 17 87 97 76 79 77 87 62 98 mid 绕屏急停
Reggie_Miller 1998 IND 31 18 84 96 74 81 66 89 58 97 cut 反向跑位
Scottie_Pippen 1997 CHI 33 14 93 88 91 98 91 91 84 88 drive 长驱上篮
Shai_Gilgeous-Alexander 2023 OKC 2 17 98 98 89 87 82 96 72 83 run 跨步提速
Stephen_Curry 2015 GSW 30 06 95 97 97 84 70 95 68 99 drive 篮下高抛
Steve_Nash 2007 PHO 13 19 91 99 99 65 63 91 58 99 clutch 关键罚球线跳投
Tony_Parker 2013 SAS 9 26 97 96 96 78 73 97 54 85 clutch 末节抛射
Tracy_McGrady 2005 HOU 1 14 95 95 90 87 84 96 82 88 drive 大幅过人
Trae_Young 2020 ATL 11 10 88 93 98 54 57 95 62 91 drive 小个抛射
Tyrese_Haliburton 2023 IND 0 08 87 91 99 76 70 92 63 96 deep 持球远投
Vince_Carter 2002 TOR 15 17 95 91 76 81 86 94 75 91 deep 远端起跳
Yao_Ming 2005 HOU 11 24 95 91 67 90 95 60 87 33 pass 内线回传
Dirk_Nowitzki 2011 DAL 41 * 92 99 85 79 87 73 88 93 pass 高位引防
Kevin_Durant 2012 OKC 35 * 97 98 78 85 80 97 87 94 clutch 雷霆终结
Kevin_Garnett 2008 BOS 5 * 94 95 83 98 96 80 95 62 post 强侧背打
Nikola_Jokic 2023 DEN 15 * 99 97 98 85 99 77 99 91 clutch 决胜策应
Allen_Iverson 2003 PHI 3 20 95 91 90 89 65 99 66 78 guard 抢断压迫
Damian_Lillard 2024 MIL 0 19 92 93 91 69 77 91 62 96 run 快下追投
Ja_Morant 2022 MEM 12 22 99 84 91 75 75 99 77 79 cut 飞身空接
Joel_Embiid 2023 PHI 21 23 99 96 82 94 99 79 97 89 clutch 末节接管
Julius_Erving 1982 PHI 6 08 98 89 84 94 87 96 86 64 mid 飘移抛投
Karl_Malone 1992 UTA 32 15 99 88 79 89 99 91 98 44 drive 重心突进
Kevin_Garnett 2009 BOS 5 23 90 95 83 97 93 83 94 52 cut 空接震筐
Moses_Malone 1986 PHI 2 21 93 79 60 84 98 71 97 38 mid 禁区短投
Oscar_Robertson 1973 MIL 1 25 85 91 94 83 89 81 69 56 guard 强身卡位
Paul_Pierce 2008 BOS 34 08 92 96 87 90 90 85 79 93 deep 后撤远投
Tracy_McGrady 2007 HOU 1 22 91 95 95 85 83 89 80 89 clutch 挡拆收官
Victor_Wembanyama 2026 SAS 1 20 97 91 85 99 87 88 99 91 post 长臂翻身
Yao_Ming 2006 HOU 11 20 97 93 68 89 97 61 94 34 run 中路跟进终结
Anthony_Edwards 2023 MIN 1 14 95 87 83 86 90 97 79 88 mid 变速跳投
Charles_Barkley 1996 PHO 34 12 96 88 87 82 99 80 99 70 pass 篮下分球
Damian_Lillard 2025 MIL 0 26 90 95 93 69 74 89 63 94 mid 掩护中投
David_Robinson 1996 SAS 50 06 97 87 81 99 96 92 98 45 mid 面筐高投
George_Gervin 1981 SAS 44 24 98 96 76 75 71 95 74 63 clutch 冰人收官
Kyrie_Irving 2025 DAL 11 26 94 96 90 75 76 94 68 96 deep 交叉远投
Luka_Doncic 2023 DAL 77 13 98 96 98 79 96 84 93 89 mid 步伐定点
Paul_George 2020 LAC 13 08 87 93 81 94 85 87 82 95 cut 侧翼绕切
Russell_Westbrook 2024 LAC 0 19 90 76 92 82 88 95 85 69 cut 反跑冲框
Scottie_Pippen 1993 CHI 33 21 94 85 92 98 87 96 85 72 mid 翻身擦板
Shai_Gilgeous-Alexander 2020 OKC 2 13 91 87 81 81 74 92 76 84 cut 空当突袭
Tim_Duncan 2014 SAS 21 * 92 90 87 96 94 67 96 40 pass 高低位联动
Victor_Wembanyama 2024 SAS 1 08 96 84 85 99 78 87 97 84 cut 超高接力
Zion_Williamson 2024 NOP 1 06 99 76 87 82 99 93 82 55 pass 强攻吸引
Devin_Booker 2023 PHO 1 06 92 98 88 80 80 90 69 90 drive 直切挑筐
Donovan_Mitchell 2026 CLE 45 11 95 94 87 84 87 95 71 94 clutch 决胜突投
Dwight_Howard 2022 LAL 39 24 88 48 54 84 93 66 92 38 run 纵深快下
Jalen_Brunson 2026 NYK 11 22 92 96 95 75 86 88 58 94 pass 低位引防
Jayson_Tatum 2018 BOS 0 16 86 89 70 85 76 89 76 94 cut 后门突袭
John_Stockton 1994 UTA 12 18 86 92 99 93 71 90 57 84 mid 运球急停
Julius_Erving 1979 PHI 6 24 98 84 87 92 86 98 90 55 pass 空中分球
Karl_Malone 1998 UTA 32 11 96 94 87 93 99 84 95 51 pass 顺下再分
Kawhi_Leonard 2023 LAC 2 17 94 98 82 94 92 86 84 94 drive 强侧长步
Kevin_Garnett 2012 BOS 5 19 89 96 84 95 89 78 90 47 run 拖后跟进
Kyrie_Irving 2023 DAL 2 15 96 97 89 76 75 95 65 92 drive 变向挑篮
Moses_Malone 1985 PHI 2 17 97 81 62 88 99 76 99 32 drive 篮下二次攻
Oscar_Robertson 1974 MIL 1 21 83 92 97 81 90 76 68 54 clutch 控场收官
Patrick_Ewing 1992 NYK 33 23 96 91 68 98 96 79 97 35 cut 弱侧高接
Pau_Gasol 2013 LAL 16 23 88 86 87 83 86 69 90 59 guard 长臂干扰
Paul_George 2023 LAC 13 17 90 94 89 92 85 86 81 93 mid 变向拔投
Reggie_Miller 1994 IND 31 26 87 96 78 80 64 91 57 97 mid 绕出急停
Russell_Westbrook 2023 LAC 0 06 91 81 93 79 87 96 82 77 guard 领防压迫
Steve_Nash 2010 PHO 13 26 87 98 99 63 62 85 58 97 drive 绕底挑篮
Victor_Wembanyama 2025 SAS 1 16 96 89 85 99 83 87 98 89 mid 高点干拔
Vince_Carter 1999 TOR 15 25 97 82 73 83 84 99 76 79 cut 新秀飞扣
Yao_Ming 2008 HOU 11 * 98 94 73 92 98 59 97 34 clutch 关键勾手
Anthony_Edwards 2021 MIN 1 10 90 80 73 70 85 97 67 79 cut 新秀空袭
Charles_Barkley 1993 PHO 34 06 98 87 90 87 99 90 99 72 mid 背身转投
Damian_Lillard 2024 MIL 0 22 94 91 89 70 79 93 64 93 drive 贴地加速
David_Robinson 1991 SAS 50 23 97 84 77 99 93 97 99 51 drive 左手跨步
Derrick_Rose 2012 CHI 1 08 96 90 94 79 82 97 63 78 clutch 冷静收尾
Dwight_Howard 2013 LAL 12 12 96 48 61 96 99 82 99 31 drive 正面强起
George_Gervin 1983 SAS 44 20 95 94 75 73 71 90 66 55 post 长人背打
Jalen_Brunson 2024 NYK 11 10 95 96 92 74 85 90 62 96 deep 急停三分
James_Harden 2026 LAC 1 14 88 92 98 76 89 80 79 93 mid 节奏抛投
Ja_Morant 2021 MEM 12 14 94 81 92 72 70 99 64 70 mid 急停抛投
Jimmy_Butler 2021 MIA 22 12 92 87 95 97 91 89 86 53 guard 抢断封线
Kyrie_Irving 2024 DAL 11 22 97 96 88 77 76 95 68 94 run 追风拉杆
Patrick_Ewing 1995 NYK 33 11 95 92 66 97 96 75 97 43 run 中路跟进
Paul_Pierce 2006 BOS 34 20 94 95 85 85 89 87 83 90 post 强吃错位
Penny_Hardaway 1994 ORL 1 18 93 82 92 86 79 96 74 73 run 高速推进
Ray_Allen 2008 BOS 20 * 86 95 79 82 77 87 64 98 run 快下追射
Reggie_Miller 2001 IND 31 14 81 94 77 76 66 83 53 95 pass 牵制分球
Russell_Westbrook 2024 LAC 0 15 92 77 90 80 88 96 84 67 mid 高位擦板
Scottie_Pippen 1998 CHI 33 17 92 86 91 99 92 89 82 82 post 错位转身
Shai_Gilgeous-Alexander 2022 OKC 2 08 95 91 90 81 82 94 71 75 pass 持球引防
Tracy_McGrady 2006 HOU 1 25 91 94 85 82 82 92 81 86 cut 滑翔接应
Trae_Young 2024 ATL 11 17 88 91 99 59 59 93 55 93 mid 掩护抛射
Tyrese_Haliburton 2022 IND 0 13 85 89 96 78 69 91 67 96 run 早攻加速
Zion_Williamson 2025 NOP 1 12 99 75 89 84 99 93 88 57 post 低位碾压
Amare_Stoudemire 2005 PHO 32 - 99 89 64 82 94 76 87 40 drive 持球突破
Dikembe_Mutombo 1995 DEN 55 - 87 52 64 95 97 76 99 35 guard 强侧封锁
Franz_Wagner 2024 ORL 22 11 89 91 73 75 74 86 73 73 drive 持球突破
Peja_Stojakovic 2004 SAC 16 - 84 96 66 76 74 86 77 99 deep 远投牵制
Bam_Adebayo 2023 MIA 13 - 99 90 71 87 94 76 88 40 drive 持球突破
Bam_Adebayo 2020 MIA 13 08 95 84 78 90 95 76 92 40 post 低位强攻
Ben_Wallace 2004 DET 3 - 89 46 65 99 97 76 99 37 post 低位强攻
Ben_Wallace 2003 DET 3 11 88 43 64 99 99 76 99 37 drive 持球冲框
Carmelo_Anthony 2016 NYK 7 06 87 91 75 74 79 84 82 80 cut 空切终结
Chauncey_Billups 2004 DET 1 - 78 94 81 73 72 93 66 86 mid 中距离急停
Chauncey_Billups 2006 DET 1 06 77 92 92 72 72 93 65 96 deep 远投牵制
Chet_Holmgren 2024 OKC 7 11 91 87 68 83 93 76 83 83 post 低位强攻
Chris_Bosh 2013 MIA 1 * 96 88 65 80 92 76 79 68 post 低位强攻
Chris_Paul 2024 GSW 3 13 75 86 85 74 72 84 68 85 deep 远投牵制
DeAaron_Fox 2023 SAC 5 13 91 91 82 75 76 93 69 79 cut 空切终结
Dennis_Rodman 1996 CHI 91 - 84 45 68 97 99 71 99 45 post 低位强攻
Dennis_Rodman 1997 CHI 91 17 81 47 70 97 99 70 99 42 cut 空切终结
Devin_Booker 2021 PHO 1 23 90 94 75 72 73 93 69 85 deep 远投牵制
Donovan_Mitchell 2023 CLE 45 26 87 95 76 81 73 93 69 95 guard 强侧封锁
Grant_Hill 1997 DET 33 - 91 87 90 82 77 86 87 45 pass 高位分球
Grant_Hill 2000 DET 33 21 95 91 79 79 75 86 81 76 clutch 关键接管
Jaylen_Brown 2024 BOS 7 - 92 87 72 77 74 86 74 84 drive 持球突破
Jaylen_Brown 2023 BOS 7 18 91 91 72 75 75 86 79 87 deep 远投牵制
Jimmy_Butler 2022 MIA 22 19 88 95 80 80 74 83 75 64 mid 中距离急停
John_Stockton 1997 UTA 12 14 83 89 99 81 71 88 64 85 drive 持球突破
Klay_Thompson 2019 GSW 11 20 87 90 68 76 72 93 67 94 drive 持球突破
LaMelo_Ball 2022 CHO 2 - 81 95 88 79 75 93 78 92 mid 中距离急停
LaMelo_Ball 2023 CHO 1 18 84 92 92 76 74 93 77 96 drive 持球突破
Manu_Ginobili 2011 SAS 20 19 79 94 78 78 72 89 67 83 mid 中距离急停
Paolo_Banchero 2024 ORL 5 06 96 88 80 75 92 76 79 80 drive 持球突破
Penny_Hardaway 1997 ORL 1 25 85 90 80 83 73 93 70 77 guard 强侧封锁
Ray_Allen 2010 BOS 20 13 80 92 68 75 72 88 65 84 guard 强侧封锁
Tony_Parker 2009 SAS 9 22 94 89 86 72 75 93 65 57 cut 空切终结
Tyrese_Haliburton 2023 IND 0 20 84 92 99 79 72 93 67 93 drive 持球突破
Victor_Wembanyama 2024 SAS 1 12 95 90 74 95 95 76 93 80 drive 持球突破
Zion_Williamson 2021 NOP 1 19 99 88 73 75 95 76 80 49 cut 空切终结
Franz_Wagner 2025 ORL 22 26 90 97 77 77 74 86 75 76 mid 中距离急停
Anthony_Edwards 2022 MIN 1 25 82 89 73 83 73 93 71 89 guard 强侧封锁
Bam_Adebayo 2024 MIA 13 16 96 87 74 87 98 76 93 49 cut 空切终结
Ben_Wallace 2006 DET 3 18 83 42 66 99 96 77 96 35 run 转换突袭
Chauncey_Billups 2005 DET 1 15 77 91 81 73 72 96 66 91 run 转换突袭
Chet_Holmgren 2026 OKC 7 - 89 88 65 80 97 76 87 81 cut 空切终结
Chet_Holmgren 2025 OKC 7 19 88 85 66 83 93 76 83 83 drive 持球突破
Chris_Paul 2024 GSW 3 - 78 86 85 74 72 84 68 82 drive 持球突破
Dennis_Rodman 1998 CHI 91 24 80 46 70 97 99 72 99 42 run 转换突袭
Derrick_Rose 2010 CHI 1 24 93 88 82 71 75 93 67 54 cut 空切终结
Dwight_Howard 2020 LAL 39 06 83 74 61 74 92 71 84 37 clutch 关键接管
Grant_Hill 1996 DET 33 08 89 88 86 81 77 86 90 42 guard 强侧封锁
Jalen_Brunson 2023 NYK 11 25 88 92 83 72 72 96 66 90 run 转换突袭
Ja_Morant 2023 MEM 12 10 91 90 90 75 74 93 78 77 clutch 关键接管
Jaylen_Brown 2022 BOS 7 25 87 89 72 75 74 86 79 87 clutch 关键接管
Klay_Thompson 2017 GSW 11 16 82 95 66 73 72 93 67 97 mid 中距离急停
Kyrie_Irving 2025 DAL 11 18 86 95 79 77 73 90 71 93 pass 高位分球
LaMelo_Ball 2025 CHO 1 25 82 93 88 75 73 93 75 91 clutch 关键接管
Manu_Ginobili 2014 SAS 20 * 77 88 75 74 72 89 64 80 run 转换突袭
Paolo_Banchero 2023 ORL 5 - 90 87 73 73 95 76 79 74 cut 空切终结
Paolo_Banchero 2025 ORL 5 16 95 89 77 74 92 76 84 80 clutch 关键接管
Patrick_Ewing 1996 NYK 33 26 99 89 66 86 95 72 93 45 drive 持球突破
Pau_Gasol 2009 LAL 16 26 99 88 72 75 94 76 89 35 drive 持球突破
Paul_George 2021 LAC 13 20 83 93 82 75 75 85 78 95 pass 高位分球
Paul_Pierce 2005 BOS 34 16 84 91 75 83 75 86 78 82 guard 强侧封锁
Reggie_Miller 2000 IND 31 10 82 93 67 74 72 88 64 89 drive 持球突破
Russell_Westbrook 2024 LAC 0 11 79 81 76 75 73 87 75 69 clutch 关键接管
Trae_Young 2023 ATL 11 13 86 95 99 73 72 96 64 82 run 转换突袭
Vince_Carter 2002 TOR 15 08 90 91 74 84 73 93 73 87 guard 强侧封锁
DeAndre_Jordan 2014 LAC 6 * 87 72 62 90 98 76 99 35 guard 强侧封锁
Franz_Wagner 2023 ORL 22 - 84 90 72 73 72 86 69 85 deep 远投牵制
Franz_Wagner 2022 ORL 22 15 82 89 70 74 76 86 70 80 cut 空切终结
Jrue_Holiday 2024 BOS 4 26 76 87 77 97 74 89 74 91 guard 强侧封锁
Chet_Holmgren 2026 OKC 7 26 89 91 65 80 94 76 87 81 mid 中距离急停
DeAaron_Fox 2024 SAC 5 08 88 90 80 82 73 93 70 93 deep 远投牵制
James_Harden 2012 OKC 13 * 77 90 73 73 72 96 69 86 run 转换突袭
Jason_Kidd 2011 DAL 2 * 71 87 91 83 73 85 70 81 guard 强侧封锁
Jimmy_Butler 2020 MIA 22 15 84 90 82 82 78 85 78 65 cut 空切终结
Klay_Thompson 2016 GSW 11 - 82 93 66 74 72 93 70 98 clutch 关键接管
Klay_Thompson 2018 GSW 11 24 82 91 68 73 72 96 67 98 run 转换突袭
Manu_Ginobili 2007 SAS 20 15 79 90 72 81 73 93 70 86 guard 强侧封锁
Paolo_Banchero 2026 ORL 5 23 93 89 82 73 93 76 85 75 pass 高位分球
Penny_Hardaway 1996 ORL 1 21 88 89 86 83 73 93 72 75 clutch 关键接管
Tony_Parker 2012 SAS 9 18 89 88 89 76 71 93 64 63 guard 强侧封锁
Tyrese_Haliburton 2024 IND 0 16 81 94 99 78 72 93 68 89 mid 中距离急停
Zion_Williamson 2023 NOP 1 15 99 89 76 76 92 76 83 52 clutch 关键接管
Draymond_Green 2017 GSW 23 23 82 82 86 99 93 76 83 75 guard 强侧封锁
Franz_Wagner 2026 ORL 22 22 85 90 71 73 73 86 76 80 clutch 关键接管
Jrue_Holiday 2025 BOS 4 22 75 89 74 93 73 91 69 82 run 转换突袭
Kemba_Walker 2019 CHO 15 - 85 93 82 76 73 93 70 93 deep 远投牵制
Rudy_Gobert 2024 MIN 27 16 90 53 63 95 97 74 99 35 guard 强侧封锁
Bam_Adebayo 2022 MIA 13 12 96 87 72 89 95 76 94 37 clutch 关键接管
Ben_Wallace 2005 DET 3 14 86 43 65 99 96 75 99 37 clutch 关键补篮
Chauncey_Billups 2007 DET 1 11 81 91 87 75 72 92 66 81 drive 持球突破
Dennis_Rodman 1996 CHI 91 20 88 45 68 97 99 71 99 45 drive 持球冲框
Grant_Hill 1998 DET 33 24 91 88 85 83 79 86 82 42 cut 空切终结
Jaylen_Brown 2021 BOS 7 21 88 93 72 77 74 93 76 92 mid 中距离急停
Klay_Thompson 2015 GSW 11 12 82 93 70 81 72 93 65 98 guard 强侧封锁
LaMelo_Ball 2021 CHO 2 21 80 86 82 82 74 93 75 82 guard 强侧封锁
Brook_Lopez 2023 MIL 11 10 87 87 63 86 92 71 78 84 guard 强侧封锁
Draymond_Green 2016 GSW 23 19 85 83 91 93 94 76 89 83 pass 高位分球
Jrue_Holiday 2024 BOS 4 - 76 87 77 94 74 89 74 94 deep 远投牵制
Jrue_Holiday 2025 BOS 4 11 75 92 74 93 73 88 69 82 mid 中距离急停
Rudy_Gobert 2023 MIN 27 12 92 53 63 95 96 75 97 35 post 低位强攻
Chet_Holmgren 2024 OKC 7 22 88 87 68 83 93 76 83 86 deep 远投牵制
Chris_Paul 2024 GSW 3 24 75 86 85 74 75 84 68 82 cut 空切终结
Paolo_Banchero 2024 ORL 5 19 94 88 80 78 92 76 79 80 guard 强侧封锁
Austin_Reaves 2025 LAL 15 13 85 86 87 73 71 84 64 88 drive 变速突破
Elton_Brand 2006 LAC 42 - 94 88 71 92 96 72 93 35 post 低位强打
Walt_Frazier 1973 NYK 10 - 90 92 92 98 82 92 78 58 guard 外线紧逼
Muggsy_Bogues 1994 CHH 1 - 75 82 97 86 60 98 57 52 pass 穿针引线
Maurice_Cheeks 1983 PHI 10 - 83 80 92 97 69 91 54 46 run 抢断反击
Derek_Fisher 2001 LAL 2 - 74 82 78 84 82 80 52 87 clutch 关键远投
Bruce_Bowen 2005 SAS 12 - 69 72 65 98 80 83 61 89 guard 侧翼封锁
Harrison_Barnes 2015 GSW 40 - 85 81 67 82 83 86 78 87 cut 空切暴扣
Rudy_Gay 2011 MEM 22 - 91 86 68 82 84 91 76 83 mid 干拔跳投
Darrell_Armstrong 1999 ORL 10 - 80 81 87 86 62 95 59 78 run 板凳快攻
Darren_Collison 2018 IND 2 - 79 87 88 77 62 91 52 94 deep 弧顶冷箭
Jared_Dudley 2012 PHO 3 - 77 83 72 80 82 73 70 86 cut 底线空切
Kenny_Anderson 1994 NJN 7 - 84 80 96 78 65 94 58 70 pass 突分妙传
LaMarcus_Aldridge 2014 POR 12 - 90 95 72 82 89 73 95 47 mid 高位翻身
Carlos_Boozer 2008 UTA 5 - 94 87 76 76 95 75 96 32 post 低位转身
Channing_Frye 2016 CLE 9 - 74 83 66 72 78 65 74 87 deep 外拆远投
Ryan_Anderson 2012 ORL 33 - 82 85 63 70 82 71 86 92 deep 弧顶牵制
Festus_Ezeli 2015 GSW 31 - 84 45 48 85 91 67 84 25 guard 禁区协防
Ian_Clark 2017 GSW 21 - 78 82 71 68 61 85 49 84 cut 弱侧溜底
Jordan_Bell 2018 GSW 2 - 87 57 72 85 84 81 81 29 run 快下接力
Michael_Beasley 2011 MIN 8 - 87 88 67 68 81 81 77 80 mid 左侧急停
Quinn_Cook 2020 LAL 28 - 75 81 74 63 57 85 48 84 deep 弧顶接投
Brad_Daugherty 1992 CLE 43 - 92 84 83 80 92 66 92 30 post 低位勾手
Brandon_Bass 2012 BOS 30 - 86 87 58 79 89 72 78 30 mid 肘区接投
Brent_Barry 2005 SAS 17 - 77 82 84 73 67 78 63 87 pass 快速分球
Corey_Brewer 2014 MIN 13 - 85 71 68 83 66 95 62 67 run 抢断快下
Gilbert_Arenas 2006 WAS 0 - 90 92 86 74 78 94 62 91 clutch 决胜远投
Kenneth_Faried 2014 DEN 35 - 93 62 59 78 90 84 94 30 cut 顺下暴扣
Kentavious_Caldwell-Pope 2023 DEN 5 - 76 85 69 90 72 85 57 90 guard 外线追防
Scottie_Barnes 2022 TOR 4 - 88 76 81 85 86 83 83 65 run 推进反击
Boris_Diaw 2014 SAS 33 - 83 79 91 80 89 67 76 77 pass 高位分球
Bradley_Beal 2021 WAS 3 - 94 95 82 68 74 91 67 84 drive 变向强突
Danilo_Gallinari 2019 LAC 8 - 85 90 74 70 81 73 78 93 deep 外拆三分
DeMarcus_Cousins 2016 SAC 15 - 95 82 78 86 98 70 96 76 post 强攻低位
Doug_Christie 2003 SAC 13 - 76 83 85 97 77 84 68 85 guard 外线锁防
Will_Barton 2018 DEN 5 - 85 83 80 73 65 91 74 83 run 反击上篮
Grayson_Allen 2024 PHO 8 - 80 87 72 76 74 82 65 96 deep 底角接投
Alec_Burks 2014 UTA 10 - 87 78 71 69 72 88 64 76 cut 弱侧切入
Allen_Crabbe 2017 POR 23 - 76 85 62 71 66 81 59 94 deep 侧翼远投
Malik_Beasley 2024 MIL 5 - 76 86 64 71 73 83 62 92 deep 侧翼接投
Marco_Belinelli 2014 SAS 3 - 78 88 74 67 65 81 61 93 deep 绕掩护远投
Mark_Aguirre 1984 DAL 24 - 93 92 79 69 90 82 75 73 post 背身翻转
Mark_Eaton 1985 UTA 53 - 77 51 62 99 99 49 94 25 guard 篮下封盖
Raymond_Felton 2013 NYK 2 - 80 78 87 76 82 84 53 78 pass 突分调度
Andre_Drummond 2016 DET 0 - 91 41 56 89 98 73 99 25 post 禁区强攻
Ayo_Dosunmu 2022 CHI 12 - 82 78 79 81 70 89 59 81 run 反击推进
Deandre_Ayton 2021 PHO 22 - 94 78 59 88 93 74 94 31 cut 顺下空接
Desmond_Bane 2023 MEM 22 - 85 88 81 78 87 82 68 92 drive 变向切入
Eric_Bledsoe 2019 MIL 6 - 89 78 84 93 85 92 69 71 guard 后场压迫
Jamal_Crawford 2014 LAC 11 - 85 92 81 60 61 89 49 86 clutch 末节单打
Marc_Gasol 2013 MEM 33 - 86 85 87 98 95 60 84 38 guard 禁区指挥
Mikal_Bridges 2022 PHO 25 - 87 85 71 96 74 88 64 84 cut 弱侧穿插
Mookie_Blaylock 1997 ATL 10 - 78 83 91 96 66 92 71 87 run 抢断快推
Nick_Anderson 1995 ORL 25 - 86 83 76 82 82 84 68 90 deep 侧翼射手
Rafer_Alston 2008 HOU 12 - 77 77 88 80 61 92 59 81 pass 变向分球
Tom_Chambers 1990 PHO 24 - 96 88 69 69 85 85 81 65 drive 长驱暴扣
Vlade_Divac 2001 SAC 21 - 84 79 89 84 90 61 84 35 pass 高位策应
Jason_Collins 2003 NJN 35 - 72 57 59 84 93 58 75 30 guard 内线卡位
Jerryd_Bayless 2016 MIL 19 - 77 83 78 68 69 86 55 90 deep 弧顶接投
Jud_Buechler 1998 CHI 30 - 71 77 68 78 75 76 64 79 cut 底线切入
Kelenna_Azubuike 2009 GSW 7 - 87 81 61 77 85 85 75 91 drive 强侧突破
Keon_Clark 2002 TOR 7 - 86 63 58 90 74 80 86 26 guard 弱侧补防
Thomas_Bryant 2020 WAS 13 - 90 77 64 74 88 72 87 83 post 篮下强打
Yogi_Ferrell 2018 DAL 11 - 74 81 78 72 56 92 58 86 run 反击推进
Zach_Collins 2023 SAS 23 - 85 80 79 79 87 69 83 79 pass 高位分球
Antonio_Daniels 1999 SAS 33 - 79 71 80 73 76 87 52 59 drive 换手突进
James_Edwards 1990 DET 53 - 88 83 62 76 90 58 66 25 post 翻身跳投
Keyon_Dooling 2009 NJN 55 - 78 80 78 76 69 86 49 84 deep 弧顶接投
Khem_Birch 2019 ORL 24 - 85 49 59 82 87 72 81 26 cut 顺下空接
Mark_Blount 2004 BOS 30 - 84 76 61 84 85 66 84 28 guard 护筐协防
Rodrigue_Beaubois 2011 DAL 3 - 82 78 71 72 59 94 49 70 drive 变速切入
Seth_Curry 2021 PHI 31 - 79 90 76 64 59 80 52 96 deep 绕掩护远投
Shareef_Abdur-Rahim 2002 ATL 3 - 92 86 77 79 86 82 90 69 mid 肘区单打
Shawn_Bradley 2001 DAL 44 - 79 70 54 94 72 49 80 30 guard 高位封盖
Speedy_Claxton 2003 SAS 10 - 78 74 82 80 57 96 55 34 run 快攻推进
Maurice_Evans 2009 ATL 1 - 80 78 62 79 84 80 67 83 cut 弱侧切入
Ryan_Bowen 2005 HOU 40 - 71 63 64 81 73 75 67 47 guard 协防干扰
Amir_Coffey 2022 LAC 7 - 81 79 70 75 73 82 62 84 drive 左手突破
Brian_Cardinal 2011 DAL 35 - 65 75 72 74 82 58 65 84 deep 底角接投
Calvin_Booth 2001 DAL 52 - 78 70 54 87 75 65 78 28 guard 禁区封盖
Daequan_Cook 2009 MIA 14 - 72 80 60 69 68 82 60 86 deep 外线速射
Elden_Campbell 2004 DET 41 - 80 69 57 82 88 57 76 28 post 低位转身
Facundo_Campazzo 2021 DEN 7 - 70 74 90 81 62 88 51 77 pass 突分调度
Greg_Anthony 1999 POR 50 - 74 77 82 83 70 87 54 82 run 快攻推进
Marquese_Chriss 2020 GSW 32 - 87 64 70 79 80 80 84 39 cut 顺下空接
Stacey_Augmon 1995 ATL 2 - 87 69 70 90 76 88 73 32 run 反击长驱
Terrell_Brandon 1996 CLE 1 - 84 91 92 86 62 91 61 83 mid 急停跳投
Thanasis_Antetokounmpo 2021 MIL 43 - 83 57 62 80 85 87 72 48 drive 强侧突破
Travis_Best 2000 IND 4 - 79 80 84 78 74 90 52 75 pass 突分串联
Aron_Baynes 2014 SAS 16 - 78 66 58 79 93 60 82 27 guard 禁区协防
Bryn_Forbes 2021 MIL 7 - 73 86 63 59 60 80 52 95 deep 绕掩护接投
Dale_Davis 2000 IND 32 - 88 57 59 87 95 70 96 25 post 篮下强打
Dorian_Finney-Smith 2022 DAL 10 - 79 77 65 89 80 81 75 87 deep 底角投射
Devin_Brown 2005 SAS 23 - 78 75 68 78 77 82 64 79 cut 空切接应
Dewayne_Dedmon 2018 ATL 14 - 84 75 63 82 83 70 87 80 guard 禁区协防
Eddy_Curry 2007 NYK 34 - 92 64 49 65 96 62 77 30 post 低位强打
Kelvin_Cato 2003 HOU 13 - 82 49 52 86 89 66 85 25 guard 护筐封盖
Kris_Dunn 2018 CHI 32 - 81 73 84 89 76 89 70 67 run 抢断快攻
Markelle_Fultz 2023 ORL 20 - 87 82 88 81 76 89 66 65 pass 突分调度
Miles_Bridges 2022 CHO 0 - 93 81 76 77 88 90 82 76 drive 强突暴扣
Troy_Brown_Jr. 2023 LAL 7 - 76 76 67 79 73 79 71 84 deep 底角三分
Wilson_Chandler 2017 DEN 21 - 84 82 71 79 84 81 79 78 mid 侧翼急停
LaPhonso_Ellis 1994 DEN 20 - 86 76 64 84 85 81 87 37 post 低位强打
Al-Farouq_Aminu 2019 POR 8 - 78 71 66 88 81 80 84 78 guard 侧翼协防
Daniel_Ewing 2006 LAC 3 - 73 72 75 75 66 85 53 61 drive 变向切入
DeSagana_Diop 2006 DAL 7 - 73 43 52 90 95 61 87 25 guard 护筐封盖
Deyonta_Davis 2017 MEM 23 - 81 54 47 77 78 74 80 25 cut 顺下接应
Elijah_Bryant 2021 MIL 3 - 78 74 71 73 77 79 65 68 pass 突分调度
Jeremy_Evans 2012 UTA 40 - 90 55 51 75 67 88 75 26 run 快攻暴扣
Jevon_Carter 2023 MIL 5 - 72 83 76 85 72 86 52 91 deep 弧顶接投
Josh_Boone 2008 NJN 2 - 84 48 53 77 85 71 86 25 post 禁区强攻
José_Calderón 2009 TOR 8 - 75 86 94 69 88 80 54 88 pass 挡拆分球
D.J._Augustin 2011 CHA 14 - 75 80 86 67 84 89 51 81 drive 变速突破
Earl_Boykins 2006 DEN 11 - 77 85 79 65 82 94 38 78 run 快攻急停
Francisco_García 2009 SAC 32 - 76 81 72 81 82 78 66 84 deep 底角远投
Darrell_Arthur 2011 MEM 00 - 82 78 56 83 82 78 76 33 cut 中路顺下
Quincy_Acy 2015 NYK 4 - 80 66 58 82 80 74 84 65 post 低位强攻
Hamidou_Diallo 2022 DET 6 - 88 69 63 78 79 91 74 55 run 快下暴扣
Kessler_Edwards 2022 BRK 14 - 74 74 54 80 77 78 71 79 guard 侧翼补防
Gabriel_Deck 2021 OKC 6 - 81 71 74 76 76 75 78 42 post 背身终结
Goran_Dragić 2018 MIA 7 - 87 84 86 73 88 87 59 81 drive 左手变速突破
Wayne_Ellington 2018 MIA 2 - 70 82 63 73 84 80 55 91 deep 绕掩护远投
Will_Bynum 2010 DET 12 - 84 75 81 71 80 92 48 61 run 快攻推进
Tacko_Fall 2021 BOS 99 - 82 44 42 82 72 42 85 25 guard 禁区封盖
Tim_Frazier 2017 NOP 2 - 72 73 87 72 80 86 55 69 pass 挡拆分球
Tyler_Dorsey 2018 ATL 2 - 74 76 65 69 76 82 57 80 deep 侧翼接投
Usman_Garuba 2023 HOU 16 - 76 58 64 84 75 74 86 67 guard 换防协防
Carlos_Arroyo 2007 ORL 30 - 75 80 84 69 80 81 47 66 pass 突破分球
Jordan_Adams 2015 MEM 3 - 79 75 62 78 73 76 64 72 cut 空切抢点
Charles_Bassey 2023 SAS 28 - 82 60 58 85 73 68 89 42 guard 篮下封盖
Deonte_Burton 2019 OKC 30 - 79 71 57 78 73 82 67 65 drive 强突攻筐
Jaylen_Adams 2019 ATL 10 - 68 75 80 70 72 84 51 76 pass 突分调度
Tyler_Ennis 2018 LAL 10 - 75 72 82 74 79 83 57 61 run 快攻推进
Jonah_Bolden 2019 PHI 43 - 79 69 60 83 76 75 81 74 cut 顺下接应
James_Anderson 2014 PHI 9 - 77 76 69 74 83 79 68 76 deep 侧翼远投
MarShon_Brooks 2012 NJN 9 - 82 82 73 68 81 85 65 72 drive 变向突破
Gary_Forbes 2011 DEN 0 - 78 73 64 74 78 77 71 72 cut 底线切入
Diante_Garrett 2014 UTA 8 - 70 74 81 76 79 84 53 79 pass 挡拆分球
Dalano_Banton 2022 TOR 45 - 77 65 76 75 74 86 66 54 run 长驱快攻
Jose_Alvarado 2022 NOP 15 - 74 73 80 87 81 88 47 72 guard 后场抢断
Josh_Christopher 2022 HOU 9 - 82 74 69 75 77 86 58 69 drive 强突攻筐
James_Bouknight 2022 CHO 5 - 79 74 64 67 72 85 56 76 cut 空切终结
Dragan_Bender 2018 PHO 35 - 72 68 67 76 80 68 75 80 deep 外弹远投
Cristiano_Felício 2017 CHI 6 - 82 59 53 75 78 68 87 25 post 禁区补篮
Carsen_Edwards 2020 BOS 4 - 72 76 66 69 74 87 45 78 deep 急停远投
Jacob_Evans 2019 GSW 10 - 72 70 68 77 72 78 62 64 guard 侧翼协防
Kadeem_Allen 2019 NYK 0 - 78 76 81 80 76 81 55 80 pass 突分调度
Wendell_Carter_Jr. 2022 ORL 34 - 86 75 73 83 86 71 91 72 post 低位强攻
Trent_Forrest 2022 UTA 3 - 77 68 81 79 76 83 56 49 pass 挡拆分球
Sterling_Brown 2019 MIL 23 - 76 78 64 79 77 80 69 83 deep 底角接投
Tarik_Black 2017 LAL 28 - 84 50 52 81 77 72 86 25 cut 顺下接应
Jaron_Blossomgame 2019 CLE 4 - 77 68 56 76 75 79 78 65 run 快下终结
Zylan_Cheatham 2020 NOP 45 - 79 59 65 76 73 82 76 38 cut 空切攻筐
Milton_Doyle 2018 BRK 14 - 72 71 74 72 73 83 53 65 drive 变向突破
Antonius_Cleveland 2020 DAL 3 - 75 63 56 81 73 84 62 57 guard 侧翼协防
Jabari_Brown 2015 LAL 15 - 79 77 65 67 76 80 54 82 deep 侧翼远投
Chris_Chiozza 2022 GSW 2 - 68 70 82 73 75 88 44 68 pass 挡拆分球
Devon_Dotson 2021 CHI 3 - 74 70 75 75 72 89 49 62 run 快攻推进
Devontae_Cacok 2021 LAL 12 - 81 50 52 78 74 74 85 25 cut 顺下接应
Jabari_Bird 2018 BOS 26 - 78 71 60 75 72 83 61 66 drive 变向突破
Charles_Cooke 2018 NOP 4 - 72 68 61 76 73 80 60 65 guard 侧翼协防
Keljin_Blevins 2022 POR 21 - 72 68 58 74 72 77 62 69 cut 空切攻筐
Devin_Ebanks 2012 LAL 3 - 76 69 58 78 74 81 71 53 run 快下终结
Melvin_Frazier 2020 ORL 35 - 76 67 56 80 73 85 62 65 guard 外线封锁
Michael_Frazier 2020 HOU 21 - 70 74 61 73 72 77 55 77 deep 底角远投
Jack_Cooley 2018 SAC 45 - 80 57 51 75 72 60 88 25 post 禁区补篮
Derrick_Brown 2012 CHA 4 - 82 69 61 76 80 84 71 49 cut 底线切入
David_Andersen 2010 HOU 13 - 75 82 64 70 76 65 75 76 deep 外弹远投
Matt_Costello 2018 SAS 10 - 74 58 56 79 70 65 82 31 guard 禁区协防
Bonzie_Colson 2019 MIL 50 - 76 68 55 76 72 71 83 62 post 禁区补篮
Kyle_Alexander 2020 MIA 17 - 77 55 50 76 70 74 78 32 cut 顺下接应
Amida_Brimah 2021 IND 37 - 76 48 49 84 70 69 77 25 guard 禁区封盖
Bryce_Dejean-Jones 2016 NOP 31 - 78 74 64 75 77 83 65 78 deep 侧翼接投
Paul_Arizin 1962 PHW 11 - 86 91 68 74 88 80 76 65 cut 无球切入
Dave_Cowens 1973 BOS 18 - 89 82 77 92 96 83 97 36 run 快攻推进
Dave_DeBusschere 1973 NYK 22 - 82 85 74 96 89 77 91 60 guard 强侧协防
Walt_Bellamy 1971 ATL 8 - 89 68 65 84 89 74 91 25 post 低位强攻
Don_Chaney 1974 BOS 12 - 76 72 75 92 84 82 70 51 guard 外线封锁
Tom_Boerwinkle 1971 CHI 18 - 75 66 84 82 85 57 95 25 pass 高位策应
Alvan_Adams 1977 PHO 33 - 85 83 85 82 87 79 82 44 cut 中路空切
Dick_Barnett 1970 NYK 12 - 80 88 71 78 85 81 55 61 drive 变向急停
Wayne_Embry 1963 CIN 15 - 88 69 65 82 89 65 92 25 post 低位强攻
Bob_Boozer 1968 CHI 19 - 84 85 64 76 88 77 86 49 cut 底线切入
Jerry_Chambers 1967 LAL 40 - 74 75 58 71 72 81 65 51 run 快攻终结
Carlos_Clark 1984 BOS 40 - 72 68 62 82 75 81 58 45 guard 外线紧逼
Dee_Brown 1991 BOS 7 - 86 78 76 80 82 94 53 63 run 快攻暴扣
Keith_Erickson 1972 LAL 24 - 76 78 76 80 72 76 72 56 cut 底线切入
Larry_Costello 1967 PHI 21 - 73 81 86 78 76 75 53 52 pass 组织分球
Michael_Gbinije 2017 DET 9 - 71 66 64 76 72 77 58 61 guard 侧翼协防
Ron_Bonham 1965 BOS 21 - 74 80 57 67 72 73 63 62 cut 空切接应
M.L._Carr 1981 BOS 30 - 76 73 69 86 79 82 68 58 guard 强侧封锁
Dana_Barros 1991 SEA 11 - 75 82 77 70 80 87 42 90 deep 外线急投
Charles_Bradley 1983 BOS 35 - 76 69 63 74 73 84 59 47 drive 变向切入
Bill_Buntin 1966 DET 17 - 78 64 55 75 74 65 82 25 post 禁区补篮
John_Fairchild 1966 LAL 33 - 73 72 56 69 72 76 65 46 cut 底线切入
Kenny_Carr 1979 LAL 2 - 82 68 57 77 77 81 82 40 run 快攻终结
Bill_Bridges 1975 GSW 32 - 77 66 70 83 78 64 91 25 post 禁区补篮
Charlie_Brown_Jr. 2022 PHI 16 - 72 66 59 82 74 82 64 60 guard 侧翼协防
Jim_Cleamons 1976 CLE 35 - 76 78 84 90 86 81 61 52 guard 外线紧逼
John_Drew 1975 ATL 22 - 87 81 62 76 85 87 88 50 cut 空切终结
Ron_Brewer 1980 POR 10 - 79 84 71 74 85 82 58 54 drive 突破急停
Chaundee_Brown_Jr. 2022 ATL 45 - 76 71 57 76 73 81 66 70 run 快攻推进
Barry_Clemens 1968 CHI 16 - 76 80 64 74 79 74 71 54 cut 底线切入
Duane_Cooper 1993 LAL 5 - 72 71 79 74 74 86 48 64 pass 突分调度
Jerome_Beasley 2004 MIA 24 - 76 63 52 70 68 72 74 31 post 禁区强攻
Kedrick_Brown 2003 BOS 5 - 78 69 59 80 76 87 76 67 run 快攻暴扣
Morris_Almond 2009 UTA 22 - 76 79 57 69 74 78 58 67 cut 底线切入
Ronald_Dupree 2004 CHI 20 - 79 69 62 75 77 84 72 52 run 快攻终结
Paul_Davis 2007 LAC 40 - 75 72 56 73 72 62 80 27 post 低位强攻
Marcus_Banks 2008 MIA 5 - 80 76 76 82 77 90 51 81 drive 变向突破
Primož_Brezec 2006 CHA 7 - 82 78 58 71 80 62 79 27 post 低位强攻
Chris_Douglas-Roberts 2011 MIL 17 - 80 75 62 74 76 82 59 64 drive 变向突破
Gustavo_Ayón 2012 NOH 15 - 81 68 73 83 79 71 84 25 cut 顺下接应
Enes_Freedom 2016 OKC 11 - 88 77 56 66 83 69 93 59 post 禁区补篮
Michael_Dickerson 2000 VAN 8 - 84 85 70 77 70 90 56 85 run 快攻终结
Renaldo_Balkman 2007 NYK 32 - 79 60 62 84 80 82 85 35 cut 空切接应
Chris_Childs 2000 NYK 1 - 71 75 87 82 71 82 48 79 drive 持球突破
Alaa_Abdelnaby 1993 BOS 4 - 82 72 53 73 83 65 79 20 post 低位背打
Charlie_Bell 2007 MIL 42 - 78 80 79 79 67 84 54 81 drive 持球突破
Michael_Cage 1990 SEA 44 - 82 62 61 83 90 68 94 20 post 篮下强攻
Kenny_Gattison 1991 CHH 33 - 81 70 63 78 84 71 83 25 cut 顺下接应
Andrew_Gaze 1999 SAS 10 - 67 79 73 65 65 67 49 76 run 快攻接应
Quincy_Douby 2007 SAC 8 - 74 76 67 71 59 85 41 73 drive 持球突破
Maurice_Ager 2007 DAL 13 - 78 71 58 70 72 86 51 70 run 快攻终结
Victor_Claver 2013 POR 18 - 76 70 69 79 76 76 72 69 cut 空切接应
Keith_Booth 1998 CHI 22 - 75 63 59 73 80 73 74 33 post 低位强攻
Dwight_Buycks 2018 DET 20 - 77 75 77 73 64 85 48 70 drive 持球突破
Vítor_Luiz_Faverani 2014 BOS 38 - 79 66 52 79 84 60 82 51 post 低位强攻
Javaris_Crittenton 2009 WAS 8 - 78 67 79 74 72 84 62 38 run 快攻推进
Nate_Darling 2021 CHO 30 - 64 73 63 65 62 76 46 79 deep 外线接投
Vonteego_Cummings 2000 GSW 5 - 78 74 77 74 63 85 52 69 drive 持球突破
Rick_Brunson 1999 NYK 9 - 69 71 78 75 69 77 48 74 run 快攻推进
Randolph_Childress 1996 POR 12 - 72 78 73 69 62 80 47 79 deep 外线接投
Cory_Alexander 1996 SAS 1 - 76 72 76 74 62 83 46 70 drive 变向突破
Terry_Dehere 1994 LAC 24 - 74 77 76 70 64 81 48 72 mid 急停跳投
Bimbo_Coles 1993 MIA 12 - 76 74 82 80 69 86 54 67 run 快攻推进
Antonis_Fotsis 2002 MEM 6 - 78 76 64 73 74 73 76 78 cut 空切接应
Tony_Bennett 1993 CHH 25 - 68 77 79 71 61 77 44 83 deep 外线接投
Corey_Crowder 1992 UTA 15 - 75 73 61 73 77 74 68 78 cut 空切接应
Lionel_Chalmers 2005 LAC 0 - 70 69 76 72 63 84 45 66 drive 持球突破
Willie_Anderson 1989 SAS 40 - 85 81 79 78 76 86 68 41 run 快攻推进
Vince_Edwards 2019 HOU 12 - 68 72 62 71 74 73 67 75 deep 外线接投
Mike_Bantom 1981 IND 42 - 81 76 70 80 78 76 79 26 cut 空切接应
Larry_Drew 1983 KCK 22 - 83 83 89 76 61 88 49 39 drive 持球突破
Jeff_Cook 1981 PHO 45 - 76 71 67 79 78 70 80 28 run 快攻推进
Tom_Burleson 1975 SEA 16 - 77 66 57 82 79 57 83 18 post 低位强攻
Omar_Cook 2004 POR 10 - 71 67 81 75 64 84 47 60 drive 持球突破
Thomas_Gardner 2009 ATL 3 - 73 76 59 71 74 77 54 76 deep 外线接投
Marcus_Cousin 2011 UTA 50 - 74 61 49 76 83 61 79 20 post 低位强攻
Tony_Brown 1990 MIL 35 - 76 70 65 78 72 76 61 55 cut 空切接应
Corey_Gaines 1995 PHI 5 - 76 69 85 73 63 84 47 51 drive 持球突破
Steve_Bardo 1996 DET 25 - 73 68 70 78 74 77 65 48 run 快攻推进
Harry_Gallatin 1952 NYK 11 - 82 74 61 81 87 68 92 20 post 低位强攻
Nat_Clifton 1952 NYK 8 - 77 65 70 82 88 72 91 19 cut 空切接应
Claude_English 1971 POR 15 - 71 62 60 74 72 79 69 25 cut 空切接应
Jimmy_Collins 1972 CHI 22 - 73 71 66 72 61 82 47 39 drive 持球突破
John_Brown 1978 ATL 50 - 77 74 65 79 81 70 78 27 post 低位强攻
Mack_Calvin 1978 DEN 20 - 76 78 83 72 61 85 43 46 run 快攻推进
Sherron_Collins 2011 CHA 11 - 73 67 75 71 73 80 44 67 drive 持球突破
Sergei_Bazarevich 1995 ATL 5 - 74 76 82 74 61 84 46 71 run 快攻推进
Martynas_Andriuškevičius 2006 CLE 15 - 69 61 49 75 71 59 78 28 cut 空切接应
Ralph_Beard 1951 INO 12 - 82 86 81 76 64 88 50 45 mid 急停跳投
Dennis_Bell 1975 NYK 46 - 74 70 61 74 72 77 67 32 drive 持球突破
Bob_Feerick 1947 WSC 10 - 82 85 70 75 76 76 65 40 mid 急停跳投
Ernie_Calverley 1947 PRO 3 - 72 76 88 72 57 84 42 42 run 快攻推进
John_Beasley 1968 DLC 44 - 86 77 60 79 88 68 91 20 post 低位强攻
Joe_Crispin 2002 PHO 11 - 68 79 75 66 60 78 42 85 deep 外线接投
Norman_Black 1981 DET 50 - 74 69 66 72 73 78 56 38 drive 持球突破
Craig_Dill 1968 PTP 13 - 76 66 54 77 81 62 81 20 post 低位强攻
Charles_Beasley 1968 DLC 24 - 80 81 78 75 70 81 61 58 run 快攻推进
Keith_Appling 2016 ORL 15 - 72 68 72 74 61 85 44 63 drive 持球突破
Eric_Dawson 2012 SAS 23 - 76 68 55 77 81 67 83 25 post 低位强攻
Gian_Clavell 2018 DAL 8 - 71 74 67 72 64 79 55 77 deep 外线接投
Patrick_Christopher 2015 UTA 19 - 73 70 62 72 69 80 57 65 mid 急停跳投
Sim_Bhullar 2015 SAC 32 - 78 56 53 76 92 45 82 17 post 低位强攻
Matt_Freije 2007 ATL 4 - 72 73 62 69 74 71 68 67 cut 空切接应
Sharrod_Ford 2006 PHO 23 - 74 62 55 76 79 75 77 24 run 快攻推进
Nick_Fazekas 2008 LAC 20 - 80 75 61 72 76 63 82 56 cut 顺下接应
Robert_Archibald 2003 MEM 21 - 75 62 58 74 82 63 75 22 post 低位强攻
Javin_DeLaurier 2022 MIL 12 - 75 58 57 77 77 74 78 26 cut 顺下接应
Tyler_Davis 2019 OKC 34 - 78 62 57 73 85 56 79 21 post 低位强攻
DeVaughn_Akoon-Purcell 2019 DEN 23 - 76 71 66 72 69 81 58 64 drive 持球突破
Marques_Bolden 2021 CLE 24 - 75 59 54 78 81 66 78 23 cut 空切接应
Aleem_Ford 2022 ORL 11 - 73 72 60 73 70 76 66 73 deep 外线接投
Jaime_Echenique 2022 WAS 12 - 76 57 52 76 84 62 77 18 post 低位强攻
Rob_Edwards 2022 OKC 25 - 71 74 63 70 69 78 55 76 deep 定点远投
Shaq_Buchanan 2022 MEM 6 - 74 66 65 74 65 84 59 60 run 快攻推进
Jerome_Dyson 2012 NOH 11 - 76 66 72 73 65 84 55 52 drive 持球突破
Josh_Davis 2005 PHI 23 - 75 72 56 72 79 68 76 71 deep 外线接投
Mitch_Creek 2019 MIN 55 - 78 69 66 72 77 76 68 62 cut 空切接应
Will_Cherry 2015 CLE 5 - 69 65 71 75 61 85 49 64 run 快攻推进
Bill_Chamberlain 1974 PHO 24 - 77 74 63 71 72 78 69 54 cut 空切接应
Antonio_Anderson 2010 OKC 8 - 73 66 70 76 73 76 61 60 drive 持球突破
Ticky_Burden 1977 NYK 14 - 75 79 66 69 65 81 50 61 mid 急停跳投
Harold_Fox 1973 BUF 7 - 70 71 73 70 62 84 51 53 run 快攻推进
Bert_Cook 1955 NYK 5 - 72 74 69 73 68 79 61 54 mid 急停跳投
John_Barber 1957 STL 25 - 74 61 56 72 78 68 75 24 cut 空切接应
Gary_Bergen 1957 NYK 18 - 72 62 54 75 79 59 76 21 post 低位强攻
Mel_Daniels 1977 NYN 34 - 76 65 59 77 82 62 82 23 post 低位强攻
Geoff_Crompton 1983 SAS 50 - 75 58 55 76 87 56 80 18 post 低位强攻
Walt_Budko 1952 PHW 19 - 74 67 63 73 79 65 77 28 cut 空切接应
Bird_Averitt 1977 BUF 14 - 74 72 69 65 61 85 48 56 drive 持球突破
Dick_Farley 1959 DET 22 - 71 73 69 74 68 75 60 52 mid 急停跳投
Bob_Doll 1950 BOS 19 - 75 64 61 76 80 65 78 26 post 低位强攻
Jack_Burmaster 1950 SHE 10 - 73 71 72 69 66 80 55 51 drive 持球突破
Don_Boven 1952 MLH 18 - 74 66 65 72 78 71 72 42 cut 空切接应
Ed_Conlin 1957 SYR 8 - 75 75 68 70 72 73 72 54 mid 急停跳投
Bob_Gantt 1947 WSC 19 - 74 62 56 75 82 63 78 24 post 低位强攻
Charlie_Davis 1972 CLE 18 - 73 75 69 66 60 83 49 59 drive 持球突破
Lonnie_Eggleston 1949 STB 5 - 68 70 73 69 62 78 51 48 run 快攻推进
Chuck_Connors 1947 BOS 11 - 74 63 60 74 77 69 76 27 cut 空切接应
Mike_Butler 1970 NOB 10 - 71 76 68 68 62 81 53 77 deep 外线接投
Bill_Bunting 1970 CAR 42 - 73 68 59 71 73 73 68 42 cut 空切接应
Wayne_Chapman 1970 KEN 32 - 75 69 62 73 76 72 70 49 run 快攻推进
Brook_Lopez 2019 MIL 11 - 81 85 60 83 89 65 70 86 deep 弧顶远投
Draymond_Green 2022 GSW 23 - 78 68 91 93 86 73 83 61 run 抢板快推
Rudy_Gobert 2025 MIN 27 - 89 50 57 92 94 69 96 24 cut 顺下空接
Austin_Reaves 2024 LAL 15 - 82 84 85 72 68 81 62 84 pass 挡拆分球
Brook_Lopez 2025 MIL 11 25 83 84 61 85 88 61 71 83 post 低位强攻
Klay_Thompson 2014 GSW 11 06 79 90 67 81 70 81 54 94 cut 反跑空切
Draymond_Green 2015 GSW 23 15 81 72 82 96 90 78 86 72 drive 强突篮下
Austin_Reaves 2023 LAL 15 08 80 84 78 72 65 80 57 87 deep 定点远投
Brook_Lopez 2021 MIL 11 21 85 80 58 86 91 66 74 77 cut 顺下空接
Draymond_Green 2014 GSW 23 06 76 69 75 86 84 77 79 66 cut 弱侧空切
Jrue_Holiday 2018 NOP 11 18 85 82 85 93 78 89 60 74 drive 变向突破
Rudy_Gobert 2020 UTA 27 20 91 51 55 95 94 73 98 21 run 快下终结
Brook_Lopez 2014 BRK 11 14 88 82 56 80 90 67 75 28 mid 中距离跳投
Rudy_Gobert 2016 UTA 27 06 83 48 58 90 87 72 93 18 pass 手递手策应
Jrue_Holiday 2014 NOP 11 14 80 80 88 86 75 88 57 77 pass 挡拆分球
Austin_Reaves 2022 LAL 15 17 76 73 71 74 64 79 60 69 cut 弱侧空切
Brook_Lopez 2017 BRK 11 17 86 82 66 77 88 68 70 79 drive 面框突破
DeAaron_Fox 2019 SAC 5 - 84 81 86 74 66 98 55 76 mid 急停跳投
Austin_Reaves 2024 LAL 15 24 84 81 79 71 67 84 61 80 run 快攻抢分
Draymond_Green 2013 GSW 23 11 71 60 64 81 83 74 77 45 post 低位强攻
Rudy_Gobert 2023 MIN 27 23 88 49 57 93 95 71 98 20 clutch 关键补篮
Franz_Wagner 2024 ORL 22 18 86 85 84 76 74 85 72 75 pass 转移助攻
Adonal_Foyle 2005 GSW 31 - 74 44 42 85 90 61 86 15 guard 护筐封堵
Alex_Caruso 2020 LAL 4 - 76 74 79 91 68 88 60 74 run 快攻冲刺
Andrew_Bogut 2015 GSW 12 - 82 51 83 92 94 57 92 16 pass 长传策应
Anthony_Bennett 2014 CLE 15 - 76 63 49 60 83 73 74 57 drive 强力攻筐
Alex_English 1986 DEN 2 - 92 94 80 73 74 85 77 51 mid 高点跳投
Bill_Cartwright 1992 CHI 24 - 81 70 55 81 89 57 78 13 post 背身勾射
Carlos_Delfino 2011 MIL 10 - 75 82 75 80 71 78 73 84 pass 侧翼分球
Donte_DiVincenzo 2024 NYK 0 - 80 86 77 83 71 87 72 93 deep 跑位远投
"""
teams=dict(zip('CLE LAL CHI ORL GSW OKC NYK MIA HOU PHI DEN'.split(),'骑士 湖人 公牛 魔术 勇士 雷霆 尼克斯 热火 火箭 76人 掘金'.split()))
teams.update(SHE="希博伊根红人",MLH="密尔沃基老鹰",SYR="锡拉丘兹民族")
teams.update(STL="圣路易斯老鹰", NYN="纽约篮网")
teams.update(BUF="布法罗勇敢者")
teams.update(SAS="马刺",DAL="独行侠",MIN="森林狼",BOS="凯尔特人",NOH="黄蜂（新奥尔良）",PHO="太阳",TOR="猛龙",NJN="篮网")
teams.update(CHH="夏洛特黄蜂",PHW="费城勇士",MIL="雄鹿")
teams.update(UTA="爵士",POR="开拓者")
teams.update(SEA="超音速",BRK="篮网",CIN="辛辛那提皇家",SFW="旧金山勇士")
teams.update(IND="步行者",MEM="灰熊",ATL="老鹰",SAC="国王",NOP="鹈鹕",DET="活塞",CHO="黄蜂",LAC="快船")
extra_honors={
    "总冠军": set("""irvinky01-cle-2016 gasolpa01-lal-2010 piercpa01-bos-2008 ginobma01-sas-2005 parketo01-sas-2007 brownja02-bos-2024 rodmade01-chi-1996 billuch01-det-2004 wallabe01-det-2004 thompkl01-gsw-2017 boshch01-mia-2012 murraja01-den-2023
        jamesle01-lal-2020 bryanko01-lal-2000 bryanko01-lal-2009 jordami01-chi-1996
        onealsh01-lal-2001 curryst01-gsw-2022 duranke01-gsw-2017 wadedw01-mia-2006
        wadedw01-mia-2013 duncati01-sas-2003 duncati01-sas-2014 nowitdi01-dal-2011
        garneke01-bos-2008 chambwi01-phi-1967 chambwi01-lal-1972 antetgi01-mil-2021
        johnsma02-lal-1987 birdla01-bos-1986 birdla01-bos-1984 olajuha01-hou-1995
        olajuha01-hou-1994 russebi01-bos-1962 russebi01-bos-1969 leonaka01-tor-2019
        robinda01-sas-1999 allenra02-bos-2008 bryanko01-lal-2001 bryanko01-lal-2010
        onealsh01-lal-2000 onealsh01-mia-2006 jordami01-chi-1997 jamesle01-mia-2012
        abdulka01-mil-1971 abdulka01-lal-1985 jordami01-chi-1991 jordami01-chi-1998
        abdulka01-lal-1980 russebi01-bos-1965 russebi01-bos-1963 wadedw01-mia-2012
        tatumja01-bos-2024 ervinju01-phi-1983 abdulka01-lal-1987 birdla01-bos-1981
        malonmo01-phi-1983 johnsma02-lal-1980 jokicni01-den-2023 roberos01-mil-1971
        duncati01-sas-1999 duncati01-sas-2007""".split()),
    "总决赛 MVP": set("""piercpa01-bos-2008 parketo01-sas-2007 brownja02-bos-2024 billuch01-det-2004
        jamesle01-lal-2020 bryanko01-lal-2009 jordami01-chi-1996 onealsh01-lal-2001
        curryst01-gsw-2022 duranke01-gsw-2017 wadedw01-mia-2006 duncati01-sas-2003
        nowitdi01-dal-2011 chambwi01-lal-1972 antetgi01-mil-2021 johnsma02-lal-1987
        birdla01-bos-1986 birdla01-bos-1984 olajuha01-hou-1995 olajuha01-hou-1994
        leonaka01-tor-2019 bryanko01-lal-2010 onealsh01-lal-2000 jordami01-chi-1997
        jamesle01-mia-2012 abdulka01-mil-1971 abdulka01-lal-1985 jordami01-chi-1991
        jordami01-chi-1998 malonmo01-phi-1983 johnsma02-lal-1980 jokicni01-den-2023
        duncati01-sas-1999""".split()),
    "得分王": set("""westbru01-okc-2017 wilkido01-atl-1986 iversal01-phi-2002 wadedw01-mia-2009 embiijo01-phi-2022
        jordami01-chi-1988 jordami01-chi-1996 onealsh01-orl-1995 curryst01-gsw-2016
        duranke01-okc-2014 mcgratr01-orl-2003 iversal01-phi-2001 hardeja01-hou-2018
        chambwi01-phw-1962 anthoca01-nyk-2013 bryanko01-lal-2006 onealsh01-lal-2000
        gervige01-sas-1980 gervige01-sas-1982 jordami01-chi-1997 jordami01-chi-1990
        abdulka01-mil-1971 jordami01-chi-1991 jordami01-chi-1998 iversal01-phi-2005
        westje01-lal-1970 embiijo01-phi-2023 duranke01-okc-2012 doncilu01-dal-2024
        jordami01-chi-1987 curryst01-gsw-2021 chambwi01-sfw-1964""".split()),
    "助攻王": set("""halibty01-ind-2024
        jamesle01-lal-2020 roberos01-cin-1962 johnsma02-lal-1984""".split()),
    "抢断王": set("""paytoga01-sea-1996 iversal01-phi-2002
        jordami01-chi-1988 curryst01-gsw-2016 iversal01-phi-2001""".split()),
    "最佳第六人": set("""hardeja01-okc-2012""".split()),
}
extra_honors["最佳新秀"]={"wembavi01-sas-2024"}
extra_honors["总冠军"].add("howardw01-lal-2020")
extra_honors["助攻王"].add("nashst01-pho-2011")
extra_honors.setdefault("最佳新秀阵容一阵",set()).add("bookede01-pho-2016")
extra_honors["总冠军"].update("jamesle01-mia-2013 pippesc01-chi-1996 gilgesh01-okc-2025 curryst01-gsw-2017 parketo01-sas-2014".split())
extra_honors["总决赛 MVP"].update({"jamesle01-mia-2013", "gilgesh01-okc-2025"})
extra_honors["得分王"].add("gilgesh01-okc-2025")
extra_honors["助攻王"].update({"paulch01-lac-2014", "nashst01-pho-2005"})
extra_honors["抢断王"].add("paulch01-lac-2014")
extra_honors["篮板王"]={"malonmo01-phi-1985"}
extra_honors["总冠军"].add("pippesc01-chi-1992")
extra_honors["得分王"].add("gervige01-sas-1979")
extra_honors["助攻王"].add("stockjo01-uta-1992")
extra_honors["抢断王"].add("stockjo01-uta-1992")
extra_honors["助攻王"].add("youngtr01-atl-2025")
extra_honors["篮板王"].add("wallabe01-det-2003")
extra_honors["总冠军"].update({"russebi01-bos-1961", "gasolpa01-lal-2009", "rodmade01-chi-1998"})
extra_honors["篮板王"].update({"rodmade01-chi-1998", "howardw01-lal-2013"})
extra_honors["年度最佳关键球员"]={"brunsja01-nyk-2025"}
extra_honors["总冠军"].update({"johnsma02-lal-1988", "pippesc01-chi-1997", "curryst01-gsw-2015"})
extra_honors["得分王"].update({"robinda01-sas-1994", "gervige01-sas-1978"})
extra_honors["助攻王"].update({"stockjo01-uta-1995", "nashst01-pho-2007"})
extra_honors["篮板王"].update({"olajuha01-hou-1990", "malonmo01-phi-1984"})
extra_honors["盖帽王"]={"olajuha01-hou-1990"}
extra_honors["最佳第六人"].add("ginobma01-sas-2008")
extra_honors["最佳新秀"].add("rosede01-chi-2009")
extra_honors["最佳新秀阵容一阵"].add("rosede01-chi-2009")
extra_honors["总冠军"].update({"pippesc01-chi-1993", "pippesc01-chi-1998"})
extra_honors["助攻王"].add("stockjo01-uta-1994")
extra_honors["抢断王"].update({"iversal01-phi-2003", "butleji01-mia-2021"})
extra_honors["篮板王"].add("robinda01-sas-1991")
extra_honors["最佳新秀"].add("cartevi01-tor-1999")
extra_honors["最佳新秀阵容一阵"].update({"hardaan01-orl-1994", "cartevi01-tor-1999", "edwaran01-min-2021", "tatumja01-bos-2018"})
extra_honors["盖帽王"].update(['mutomdi01-den-1995'])
extra_honors["总冠军"].update(['boshch01-mia-2013', 'ginobma01-sas-2007', 'ginobma01-sas-2014', 'greendr01-gsw-2017', 'holidjr01-bos-2024', 'holmgch01-okc-2025', 'kiddja01-dal-2011', 'rodmade01-chi-1997', 'thompkl01-gsw-2015', 'thompkl01-gsw-2018'])
extra_honors["篮板王"].update(['jordade01-lac-2014', 'rodmade01-chi-1997'])
extra_honors["最佳新秀"].update(['ballla01-cho-2021', 'banchpa01-orl-2023'])
extra_honors["最佳新秀阵容一阵"].update(['ballla01-cho-2021', 'banchpa01-orl-2023', 'wagnefr01-orl-2022'])
extra_honors["总冠军"].update({"fraziwa01-nyk-1973", "cheekma01-phi-1983", "fishede01-lal-2001", "bowenbr01-sas-2005", "barneha02-gsw-2015"})
extra_honors["最佳第六人"].add("armstda01-orl-1999")
extra_honors["进步最快球员"]={"armstda01-orl-1999"}
extra_honors["总冠军"].add("fryech01-cle-2016")
extra_honors["进步最快球员"].add("anderry01-orl-2012")
extra_honors["总冠军"].update("ezelife01-gsw-2015 clarkia01-gsw-2017 belljo01-gsw-2018 cookqu01-lal-2020 barrybr01-sas-2005".split())
teams.update(CHA="山猫",WAS="奇才")
extra_honors["总冠军"].add("caldwke01-den-2023")
extra_honors["最佳新秀"].add("barnesc01-tor-2022")
extra_honors["最佳新秀阵容一阵"].add("barnesc01-tor-2022")
extra_honors["总冠军"].add("diawbo01-sas-2014")
extra_honors["总冠军"].add("belinma01-sas-2014")
extra_honors["盖帽王"].add("eatonma01-uta-1985")
extra_honors["篮板王"].add("drumman01-det-2016")
extra_honors.setdefault("最佳新秀阵容二阵",set()).add("dosunay01-chi-2022")
extra_honors["最佳第六人"].add("crawfja01-lac-2014")
extra_honors["抢断王"].add("blaylmo01-atl-1997")
extra_honors["总冠军"].update({"buechju01-chi-1998","daniean01-sas-1999"})
extra_honors["总冠军"].update({"edwarja01-det-1990","beaubro01-dal-2011","claxtsp01-sas-2003"})
extra_honors["总冠军"].update({"cardibr01-dal-2011","campbel01-det-2004"})
extra_honors["三分球大赛冠军"]={"cookda02-mia-2009"}
extra_honors["总冠军"].update({"antetth01-mil-2021","baynear01-sas-2014","forbebr01-mil-2021"})
extra_honors["总冠军"].add("brownde02-sas-2005")
extra_honors["总冠军"].add("bryanel01-mil-2021")
extra_honors.setdefault("扣篮大赛冠军",set()).add("evansje01-uta-2012")
extra_honors["最佳新秀阵容二阵"].add("brookma01-njn-2012")
extra_honors["总冠军"].add("chiozch01-gsw-2022")
extra_honors["总冠军"].add("debusda01-nyk-1973")
extra_honors.setdefault("全明星赛 MVP",set()).add("cowenda01-bos-1973")
extra_honors["总冠军"].update({"chanedo01-bos-1974","barnedi01-nyk-1970"})
extra_honors["总冠军"].add("clarkca01-bos-1984")
extra_honors["总冠军"].update({"erickke01-lal-1972","costela01-phi-1967","bonharo01-bos-1965","carrml01-bos-1981"})
extra_honors["最佳新秀阵容一阵"].add("brownde01-bos-1991")
extra_honors["扣篮大赛冠军"].add("brownde01-bos-1991")
extra_honors["总冠军"].add("bridgbi01-gsw-1975")
extra_honors["最佳新秀阵容一阵"].add("drewjo01-atl-1975")
teams.update(VAN="温哥华灰熊")
extra_honors["总冠军"].add("gazean01-sas-1999")
extra_honors["总冠军"].add("boothke01-chi-1998")
extra_honors["最佳新秀阵容一阵"].add("anderwi01-sas-1989")
teams.update(KCK="堪萨斯城国王")
extra_honors["最佳新秀阵容一阵"].add("burleto01-sea-1975")
teams.update(INO="印第安纳波利斯奥林匹亚人")
teams.update(WSC="BAA 华盛顿国会", PRO="BAA 普罗维登斯蒸汽压路机", DLC="ABA 达拉斯丛林队")
historical = {("BAA","1947","feeribo01"), ("BAA","1947","calveer01"), ("ABA","1968","beasljo01")}
historical.update({("ABA","1968","dillcr01"), ("ABA","1968","beaslch01")})
teams.update(PTP="ABA 匹兹堡风笛手")
extra_honors.setdefault("ABA 总冠军",set()).add("dillcr01-ptp-1968")
teams.update(STB="BAA 圣路易斯轰炸机")
historical.update({("BAA","1947","ganttbo01"),("BAA","1947","connoch01"),("BAA","1949","egglelo01")})
teams.update(NOB="ABA 新奥尔良海盗",CAR="ABA 卡罗来纳美洲狮",KEN="ABA 肯塔基上校")
historical.update({("ABA","1970",pid) for pid in ("butlemi01","buntibi02","chapmwa01")})
extra_honors["总冠军"].add("greendr01-gsw-2022")
extra_honors.setdefault("NBA 杯冠军",set()).update({"reaveau01-lal-2024","lopezbr01-mil-2025"})
extra_honors["总冠军"].update({"greendr01-gsw-2015","lopezbr01-mil-2021"})
extra_honors["总冠军"].add("cartwbi01-chi-1992")
extra_honors["总冠军"].update({"carusal01-lal-2020","bogutan01-gsw-2015"})
archive=ZipFile(sys.argv[1])
def rows(name):
    with archive.open(name+'.csv') as reader:
        for r in csv.DictReader(io.TextIOWrapper(reader,encoding='utf-8-sig')):
            if (r.get('lg','NBA')=='NBA' or (r.get('lg'),r['season'],r.get('player_id')) in historical) and int(r['season'])<=2026:
                yield r
import unicodedata
def key(r):
    if r.get("player_id") == "beaslch01":
        return "Charles Beasley", r["season"], r["team"]
    return r["player"].replace("Amar’e","Amare").replace("Amar'e","Amare").replace("Stojaković","Stojakovic").replace("Anfernee Hardaway","Penny Hardaway").replace("Ginóbili","Ginobili").replace("De'Aaron","DeAaron").replace("Dončić","Doncic").replace("Jokić","Jokic").replace("'",'’'),r['season'],r['team']
pg={key(r):r for r in rows('Player Per Game')}
roles={key(r):r for r in rows('Player Play By Play')}
honors={}
for r in rows('End of Season Teams'):
    title={'All-BAA':'BAA 最佳阵容','All-ABA':'ABA 最佳阵容','All-NBA':'最佳阵容','All-Defense':'最佳防守阵容'}.get(r['type'])
    if title:
        honors.setdefault((r['player_id'],r['season']),[]).append(title+' 一二三'[int(r['number_tm'][0])]+'阵')
for r in rows('All-Star Selections'):
    honors.setdefault((r['player_id'],r['season']),[]).append('ABA 全明星入选' if r.get('lg')=='ABA' else '全明星入选')
for r in rows('Player Award Shares'):
    if r['winner']=='TRUE' and r['award'] in ('nba mvp','nba dpoy'):
        honors.setdefault((r['player_id'],r['season']),[]).append('常规赛 MVP' if r['award']=='nba mvp' else '最佳防守球员')
cards=[]
used_seasons=set()
for row in spec.strip().splitlines():
    n,y,t,jersey,s,*rest=row.split()
    name=n.replace('_',' ')
    k=name,y,t
    r=pg[k]
    # StatMuse positions for missing 1949-50 entries. Burmaster also wore 5.
    if r["pos"]=="NA" and k in {("Bob Doll","1950","BOS"),("Jack Burmaster","1950","SHE")}:
        r=dict(r,pos="PF" if name=="Bob Doll" else "SG")
    # StatMuse position histories supplement missing 1956-57 positions.
    if r["pos"]=="NA" and k in {("John Barber","1957","STL"),("Gary Bergen","1957","NYK")}:
        r=dict(r,pos="PF" if name=="John Barber" else "C")
    if r["lg"]=="BAA" and r["pos"]=="NA":
        r=dict(r,pos={"ganttbo01":"PF","connoch01":"PF","egglelo01":"PG","feeribo01":"SF","calveer01":"PG"}[r["player_id"]])
    # Career archive lists G only. PG/SG is a gameplay assignment.
    if k == ("Ralph Beard", "1951", "INO") and r["pos"] == "NA":
        r = dict(r, pos="PG")
    # Portland roster lists F, Claude English biography specifies small forward.
    if k == ("Claude English", "1971", "POR") and r["pos"] == "NA":
        r = dict(r, pos="SF")
    age=int(r['age'])
    season=str(int(y)-1)+'–'+y[-2:]
    cid=name if s=="-" else name+" · "+(season if s=="*" else "2K"+s)
    if k==("DeAaron Fox","2019","SAC"): cid="De"+chr(39)+"Aaron Fox"
    awards=honors.get((r['player_id'],y),[])[:]
    image_id=r['player_id']+'-'+t.lower()+'-'+y
    awards.extend(title for title,ids in extra_honors.items() if image_id in ids)
    # A second legacy key can represent a different play style in the same season.
    # Keep the real statistics and awards, and give the artwork a stable variant ID.
    if image_id in used_seasons:
        image_id += '-'+('duo' if s=='*' else 'base' if s=="-" else 'v'+s)
        season += ' · '+rest[9]
    else:
        used_seasons.add(image_id)
    alt=[p for p in ['PG','SG','SF','PF','C'] if p!=r['pos'] and int(roles.get(k,{}).get(p.lower()+'_percent') or 0)>=12]
    if k == ("Bob Feerick","1947","WSC"): alt = ["SG"]
    if k == ("Ralph Beard", "1951", "INO"): alt = ["SG"]
    if n=="LeBron_James" and y=="2020": alt=['SF']
    per={a:float(r[a+"_per_game"]) if r.get(a+"_per_game") not in (None,"","NA") else None for a in ("pts","trb","ast","stl","blk","tov")}
    print(n,y,r['pos'],alt,awards,per['pts'])
    cards.append(dict(cardId=cid,playerId=''.join(c for c in unicodedata.normalize('NFD',name.lower()) if c.isalpha()),name=name,
        season=season,year=int(y),team=teams[t],teamCode=t,age=age,number=jersey if jersey=="00" else int(jersey),positions=[r['pos']]+alt,
        perGame=per,games=int(r['g']),honors=awards,attributes=dict(zip('finish shot pass def strength speed boards three'.split(),map(int,rest[:8]))),
        trigger=rest[8],trait=rest[9],imageId=image_id,
        source='NBA ABA BAA Stats · '+r['player_id']+' / '+t+' / '+y,verification='BAA 生涯位置按游戏细分 · 属性为游戏估值' if r['lg']=='BAA' else '生涯档案为后卫，PG 和 SG 为游戏设定 · 属性为游戏估值' if image_id=='beardra01-ino-1951' else '赛季统计与主位已核对 · 属性为游戏估值 · 号码和荣誉待复核'))
assert len(cards)==len({c['imageId'] for c in cards})==len(spec.strip().splitlines())
with open('data/seasons.js','w') as f:
    f.write('const seasonCards=[\n'+',\n'.join(json.dumps(c,ensure_ascii=False) for c in cards)+'\n];\n')
