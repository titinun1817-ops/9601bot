import json,os
S=int(os.environ.get('S','1'))
CT={1:(.09,1.36,2.12,3.57),2:(.08,1.50,2.42,3.94),3:(.08,1.35,2.27,3.80),4:(.08,1.16,2.08,3.59)}[S]
# voice edit: (name, file, src start, src end); everything is sped up 1.1x. E maps a word's source time to clip time.
SP=1.1;SEG=[('h1','vo',.05,2.56),('h2','vo',2.66,5.02),('mu','vo',5.38,7.24),('reg','vo',9.14,11.22),('fee','vo',11.24,13.0),('int','vo',13.96,15.24),('rh','rh',.12,2.76),('pr','vo',15.30,18.54),('fi','vo',18.56,22.30),('mo','vo',22.36,24.46),('fr','vo',24.48,27.74),('sv','vo',28.06,30.36),('ct','v%d'%S,CT[0],CT[1]),('ct2','v%d'%S,CT[2],CT[3])]
T={};t=.08
for n,f,a,z in SEG:T[n]=t;t+=(z-a)/SP
VEND=t;END=29.8
A={n:a for n,f,a,z in SEG}
def E(n,s):return round(T[n]+(s-A[n])/SP,3)
EV=dict(circ=E('h1',1.40),h2=T['h2'],yet=E('h2',3.76),mu=T['mu'],ili=E('mu',5.95),red=E('mu',6.64),reg=T['reg'],name=E('reg',10.48),fee=T['fee'],we=E('fee',12.28),int=T['int'],int2=E('int',14.56),rh=T['rh'],dont=E('rh',.72),look=E('rh',1.68),pr=T['pr'],p1=E('pr',16.2),p2=E('pr',16.72),p3=E('pr',17.52),pb=E('pr',18.24),fi=T['fi'],pay=E('fi',19.6),n84=E('fi',21.4),mo=T['mo'],mo2=E('mo',23.36),fr=T['fr'],f1=E('fr',24.72),f2=E('fr',25.32),f3=E('fr',26.28),f4=E('fr',27.12),sv=T['sv'],sv2=E('sv',29.16),ct=T['ct'],brand=T['ct2'],END=END)
EV={k:round(v,3) for k,v in EV.items()}
if __name__=='__main__':open('tl%d.js'%S,'w').write('const V='+json.dumps(EV));print(VEND,EV)
