// Pack static AI illustrated portrait sheets. Omit grid seams, center crop to card ratio.
const fs=require('node:fs'), {PNG}=require('pngjs');
const ids=`bryanko01-lal-2000 bryanko01-lal-2009 curryst01-gsw-2016 curryst01-gsw-2022
duranke01-gsw-2017 duranke01-okc-2014 iversal01-den-2008 iversal01-phi-2001
jamesle01-cle-2009 jamesle01-lal-2020 jordami01-chi-1988 jordami01-chi-1996
mcgratr01-hou-2008 mcgratr01-orl-2003 onealsh01-lal-2001 onealsh01-orl-1995
rosede01-chi-2011 rosede01-nyk-2021 wadedw01-mia-2006 wadedw01-mia-2013`.split(/\s+/);
for(const n of [4,2]){
  const src=PNG.sync.read(fs.readFileSync(__dirname+'/atlas/'+n*n+'.png'));
  const size=src.width/n, scale=(size-6)/174;
  for(let i=0;i<n*n;i++){
    const card=new PNG({width:160,height:174});
    const cx=(i%n+.5)*size, cy=(Math.floor(i/n)+.5)*size;
    for(let y=0;y<174;y++)for(let x=0;x<160;x++){
      const sy=Math.floor(cy+(y-86.5)*scale), sx=Math.floor(cx+(x-79.5)*scale);
      const offset=(sy*src.width+sx)*4;
      src.data.copy(card.data,(y*160+x)*4,offset,offset+4);
    }
    fs.writeFileSync('images/pixel/'+ids[(n===4?0:16)+i]+'.png',PNG.sync.write(card));
  }
}
