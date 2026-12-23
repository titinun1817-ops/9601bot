import json,numpy as np
from scipy.interpolate import PchipInterpolator as PI
S='/tmp/claude-0/s/116196149655/scratchpad/'
D={1:([168,117,93,102,125,152,162,159,152,147,140,137],[92,88,88,86,83,80,83,85,86,89,91,95],0,0),
3:([185,150,145,149,156,166,142,125,105,105,111,122],[93,87,94,99,99,100,94,91,90,88,88,92],0,-4),
4:([132,165,162,163,158,153,145,134,123,113,105,97],[143,148,148,158,162,165,157,160,162,163,165,168],48,-46)}
for s,(X,Y,ox,oy) in D.items():
    A=np.array(json.load(open(f'{S}drv/an{s}r.json')));n=len(A);k=[int(q*(n-2)/11) for q in range(12)];i=np.arange(n)
    A[:,0]+=PI(k,(np.array(X)+ox-162.5)/1.25,extrapolate=True)(i);A[:,1]+=PI(k,(np.array(Y)+oy-87.5)/1.25,extrapolate=True)(i)
    json.dump(A.round(2).tolist(),open(f'{S}drv/an{s}.json','w'))
open(S+'gfx/anch.js','w').write('const AN=[0,'+','.join(open(f'{S}drv/an{i}.json').read() for i in(1,2,3,4))+'];')
