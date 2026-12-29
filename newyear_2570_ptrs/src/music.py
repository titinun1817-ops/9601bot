# original cue, D major: piano + strings, resolves on the end card (14.3s). usage: music.py out.mid
import mido,sys
m=mido.MidiFile(ticks_per_beat=480);BAR=2.86;tk=lambda s:round(s*960);ev=[]
def n(ch,p,t,d,v):ev.extend([(tk(t),1,mido.Message('note_on',channel=ch,note=p,velocity=v)),(tk(t+d),0,mido.Message('note_off',channel=ch,note=p))])
for ch,pg,rv in((0,0,70),(1,48,90),(2,46,90),(3,9,100)):ev+= [(0,0,mido.Message('program_change',channel=ch,program=pg)),(0,0,mido.Message('control_change',channel=ch,control=91,value=rv))]
ch=[(38,[62,66,69]),(35,[59,62,66]),(43,[59,62,67]),(40,[59,64,67]),(45,[57,61,64])];mel=[78,74,71,79,76]
for i,(b,c) in enumerate(ch):
  t=i*BAR;n(0,b,t,BAR,52)
  for j,p in enumerate([c[0],c[1],c[2],c[1]+12,c[2],c[1],c[2],c[0]+12]):n(0,p,t+j*BAR/8,BAR/4,44+(j==0)*6)
  for p in[b+12]+c:n(1,p,t,BAR+.1,42)
  n(0,mel[i],t+BAR/2,BAR/2,50)
t=5*BAR
for p in(38,50,57,62,66,69):n(1,p,t,3.6,54);n(0,p,t,3.8,58)
for j,p in enumerate((62,66,69,74,78,81,86)):n(2,p,t+j*.09,2.5,62)
for j,p in enumerate((86,90,93)):n(3,p,t+.7+j*.22,1.5,46)
tr=mido.MidiTrack();m.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=500000));l=0
for a,_,g in sorted(ev,key=lambda e:e[:2]):tr.append(g.copy(time=a-l));l=a
m.save(sys.argv[1])
