// Pack static AI illustrated portrait sheets. Omit grid seams, center crop to card ratio.
const fs=require('node:fs'), {PNG}=require('pngjs');
const ids=`bryanko01-lal-2000 bryanko01-lal-2009 curryst01-gsw-2016 curryst01-gsw-2022
duranke01-gsw-2017 duranke01-okc-2014 iversal01-den-2008 iversal01-phi-2001
jamesle01-cle-2009 jamesle01-lal-2020 jordami01-chi-1988 jordami01-chi-1996
mcgratr01-hou-2008 mcgratr01-orl-2003 onealsh01-lal-2001 onealsh01-orl-1995
rosede01-chi-2011 rosede01-nyk-2021 wadedw01-mia-2006 wadedw01-mia-2013`.split(/\s+/);
const cards=JSON.parse(fs.readFileSync("data/seasons.js","utf8").split("=")[1].trim().slice(0,-1));
ids.push(...`mingya01-hou-2003 mingya01-hou-2009 duncati01-sas-2003 duncati01-sas-2014 nowitdi01-dal-2003 nowitdi01-dal-2011 garneke01-min-2004 garneke01-bos-2008 paulch01-noh-2008 paulch01-pho-2021 nashst01-dal-2003 nashst01-pho-2006 cartevi01-tor-2001 cartevi01-njn-2007 hardeja01-okc-2012 hardeja01-hou-2018`.split(" "));
ids.push(...`chambwi01-phw-1962 chambwi01-phi-1967 chambwi01-lal-1972 chambwi01-lal-1973 antetgi01-mil-2019 antetgi01-mil-2021 jokicni01-den-2021 jokicni01-den-2022 johnsma02-lal-1987 johnsma02-lal-1990 birdla01-bos-1986 birdla01-bos-1984 olajuha01-hou-1995 olajuha01-hou-1994 russebi01-bos-1962 russebi01-bos-1969`.split(" "));
ids.push(...`malonka01-uta-1990 malonka01-uta-1997 leonaka01-sas-2016 leonaka01-tor-2019 barklch01-phi-1987 barklch01-pho-1993 pippesc01-chi-1994 pippesc01-por-2000 robinda01-sas-1992 robinda01-sas-1999 stockjo01-uta-1990 stockjo01-uta-1997 allenra02-mil-2001 allenra02-bos-2008 anthoca01-den-2007 anthoca01-nyk-2013`.split(" "));
ids.push(...`bryanko01-lal-2006 bryanko01-lal-2001 bryanko01-lal-2010 bryanko01-lal-2014 onealsh01-lal-2000 onealsh01-lal-1998 onealsh01-mia-2006 onealsh01-bos-2011 gervige01-sas-1980 gervige01-sas-1982 jordami01-chi-1997 jordami01-chi-1990 jamesle01-mia-2012 jamesle01-cle-2018 abdulka01-mil-1971 abdulka01-lal-1985 jordami01-chi-1991 jordami01-chi-1998 abdulka01-lal-1980 abdulka01-mil-1974`.split(" "));
ids.push(...`iversal01-phi-2005 russebi01-bos-1958 russebi01-bos-1965 russebi01-bos-1963 lillada01-por-2020 nowitdi01-dal-2018 nowitdi01-dal-2002 nowitdi01-dal-2007 wadedw01-mia-2012 antetgi01-mil-2017 antetgi01-mil-2023 antetgi01-mil-2020 olajuha01-hou-1986 olajuha01-hou-1997 olajuha01-hou-1993 hardeja01-cle-2026`.split(" "));
ids.push(...`tatumja01-bos-2022 tatumja01-bos-2024 westje01-lal-1970 embiijo01-phi-2023 embiijo01-phi-2021 ervinju01-phi-1981 ervinju01-phi-1983 abdulka01-lal-1977 abdulka01-lal-1987 duranke01-sea-2008 duranke01-okc-2012 duranke01-brk-2022 bryanko01-lal-2008 birdla01-bos-1981 birdla01-bos-1988 birdla01-bos-1985`.split(" "));
ids.push(...`doncilu01-dal-2019 doncilu01-dal-2021 doncilu01-lal-2025 doncilu01-dal-2024`.split(" "));
ids.push(...`malonmo01-hou-1982 malonmo01-phi-1983 jokicni01-den-2017 jokicni01-den-2026`.split(" "));
ids.push(...`roberos01-cin-1962 johnsma02-lal-1980 johnsma02-lal-1984 johnsma02-lal-1989`.split(" "));
ids.push(...`jamesle01-cle-2006 jamesle01-lal-2023 jordami01-chi-1987 jokicni01-den-2023`.split(" "));
ids.push(...`roberos01-mil-1971 gilgesh01-okc-2021 onealsh01-orl-1994 curryst01-gsw-2012 curryst01-gsw-2024 curryst01-gsw-2021 duncati01-sas-2010 duncati01-sas-1999 duncati01-sas-2007 duncati01-sas-2002 chambwi01-sfw-1964 chambwi01-phi-1968`.split(" "));
ids.push(...`wembavi01-sas-2024 bookede01-pho-2022 mitchdo01-uta-2021 bayloel01-lal-1967 kiddja01-njn-2002 edwaran01-min-2024 irvinky01-cle-2016 gasolpa01-lal-2010 ewingpa01-nyk-1994 millere01-ind-1995 piercpa01-bos-2008 westbru01-okc-2017 georgpa01-ind-2014 moranja01-mem-2022 youngtr01-atl-2022 brunsja01-nyk-2024`.split(" "));
ids.push(...`howardw01-orl-2011 wilkido01-atl-1986 butleji01-mia-2023 ginobma01-sas-2005 parketo01-sas-2007 hardaan01-orl-1996 halibty01-ind-2024 foxde01-sac-2023 willizi01-nop-2021 kempsh01-sea-1996 paytoga01-sea-1996 brownja02-bos-2024 rodmade01-chi-1996 hillgr01-det-1997 adebaba01-mia-2024 ballla01-cho-2025`.split(" "));
ids.push(...`billuch01-det-2004 wallabe01-det-2004 thompkl01-gsw-2017 griffbl01-lac-2014 boshch01-mia-2012 roybr01-por-2009 banchpa01-orl-2024 holmgch01-okc-2024 murraja01-den-2023 mingya01-hou-2007 mcgratr01-orl-2002 iversal01-phi-2002 wadedw01-mia-2009 tatumja01-bos-2023 embiijo01-phi-2022 garneke01-min-2003`.split(" "));
ids.push("bookede01-pho-2016","wadedw01-mia-2016","howardw01-lal-2020","nashst01-pho-2011");
ids.push("edwaran01-min-2022","adebaba01-mia-2020","anthoca01-nyk-2012","paulch01-lac-2014");
ids.push("foxde01-sac-2021","bookede01-pho-2020","nowitdi01-dal-2010","mitchdo01-cle-2023");
ids.push("wadedw01-mia-2019","tatumja01-bos-2020","embiijo01-phi-2019","stockjo01-uta-1998");
ids.push("malonka01-uta-1998","leonaka01-lac-2021","duranke01-pho-2023","jamesle01-mia-2013");
ids.push("ginobma01-sas-2006","georgpa01-lac-2024","piercpa01-bos-2013","allenra02-bos-2010");
ids.push("westbru01-okc-2012","pippesc01-chi-1996","gilgesh01-okc-2025","curryst01-gsw-2017");
ids.push("parketo01-sas-2014","youngtr01-atl-2021","mingya01-hou-2008","willizi01-nop-2023");
ids.push("lillada01-mil-2024","robinda01-sas-1995","rosede01-chi-2010","hardeja01-lac-2025");
ids.push("butleji01-mia-2020","ervinju01-phi-1980","malonmo01-phi-1985","roberos01-mil-1972");
ids.push("piercpa01-bos-2002","gilgesh01-okc-2024","nashst01-pho-2005","wembavi01-sas-2025");
ids.push("cartevi01-tor-2000","halibty01-ind-2025","anthoca01-nyk-2014","barklch01-pho-1994");
ids.push("gasolpa01-lal-2011","parketo01-sas-2011","ginobma01-sas-2012","leonaka01-lac-2020");
ids.push("malonka01-uta-1999","gervige01-sas-1979","pippesc01-chi-1992","stockjo01-uta-1992");
ids.push("westbru01-lac-2023","youngtr01-atl-2025","foxde01-sac-2025","allenra02-bos-2011");
ids.push("antetgi01-mil-2026","moranja01-mem-2026","mcgratr01-hou-2010","parketo01-sas-2015");
ids.push("ewingpa01-nyk-1990","millere01-ind-2000","hardaan01-orl-1995","hillgr01-det-2000","irvinky01-dal-2024","wallabe01-det-2003","billuch01-det-2006","brownja02-bos-2023");
ids.push("russebi01-bos-1961","bayloel01-lal-1962","gasolpa01-lal-2009","rodmade01-chi-1998","ballla01-cho-2022","howardw01-lal-2013","mitchdo01-cle-2025","brunsja01-nyk-2025");
ids.push("iversal01-phi-2006","edwaran01-min-2025","anthoca01-nyk-2011","barklch01-pho-1995");
ids.push("paulch01-gsw-2024","lillada01-mil-2025","robinda01-sas-1994","foxde01-sac-2020");
ids.push("rosede01-chi-2009","bookede01-pho-2024","mitchdo01-cle-2024","wadedw01-mia-2011");
ids.push("bayloel01-lal-1963","gervige01-sas-1978","olajuha01-hou-1990","moranja01-mem-2023");
ids.push("brunsja01-nyk-2023","hardeja01-lac-2024","tatumja01-bos-2025","butleji01-mia-2022");
ids.push("embiijo01-phi-2018","stockjo01-uta-1995","ervinju01-phi-1977","malonka01-uta-1995");
ids.push("leonaka01-lac-2024","garneke01-bos-2010","birdla01-bos-1987","doncilu01-dal-2022");
ids.push("johnsma02-lal-1988","ginobma01-sas-2008","malonmo01-phi-1984","jokicni01-den-2025");
ids.push("roberos01-mil-1974","ewingpa01-nyk-1993","gasolpa01-lal-2012","georgpa01-lac-2021");
ids.push("piercpa01-bos-2009","hardaan01-orl-1997","allenra02-bos-2009","millere01-ind-1998");
ids.push("pippesc01-chi-1997","gilgesh01-okc-2023","curryst01-gsw-2015","nashst01-pho-2007");
ids.push("parketo01-sas-2013","mcgratr01-hou-2005","youngtr01-atl-2020","halibty01-ind-2023");
ids.push("cartevi01-tor-2002","mingya01-hou-2005");
ids.push("nowitdi01-dal-2011-duo","duranke01-okc-2012-duo","garneke01-bos-2008-duo","jokicni01-den-2023-duo","iversal01-phi-2003","lillada01-mil-2024-v19","moranja01-mem-2022-v22","embiijo01-phi-2023-v23","ervinju01-phi-1982");
ids.push("malonka01-uta-1992","garneke01-bos-2009","malonmo01-phi-1986","roberos01-mil-1973","piercpa01-bos-2008-v08","mcgratr01-hou-2007","wembavi01-sas-2026","mingya01-hou-2006","edwaran01-min-2023");
ids.push("barklch01-pho-1996","lillada01-mil-2025-v26","robinda01-sas-1996","gervige01-sas-1981","irvinky01-dal-2025","doncilu01-dal-2023","georgpa01-lac-2020","westbru01-lac-2024","pippesc01-chi-1993");
ids.push("gilgesh01-okc-2020","duncati01-sas-2014-duo","wembavi01-sas-2024-v08","willizi01-nop-2024","bookede01-pho-2023","mitchdo01-cle-2026","howardw01-lal-2022","brunsja01-nyk-2026","tatumja01-bos-2018");
ids.push("stockjo01-uta-1994","ervinju01-phi-1979","malonka01-uta-1998-v11","leonaka01-lac-2023","garneke01-bos-2012","irvinky01-dal-2023","malonmo01-phi-1985-v17","roberos01-mil-1974-v21","ewingpa01-nyk-1992");
ids.push("gasolpa01-lal-2013","georgpa01-lac-2023","millere01-ind-1994","westbru01-lac-2023-v06");
ids.push("nashst01-pho-2010","wembavi01-sas-2025-v16","cartevi01-tor-1999","mingya01-hou-2008-duo");
ids.push("edwaran01-min-2021","barklch01-pho-1993-v06","lillada01-mil-2024-v22","robinda01-sas-1991");
ids.push("rosede01-chi-2012","howardw01-lal-2013-v12","gervige01-sas-1983","brunsja01-nyk-2024-v10");
ids.push("hardeja01-lac-2026","moranja01-mem-2021","butleji01-mia-2021","irvinky01-dal-2024-v22");
ids.push("ewingpa01-nyk-1995","piercpa01-bos-2006","hardaan01-orl-1994","allenra02-bos-2008-duo");
ids.push("millere01-ind-2001","westbru01-lac-2024-v15","pippesc01-chi-1998","gilgesh01-okc-2022");
ids.push("mcgratr01-hou-2006","youngtr01-atl-2024","halibty01-ind-2022","willizi01-nop-2025");
ids.push("stoudam01-pho-2005","mutomdi01-den-1995","wagnefr01-orl-2024","stojape01-sac-2004","adebaba01-mia-2023","adebaba01-mia-2020-v08","wallabe01-det-2004-base","wallabe01-det-2003-v11","anthoca01-nyk-2016");
ids.push("billuch01-det-2004-base","billuch01-det-2006-v06","holmgch01-okc-2024-v11","boshch01-mia-2013","paulch01-gsw-2024-v13","foxde01-sac-2023-v13","rodmade01-chi-1996-base","rodmade01-chi-1997","bookede01-pho-2021");
ids.push("mitchdo01-cle-2023-v26","hillgr01-det-1997-base","hillgr01-det-2000-v21","brownja02-bos-2024-base","brownja02-bos-2023-v18","butleji01-mia-2022-v19","stockjo01-uta-1997-v14","thompkl01-gsw-2019","ballla01-cho-2022-base");
ids.push("ballla01-cho-2023","ginobma01-sas-2011","banchpa01-orl-2024-v06","hardaan01-orl-1997-v25","allenra02-bos-2010-v13","parketo01-sas-2009","halibty01-ind-2023-v20","wembavi01-sas-2024-v12","willizi01-nop-2021-v19");
ids.push("wagnefr01-orl-2025","edwaran01-min-2022-v25","adebaba01-mia-2024-v16","wallabe01-det-2006","billuch01-det-2005","holmgch01-okc-2026","holmgch01-okc-2025","paulch01-gsw-2024-base","rodmade01-chi-1998-v24");
ids.push("rosede01-chi-2010-v24","howardw01-lal-2020-v06","hillgr01-det-1996","brunsja01-nyk-2023-v25","moranja01-mem-2023-v10","brownja02-bos-2022","thompkl01-gsw-2017-v16","irvinky01-dal-2025-v18","ballla01-cho-2025-v25");
ids.push("ginobma01-sas-2014","banchpa01-orl-2023","banchpa01-orl-2025","ewingpa01-nyk-1996","gasolpa01-lal-2009-v26","georgpa01-lac-2021-v20","piercpa01-bos-2005","millere01-ind-2000-v10","westbru01-lac-2024-v11");
ids.push("youngtr01-atl-2023","cartevi01-tor-2002-v08","jordade01-lac-2014","wagnefr01-orl-2023","wagnefr01-orl-2022","holidjr01-bos-2024","holmgch01-okc-2026-v26","foxde01-sac-2024","hardeja01-okc-2012-duo");
ids.push("kiddja01-dal-2011","butleji01-mia-2020-v15","thompkl01-gsw-2016","thompkl01-gsw-2018","ginobma01-sas-2007","banchpa01-orl-2026","hardaan01-orl-1996-v21","parketo01-sas-2012","halibty01-ind-2024-v16");
ids.push("willizi01-nop-2023-v15","greendr01-gsw-2017","wagnefr01-orl-2026","holidjr01-bos-2025","walkeke02-cho-2019","goberru01-min-2024","adebaba01-mia-2022","wallabe01-det-2005","billuch01-det-2007");
ids.push("rodmade01-chi-1996-v20","hillgr01-det-1998","brownja02-bos-2021","thompkl01-gsw-2015","ballla01-cho-2021","lopezbr01-mil-2023","greendr01-gsw-2016","holidjr01-bos-2024-base","holidjr01-bos-2025-v11");
ids.push("goberru01-min-2023","holmgch01-okc-2024-v22","paulch01-gsw-2024-v24","banchpa01-orl-2024-v19");
ids.push(...["reaveau01-lal-2025", "brandel01-lac-2006", "fraziwa01-nyk-1973", "boguemu01-chh-1994", "cheekma01-phi-1983", "fishede01-lal-2001", "bowenbr01-sas-2005", "barneha02-gsw-2015", "gayru01-mem-2011"]);
ids.push("armstda01-orl-1999","collida01-ind-2018","dudleja01-pho-2012","anderke01-njn-1994");
ids.push("aldrila01-por-2014","boozeca01-uta-2008","fryech01-cle-2016","anderry01-orl-2012");
ids.push(...["ezelife01-gsw-2015", "clarkia01-gsw-2017", "belljo01-gsw-2018", "beaslmi01-min-2011", "cookqu01-lal-2020", "daughbr01-cle-1992", "bassbr01-bos-2012", "barrybr01-sas-2005", "breweco01-min-2014"]);
ids.push(...["arenagi01-was-2006", "farieke01-den-2014", "caldwke01-den-2023", "barnesc01-tor-2022"]);
ids.push(...["diawbo01-sas-2014", "bealbr01-was-2021", "gallida01-lac-2019", "couside01-sac-2016", "chrisdo01-sac-2003", "bartowi01-den-2018", "allengr01-pho-2024", "burksal01-uta-2014", "crabbal01-por-2017"]);
ids.push(...["beaslma01-mil-2024", "belinma01-sas-2014", "aguirma01-dal-1984", "eatonma01-uta-1985", "feltora01-nyk-2013", "drumman01-det-2016", "dosunay01-chi-2022", "aytonde01-pho-2021", "banede01-mem-2023"]);
ids.push(...["bledser01-mil-2019", "crawfja01-lac-2014", "gasolma01-mem-2013", "bridgmi01-pho-2022", "blaylmo01-atl-1997", "anderni01-orl-1995", "alstora01-hou-2008", "chambto01-pho-1990", "divacvl01-sac-2001"]);
ids.push(...["collija04-njn-2003", "bayleje01-mil-2016", "buechju01-chi-1998", "azubuke01-gsw-2009", "clarkke01-tor-2002", "bryanth01-was-2020", "ferreyo01-dal-2018", "colliza01-sas-2023", "daniean01-sas-1999"]);
ids.push(...["edwarja01-det-1990", "doolike01-njn-2009", "birchkh01-orl-2019", "blounma01-bos-2004", "beaubro01-dal-2011", "curryse01-phi-2021", "abdursh01-atl-2002", "bradlsh01-dal-2001", "claxtsp01-sas-2003"]);
ids.push(...["evansma01-atl-2009", "bowenry01-hou-2005", "coffeam01-lac-2022", "cardibr01-dal-2011", "boothca01-dal-2001", "cookda02-mia-2009", "campbel01-det-2004", "campafa01-den-2021", "anthogr01-por-1999"]);
ids.push(...["chrisma01-gsw-2020", "augmost01-atl-1995", "brandte01-cle-1996", "antetth01-mil-2021", "besttr01-ind-2000", "baynear01-sas-2014", "forbebr01-mil-2021", "davisda01-ind-2000", "finnedo01-dal-2022"]);
ids.push(...["brownde02-sas-2005", "dedmode01-atl-2018", "curryed01-nyk-2007", "catoke01-hou-2003", "dunnkr01-chi-2018", "fultzma01-orl-2023", "bridgmi02-cho-2022", "browntr01-lal-2023", "chandwi01-den-2017"]);
ids.push(...["ellisla01-den-1994", "aminual01-por-2019", "ewingda01-lac-2006", "diopde01-dal-2006", "davisde01-mem-2017", "bryanel01-mil-2021", "evansje01-uta-2012", "carteje01-mil-2023", "boonejo01-njn-2008"]);
ids.push(...["caldejo01-tor-2009", "augusdj01-cha-2011", "boykiea01-den-2006", "garcifr01-sac-2009", "arthuda01-mem-2011", "acyqu01-nyk-2015", "diallha01-det-2022", "edwarke02-brk-2022", "deckga01-okc-2021"]);
ids.push(...["dragigo01-mia-2018", "ellinwa01-mia-2018", "bynumwi01-det-2010", "fallta01-bos-2021", "fraziti01-nop-2017", "dorsety01-atl-2018", "garubus01-hou-2023", "arroyca01-orl-2007", "adamsjo01-mem-2015"]);
ids.push(...["bassech01-sas-2023", "burtode02-okc-2019", "adamsja01-atl-2019", "ennisty01-lal-2018", "boldejo01-phi-2019", "anderja01-phi-2014", "brookma01-njn-2012", "forbega01-den-2011", "garredi02-uta-2014"]);
ids.push(...["bantoda01-tor-2022", "alvarjo01-nop-2022", "chrisjo01-hou-2022", "bouknja01-cho-2022", "bendedr01-pho-2018", "feliccr01-chi-2017", "edwarca01-bos-2020", "evansja02-gsw-2019", "allenka01-nyk-2019"]);
ids.push(...["cartewe01-orl-2022", "forretr01-uta-2022", "brownst02-mil-2019", "blackta01-lal-2017", "blossja01-cle-2019", "cheatzy01-nop-2020", "doylemi01-brk-2018", "clevean01-dal-2020", "brownja01-lal-2015"]);
ids.push(...["chiozch01-gsw-2022", "dotsode01-chi-2021", "cacokde01-lal-2021", "birdja01-bos-2018", "cookech01-nop-2018", "blevike01-por-2022", "ebankde01-lal-2012", "frazime01-orl-2020", "frazimi01-hou-2020"]);
ids.push(...["cooleja01-sac-2018", "brownde04-cha-2012", "anderda03-hou-2010", "costema01-sas-2018"]);
ids.push(...["colsobo01-mil-2019", "alexaky01-mia-2020", "brimaam01-ind-2021", "dejeabr01-nop-2016"]);
ids.push(...["arizipa01-phw-1962", "cowenda01-bos-1973", "debusda01-nyk-1973", "bellawa01-atl-1971"]);
ids.push(...["chanedo01-bos-1974", "boerwto01-chi-1971", "adamsal01-pho-1977", "barnedi01-nyk-1970"]);
ids.push(...["embrywa01-cin-1963", "boozebo01-chi-1968", "chambje01-lal-1967", "clarkca01-bos-1984"]);
ids.push(...["brownde01-bos-1991", "erickke01-lal-1972", "costela01-phi-1967", "gbinimi01-det-2017", "bonharo01-bos-1965", "carrml01-bos-1981", "barroda01-sea-1991", "bradlch01-bos-1983", "buntibi01-det-1966"]);
if(new Set(ids).size!==cards.length || cards.some(v=>!ids.includes(v.imageId))) throw Error("Check atlas IDs");
for(const [n,file,start,count=n*n] of [[4,16,0],[2,4,16],[4,"next",20],[4,"history",36],[4,"classics",52],[4,"lead",68],[2,"goat",84],[4,"ha",88],[4,"hb",104],[2,"hc",120],[2,"hd",124],[2,"he",128],[2,"hf",132],[4,"hg",136,12],[4,"la",148],[4,"lb",164],[4,"lc",180],[2,"ld",196],[2,"le",200],[2,"lf",204],[2,"lg",208],[2,"lh",212],[2,"li",216],[2,"lj",220],[2,"lk",224],[2,"ll",228],[2,"lm",232],[2,"ln",236],[2,"lo",240],[2,"lp",244],[2,"lq",248],[2,"lr",252],[2,"ls",256],[2,"lt",260],[2,"lu",264],[2,"lv",268],[2,"lw",272],[2,"batch326-00",276,4],[2,"batch326-01",280,4],[2,"batch326-02",284,4],[2,"batch326-03",288,4],[2,"batch326-04",292,4],[2,"batch326-05",296,4],[2,"batch326-06",300,4],[2,"batch326-07",304,4],[2,"batch326-08",308,4],[2,"batch326-09",312,4],[2,"batch326-10",316,4],[2,"batch326-11",320,4],[2,"batch326-12",324,2],[3,"batch403-00",326],[3,"batch403-01",335],[3,"batch403-02",344],[3,"batch403-03",353],[3,"batch403-04",362],[2,"batch403-05",371],[2,"batch403-06",375],[2,"batch403-07",379],[2,"batch403-08",383],[2,"batch403-09",387],[2,"batch403-10",391],[2,"batch403-11",395],[2,"batch403-12",399],[3,"batch506-00",403],[3,"batch506-01",412],[3,"batch506-02",421],[3,"batch506-03",430],[3,"batch506-04",439],[3,"batch506-05",448],[3,"batch506-06",457],[3,"batch506-07",466],[3,"batch506-08",475],[3,"batch506-09",484],[3,"batch506-10",493],[2,"batch506-11",502],[3,"batch515",506],[2,"batch519",515],[2,"batch523",519],[3,"batch532",523],[2,"batch536",532],[3,"batch545",536],[3,"batch554",545],[3,"batch563",554],[3,"batch572",563],[3,"batch581",572],[3,"batch590",581],[3,"batch599",590],[3,"batch608",599],[3,"batch617",608],[3,"batch626",617],[3,"batch635",626],[3,"batch644",635],[3,"batch653",644],[3,"batch662",653],[3,"batch671",662],[2,"batch675",671],[2,"batch679",675],[2,"batch683",679],[2,"batch687",683],[2,"batch691",687],[3,"batch700",691]]){
  const src=PNG.sync.read(fs.readFileSync(__dirname+'/atlas/'+file+'.png'));
  const size=src.width/n, scale=(size-(start>=88?14:6))/174;
  for(let i=0;i<count;i++){
    const card=new PNG({width:160,height:174});
    const cx=(i%n+.5)*size, cy=(Math.floor(i/n)+.5)*src.height/n;
    for(let y=0;y<174;y++)for(let x=0;x<160;x++){
      const sy=Math.floor(cy+(y-86.5)*scale), sx=Math.floor(cx+(x-79.5)*scale);
      const offset=(sy*src.width+sx)*4;
      src.data.copy(card.data,(y*160+x)*4,offset,offset+4);
    }
    fs.writeFileSync('images/pixel/'+ids[start+i]+'.png',PNG.sync.write(card));
  }
}
