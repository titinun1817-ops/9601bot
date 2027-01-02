# build an ONNX graph for realesr-general-x4v3 (SRVGG compact) straight from the .pth, no torch; unpickler only allows tensor plumbing
import zipfile,pickle,numpy as np,onnx,collections
from onnx import helper as H,numpy_helper as N,TensorProto as T
z=zipfile.ZipFile('../mdl/x4v3.pth');root=[n for n in z.namelist() if n.endswith('data.pkl')][0][:-8]
DT={'FloatStorage':np.float32,'HalfStorage':np.float16}
class S:
    def __init__(s,n):s.n=n
def rebuild(st,off,size,stride,*a):
    d=np.frombuffer(z.read(root+'data/'+st[1]),st[0]);return np.lib.stride_tricks.as_strided(d[off:],size,[x*d.itemsize for x in stride]).astype(np.float32).copy()
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if n in DT:return S(n)
        if n=='_rebuild_tensor_v2':return rebuild
        if n=='OrderedDict':return collections.OrderedDict
        raise ValueError(m+n)
    def persistent_load(s,p):return (DT[p[1].n],p[2])
d=U(z.open(root+'data.pkl')).load();d=d.get('params',d.get('params_ema',d))
ks=sorted({int(k.split('.')[1]) for k in d});nodes=[];ini=[];cur='x'
for k in ks:
    w=d[f'body.{k}.weight'];o=f'h{k}'
    if w.ndim==4:
        ini+=[N.from_array(w,f'w{k}'),N.from_array(d[f'body.{k}.bias'],f'b{k}')];nodes.append(H.make_node('Conv',[cur,f'w{k}',f'b{k}'],[o],pads=[1]*4))
    else:ini.append(N.from_array(w.reshape(-1,1,1),f'w{k}'));nodes.append(H.make_node('PRelu',[cur,f'w{k}'],[o]))
    cur=o
ini.append(N.from_array(np.array([1,1,4,4],np.float32),'sc'))
nodes+=[H.make_node('DepthToSpace',[cur],['ps'],blocksize=4,mode='CRD'),H.make_node('Resize',['x','','sc'],['up'],mode='nearest',nearest_mode='floor',coordinate_transformation_mode='asymmetric'),H.make_node('Add',['ps','up'],['y'])]
g=H.make_graph(nodes,'g',[H.make_tensor_value_info('x',T.FLOAT,[1,3,None,None])],[H.make_tensor_value_info('y',T.FLOAT,[1,3,None,None])],ini)
m=H.make_model(g,opset_imports=[H.make_opsetid('',17)]);m.ir_version=9;onnx.save(m,'../mdl/x4v3.onnx')
