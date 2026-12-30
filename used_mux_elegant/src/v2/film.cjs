// node film.cjs <k> <n> frames for part k of n, piped to ffmpeg | node film.cjs still t1,t2.. [w]
const {chromium}=require("playwright");const {spawn}=require('child_process');const fs=require('fs');
(async()=>{const [k,n]=process.argv.slice(2);const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error('ERR',e.message);process.exit(1)});
await p.goto('file://'+__dirname+'/film.html');await p.evaluate(()=>Promise.all([document.fonts.load('900 20px K'),document.fonts.load('700 20px K'),document.fonts.ready,...[...document.images].filter(i=>i.src).map(i=>i.decode())]));
if(k==='still'){fs.mkdirSync('stl',{recursive:true});for(const t of n.split(',')){await p.evaluate(t=>seek(t),+t);await p.screenshot({path:`stl/${t}.jpg`,quality:90})}}
else{const N=1005,a=Math.floor(k*N/n),z=Math.floor((+k+1)*N/n);const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-vf','scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',`film_${k}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=a;i<z;i++){await p.evaluate(t=>seek(t),i/30);const s=await p.screenshot({type:'jpeg',quality:95});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close()})()
