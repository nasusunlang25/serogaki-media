// 全コマを並列で描いて mp4 にする: node render.cjs frames.json out.mp4
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),os=require('os'),{spawnSync}=require('child_process');
(async()=>{const srv=http.createServer((q,r)=>{try{const f=fs.readFileSync(path.join(__dirname,decodeURI(q.url.split('?')[0])));r.writeHead(200,{'content-type':q.url.endsWith('html')?'text/html':'application/octet-stream'});r.end(f)}catch{r.writeHead(404);r.end()}}).listen(0);
const fr=JSON.parse(fs.readFileSync(process.argv[2])),dir=path.join(__dirname,'work/fr');fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});let i=0,t0=Date.now();
await Promise.all([...Array(Math.max(1,os.cpus().length))].map(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto(`http://localhost:${srv.address().port}/index.html`);await p.waitForFunction('window.ready||window.err',null,{timeout:90000});const er=await p.evaluate('window.err');if(er)throw Error(er);
while(i<fr.length){const n=i++;const u=await p.evaluate(s=>{draw(s);return out.toDataURL('image/jpeg',.95)},fr[n]);fs.writeFileSync(`${dir}/${String(n).padStart(5,'0')}.jpg`,Buffer.from(u.split(',')[1],'base64'));if(n%60==0)console.log(n,'/',fr.length,Math.round((Date.now()-t0)/1000)+'s')}
await b.close()}));srv.close();
const r=spawnSync('ffmpeg',['-y','-loglevel','error','-framerate','30','-i',`${dir}/%05d.jpg`,'-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',process.argv[3]],{stdio:'inherit'});process.exit(r.status)})().catch(e=>{console.error(e);process.exit(1)})
