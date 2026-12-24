# tracked positions from cam.py -> js for the overlay page
python3 - <<'P'
import json,os;W=os.environ['WORK'];r=lambda i:open(f'{W}/drv/o{i}.json').read()
open('glass.js','w').write('const GL='+r(0)+';');open('anch.js','w').write('const AN=['+','.join(['0']+[r(i) for i in(1,2,3,4)])+'];')
P
