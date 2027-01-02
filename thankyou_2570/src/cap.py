import json;from edl import *
json.dump([c[3] for c in C],open(W+'/caps.json','w'))
