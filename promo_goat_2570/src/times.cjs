// cut points and word cues, measured on the voice file (seconds). gap = silence added before each scene so numbers can hold.
// cue(v) maps voice time to clip time.
const T={
mux:{cut:[0,2.70,6.32,8.36,10.60,14.10],gap:[0,.1,.1,.85,.6,.4],end:16.48,hold:1.7,cues:[[.0,1.62],[2.80,3.32,4.72],[6.40,6.68,7.92],[8.40,9.24],[10.64,11.20,11.68,12.32,13.28],[14.16,15.08]]},
spc:{cut:[0,3.62,5.74,7.54,11.80],gap:[0,.1,.2,.95,.5],end:14.08,hold:1.9,cues:[[.0,2.16,3.04],[3.68,4.16,4.76],[5.76,6.28,7.04],[7.60,7.84,8.80,9.72,10.56],[11.84,12.72]]},
cab4:{cut:[0,2.76,6.42,7.80,9.16,10.74,12.0],gap:[0,.1,.2,.25,.25,.25,.7],end:15.28,hold:1.5,cues:[[.0,1.20],[3.56,4.04,4.56],[6.48,7.12],[7.84,8.48],[9.20,10.08],[10.80,11.44],[12.08,12.96,13.92]]},
nlr:{cut:[0,3.18,6.34,8.98,10.90,13.58],gap:[0,.1,.15,.95,.25,.5],end:16.08,hold:1.7,cues:[[.0,1.76],[3.28,4.64,5.28],[6.40,7.60,8.48],[9.04,9.76],[10.96,11.92],[13.60,14.56]]}};
const X=3.84;                                                                  // length of vo/intro.mp3, played before each clip's own voice
for(const c of Object.values(T)){c.cut=[0,...c.cut.map(v=>v+X)];c.gap=[0,.06,...c.gap.slice(1)];c.end+=X;c.cues=[[.16,1.32,2.24],...c.cues.map(q=>q.map(v=>v+X))];
 let a=0;c.off=c.gap.map(g=>a+=g);
 c.start=c.cut.map((v,i)=>i?Math.round((v+c.off[i]-.08)*30)/30:0);            // picture cuts just before the word
 c.at=c.cues.map((q,i)=>q.map(v=>v+c.off[i]));c.D=Math.round((c.end+a+c.hold)*30)/30}
if(typeof module!='undefined'){module.exports=T;if(require.main===module)console.log(JSON.stringify(T))}
