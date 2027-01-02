// cuts and word cues in voice seconds (word times from the voice tool); gap = silence added before a scene
const T={trk:{cut:[0,3.44,5.74,10.14,13.26,16.96],gap:[0,.12,.2,.35,.3,.45],end:21.95,hold:1.9,
 cues:[[.06,1.34,2.32],[3.52,4.88,5.2],[5.84,6.40,7.24,8.04,8.72,9.20],[10.24,10.80,11.84,12.40],[13.36,14.56,15.44],[17.04,19.52,20.44]]}};
if(typeof module!='undefined'){for(const c of Object.values(T))fix(c);module.exports=T;if(require.main===module)console.log(JSON.stringify(T))}else for(const c of Object.values(T))fix(c);
function fix(c){let a=0;c.off=c.gap.map(g=>a+=g);c.start=c.cut.map((v,i)=>i?Math.round((v+c.off[i]-.02)*30)/30:0);c.at=c.cues.map((q,i)=>q.map(v=>v+c.off[i]));c.D=Math.round((c.end+a+c.hold)*30)/30}
