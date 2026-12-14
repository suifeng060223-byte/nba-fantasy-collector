// Optional fallbacks for the standalone web edition. The embedded build omits this file.
const WebSources=(()=>{
const PLAYER_PHOTOS={
'Stephen Curry':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/201939.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'LeBron James':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/2544.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Michael Jordan':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/893.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Kobe Bryant':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/977.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Shaquille O’Neal':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/406.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Kevin Durant':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/201142.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Giannis Antetokounmpo':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/203507.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Nikola Jokic':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/203999.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Luka Doncic':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1629029.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Jayson Tatum':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1628369.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Joel Embiid':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/203954.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Damian Lillard':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/203081.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Anthony Edwards':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1630162.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Shai Gilgeous-Alexander':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1628983.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Victor Wembanyama':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1641705.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Jimmy Butler':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/202710.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Kyrie Irving':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/202681.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Jaylen Brown':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1627759.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Chris Paul':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/101108.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Klay Thompson':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/202691.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Draymond Green':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/203110.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Jrue Holiday':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/201950.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Brook Lopez':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/201572.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Austin Reaves':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1630559.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Rudy Gobert':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/203497.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Pau Gasol':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/2200.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Dirk Nowitzki':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1717.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Tim Duncan':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1495.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Allen Iverson':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/947.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Dwyane Wade':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/2548.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Magic Johnson':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/77142.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Larry Bird':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1449.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Hakeem Olajuwon':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/165.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Kareem Abdul-Jabbar':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/76003.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Bill Russell':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/78049.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Wilt Chamberlain':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/76375.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Oscar Robertson':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/600015.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Julius Erving':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/76681.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Charles Barkley':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/787.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Karl Malone':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/252.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'John Stockton':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/304.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Scottie Pippen':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/937.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Dennis Rodman':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/23.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'David Robinson':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/764.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Patrick Ewing':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/121.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Reggie Miller':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/397.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Ray Allen':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/951.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Paul Pierce':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1718.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Kevin Garnett':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/708.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Steve Nash':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/959.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Tracy McGrady':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1503.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Vince Carter':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1713.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Yao Ming':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/2397.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Manu Ginobili':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1938.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Tony Parker':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/2225.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Penny Hardaway':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/358.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Grant Hill':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/255.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Carmelo Anthony':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/2546.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Russell Westbrook':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/201566.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'James Harden':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/201935.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Kawhi Leonard':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/202695.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Paul George':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/202331.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Devin Booker':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1626164.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Donovan Mitchell':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1628378.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Ja Morant':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1629630.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Trae Young':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1629027.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Tyrese Haliburton':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1630169.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Paolo Banchero':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1631094.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Chet Holmgren':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1631096.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Jalen Brunson':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1628973.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'DeAaron Fox':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1628368.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Bam Adebayo':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1628389.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Zion Williamson':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1629627.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Franz Wagner':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1630532.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'LaMelo Ball':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1630163.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Derrick Rose':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/201565.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Dwight Howard':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/2730.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Chauncey Billups':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1497.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Ben Wallace':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1112.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Moses Malone':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/77449.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'George Gervin':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/76804.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Elgin Baylor':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/76127.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Jerry West':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/78497.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Dominique Wilkins':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/1122.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Chris Bosh':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/2547.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Dikembe Mutombo':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/87.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Shawn Kemp':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/431.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Gary Payton':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/56.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Jason Kidd':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/467.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Peja Stojakovic':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/978.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Kemba Walker':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/202689.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Brandon Roy':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/200750.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'},
'Amare Stoudemire':{url:'https://cdn.nba.com/headshots/nba/latest/1040x760/2405.png',credit:'NBA.com official player headshot',source:'https://www.nba.com/players'}
};
// 高稀有度卡优先使用球员真实比赛/场上照片；普通卡继续使用标准球员照。
// 场上照片来自 Wikimedia Commons，保留来源页以便核对作者与许可。

const EXTRA_NBA_IDS={"Al Horford":201143,"Mike Conley":201144,"Kyle Lowry":200768,"DeMar DeRozan":201942,"Kevin Love":201567,"Andre Iguodala":2738,"Rajon Rondo":200765,"Marc Gasol":201188,"Blake Griffin":201933,"DeAndre Jordan":201599,"Ricky Rubio":201937,"John Wall":202322,"Bradley Beal":203078,"Isaiah Thomas":202738,"Gordon Hayward":202330,"Khris Middleton":203114,"CJ McCollum":203468,"Jamal Murray":1627750,"Aaron Gordon":203932,"Michael Porter Jr.":1629008,"Deandre Ayton":1629028,"Mikal Bridges":1628969,"Miles Bridges":1628970,"OG Anunoby":1628384,"Pascal Siakam":1627783,"Fred VanVleet":1627832,"Scottie Barnes":1630567,"Evan Mobley":1630596,"Darius Garland":1629636,"Jarrett Allen":1628386,"Jaren Jackson Jr.":1628991,"Desmond Bane":1630217,"Tyrese Maxey":1630178,"Jalen Green":1630224,"Alperen Sengun":1630578,"Cade Cunningham":1630595,"Josh Giddey":1630581,"Jalen Williams":1631114,"Dejounte Murray":1627749,"Brandon Ingram":1627742,"Julius Randle":203944,"Karl-Anthony Towns":1626157,"Kristaps Porzingis":204001,"Domantas Sabonis":1627734,"Nikola Vucevic":202696,"Zach LaVine":203897,"Andrew Wiggins":203952,"Andrew Bogut":101106,"Luol Deng":2736,"Joakim Noah":201149,"Carlos Boozer":2430,"David West":2561,"Zach Randolph":2216,"Rasheed Wallace":739,"Richard Hamilton":1888,"Tayshaun Prince":2419,"Jason Terry":1891,"Shane Battier":2203,"Mike Miller":2034,"Lamar Odom":1885,"Metta World Peace":1897,"Antawn Jamison":1712,"Baron Davis":1884,"Steve Francis":1883,"Stephon Marbury":452,"Michael Finley":709,"Sam Cassell":208,"Latrell Sprewell":84,"Chris Webber":185,"Juwan Howard":436,"Alonzo Mourning":297,"Tim Hardaway":896,"Mitch Richmond":782,"Chris Mullin":904,"Drazen Petrovic":77845,"Toni Kukoc":389,"Arvydas Sabonis":717,"Rik Smits":22,"Reggie Jackson":202704,"Steven Adams":203500,"Clint Capela":203991,"Jusuf Nurkic":203994,"Bobby Portis":1626171,"Malcolm Brogdon":1627763,"Marcus Smart":203935,"Derrick White":1628401,"Alex Caruso":1627936,"Norman Powell":1626181,"Ivica Zubac":1627826,"Anfernee Simons":1629014,"Tyler Herro":1629639,"Duncan Robinson":1629130,"Terry Rozier":1626179,"Jordan Poole":1629673,"Kyle Kuzma":1628398,"Buddy Hield":1627741,"Harrison Barnes":203084,"Keldon Johnson":1629640,"Devin Vassell":1630170,"Jalen Suggs":1630591,"Walker Kessler":1631117,"Lauri Markkanen":1628374,"Collin Sexton":1629012,"John Collins":1628381,"Bogdan Bogdanovic":203992,"Bojan Bogdanovic":202711};
for(const [name,id] of Object.entries(EXTRA_NBA_IDS)){if(!PLAYER_PHOTOS[name])PLAYER_PHOTOS[name]={url:'https://cdn.nba.com/headshots/nba/latest/1040x760/'+id+'.png',credit:'NBA.com player headshot',source:'https://www.nba.com/players'};}
function findPhoto(map,n){return map[n]||Object.entries(map).find(([k])=>photoKey(k)===photoKey(n))?.[1]}
const ACTION_PHOTOS={
'Stephen Curry':{url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7a/Stephen_Curry_close_up.jpg/960px-Stephen_Curry_close_up.jpg',credit:'Stephen Curry · Warriors game photo · Noah Salzman',source:'https://commons.wikimedia.org/wiki/File:Stephen_Curry_close_up.jpg',position:'center 28%'},
'LeBron James':{url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4e/LeBron_James_%2831944491583%29.jpg/960px-LeBron_James_%2831944491583%29.jpg',credit:'LeBron James · Cavaliers game action · Keith Allison (CC BY-SA 2.0)',source:'https://commons.wikimedia.org/wiki/File:LeBron_James_(31944491583).jpg',position:'center 42%'},
'Shaquille O’Neal':{url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/6/67/Shaquille_O%27Neal1.jpg/500px-Shaquille_O%27Neal1.jpg',credit:'Shaquille O’Neal · Miami Heat game photo · Keith Allison (CC BY-SA 2.0)',source:'https://commons.wikimedia.org/wiki/File:Shaquille_O%27Neal1.jpg',position:'center 35%'},
'Kobe Bryant':{url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/4/46/Kobe_B_Bryant.jpg/500px-Kobe_B_Bryant.jpg',credit:'Kobe Bryant · Lakers game photo',source:'https://commons.wikimedia.org/wiki/File:Kobe_B_Bryant.jpg',position:'center 28%'},
'Michael Jordan':{url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b5/Jordan_northcarolina_1983.jpg/960px-Jordan_northcarolina_1983.jpg',credit:'Michael Jordan · North Carolina game action · AP Photo (public domain in US)',source:'https://commons.wikimedia.org/wiki/File:Jordan_northcarolina_1983.jpg',position:'center 35%'},
'Kevin Durant':{url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5e/Durant.jpg/960px-Durant.jpg',credit:'Kevin Durant · Texas basketball game photo · Corpx (CC BY 2.5)',source:'https://commons.wikimedia.org/wiki/File:Durant.jpg',position:'center 42%'},
'Allen Iverson':{url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/e/e4/Allen_Iverson.jpg/960px-Allen_Iverson.jpg',credit:'Allen Iverson · game photo · Keith Allison (CC BY-SA 2.0)',source:'https://commons.wikimedia.org/wiki/File:Allen_Iverson.jpg',position:'center 38%'},
'Giannis Antetokounmpo':{url:'https://commons.wikimedia.org/wiki/Special:FilePath/Giannis_Antetokounmpo_vs_Golden_State_Warriors_2025.jpg?width=700',credit:'Giannis Antetokounmpo · Bucks vs Warriors 2025 · Nowoco (CC0)',source:'https://commons.wikimedia.org/wiki/File:Giannis_Antetokounmpo_vs_Golden_State_Warriors_2025.jpg',position:'center 38%'},
'Jayson Tatum':{url:'https://commons.wikimedia.org/wiki/Special:FilePath/20160330_MCDAAG_Jayson_Tatum_attacking.jpg?width=700',credit:'Jayson Tatum · attacking the basket · Wikimedia Commons',source:'https://commons.wikimedia.org/wiki/File:20160330_MCDAAG_Jayson_Tatum_attacking.jpg',position:'center 35%'},
'Luka Doncic':{url:'https://commons.wikimedia.org/wiki/Special:FilePath/Luka_Don%C4%8Di%C4%87_2021.jpg?width=700',credit:'Luka Dončić · Mavericks game photo · Erik Drost',source:'https://commons.wikimedia.org/wiki/File:Luka_Don%C4%8Di%C4%87_2021.jpg',position:'center 38%'}
};
// Only query biographies for visible players whose configured images failed.
const biographyPhotos=new Map();
function biographyPhoto(name){
 const key=photoKey(name);
 if(!biographyPhotos.has(key)){
  const url='https://en.wikipedia.org/api/rest_v1/page/summary/'+encodeURIComponent(name.replace(/ /g,'_'));
  biographyPhotos.set(key,fetch(url,{cache:'force-cache'}).then(res=>res.ok?res.json():null).then(data=>{
   const image=data?.thumbnail?.source;
   if(!image?.startsWith('https://upload.wikimedia.org/')||
      !/basketball player/i.test(data.description||'')||photoKey(data.title)!==key)return null;
   return {url:image,credit:'Wikipedia',source:data.content_urls.desktop.page};
  }).catch(()=>null));
 }
 return biographyPhotos.get(key);
}

function backup(name,nba,head){
 const remote=nba
  ? {...head,url:'https://cdn.nba.com/headshots/nba/latest/260x190/'+nba+'.png'}
  : !head&&findPhoto(PLAYER_PHOTOS,name);
 const game=findPhoto(ACTION_PHOTOS,name);
 return {remote,fallbackGame:game&&{...game,action:true}};
}
return {backup,biographyPhoto,rosters:['https://raw.githubusercontent.com/ricky1435/NBA-Reference-Scraper/main/nba_players.csv','https://cdn.jsdelivr.net/gh/ricky1435/NBA-Reference-Scraper@main/nba_players.csv']};
})();
