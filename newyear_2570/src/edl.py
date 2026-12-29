"""Edit list. Times in cues are SOURCE seconds. W=(text,time). kinds: lead key box big sub"""
import json,os
S=[
dict(src='9380',a=1.50,b=4.93,z=[1.75,1.95],plate=(355,1180,112,72),fx=[('confetti',2.55)],cues=[
  dict(t=1.60,e=2.42,l=[('lead',[('ปีเก่า',1.62),('ผ่านไป~',2.0)])]),
  dict(t=2.42,e=3.78,l=[('big',[('ปีใหม่',2.42),('มาแล้ว!',2.95)])]),
  dict(t=3.78,e=9,l=[('num',[('2570',3.80)]),('box',[('นี้!',4.45)])])]),
dict(src='9377',a=1.28,b=3.90,z=[1.02,1.08],cues=[
  dict(t=1.3,e=2.02,l=[('lead',[('ส่งท้าย',1.32)]),('key',[('ปี๋เก่า',1.66)])]),
  dict(t=2.02,e=9,l=[('key',[('ต้อนฮับ',2.04)]),('big',[('ปี๋ 70',2.72)]),('box',[('เน้อ~',3.42)])])]),
dict(src='9361',a=1.36,b=6.02,z=[1.3,1.42],fx=[('hearts',3.75),('car',4.85)],cues=[
  dict(t=1.4,e=4.28,l=[('lead',[('ปีใหม่นี้',1.45),('ขอให้ลูกค้า',2.05)]),('key',[('เต็มไปด้วย',2.88)]),('big',[('ความสุข',3.38)])]),
  dict(t=4.4,e=9,l=[('lead',[('แล้วก็',4.55)]),('key',[('เดินทาง',4.85),('ปลอดภัย',5.25)]),('box',[('นะคะ',5.68)])])]),
dict(src='9387',a=4.60,b=9.86,z=[1.02,1.05],punch=7.60,pk=.36,fx=[('stars',8.55)],cues=[
  dict(t=4.6,e=7.55,l=[('lead',[('ขอให้ลูกค้าทุกท่าน',4.66),('พบเจอแต่',6.2)]),('big',[('ความสุข',6.9)])]),
  dict(t=7.6,e=9.9,l=[('lead',[('แล้วก็',7.64),('ประสบ',7.92)]),('big',[('ความสำเร็จ',8.26)]),('box',[('ในทุก ๆ ด้านนะคะ',8.92)])])]),
dict(src='9377',a=3.98,b=6.60,z=[1.12,1.18],fx=[('stars',5.4)],cues=[
  dict(t=4,e=9,l=[('lead',[('คิดสิ่งใด',4.05)]),('key',[('ก็ขอให้',4.6)]),('big',[('สมปรารถนา',5.36)])])]),
dict(src='9377',a=6.88,b=8.52,z=[1.36,1.40],cut=1,cues=[
  dict(t=6.9,e=9,l=[('lead',[('สุขภาพร่างกาย',6.96)]),('big',[('แข็งแฮง!',7.8)])])]),
dict(src='9377',a=8.92,b=11.66,z=[1.08,1.2],cut=1,fx=[('coins',9.3)],cues=[
  dict(t=8.95,e=9.98,l=[('lead',[('เงินทอง',8.96)]),('big',[('ไหลมาเทมา',9.4)])]),
  dict(t=9.98,e=19,l=[('big',[('ตึงปี๋',10.0),('ตึงจ้าด',10.46)]),('box',[('เน้อ~',10.9)]),('sub',[('(ทั้งปีทั้งชาติเลยนะ)',11.0)])])]),
dict(src='9380',a=6.94,b=8.62,z=[1.7,1.7],snap=[7.42,7.84,8.26],plate=(365,1228,122,86),cues=[
  dict(t=6.95,e=9.8,l=[('lead',[('ขอให้',6.98)]),('st1',[('เฮง เฮง',7.42)]),('st2',[('รวย รวย',7.84)]),('st3',[('ปัง ปัง!',8.26)])])]),
dict(src='9380',a=8.62,b=11.95,z=[1.95,2.05],cut=1,fx=[('car',9.6)],cues=[
  dict(t=8.62,e=10.1,l=[('key',[('ทุกเรื่องราว',8.66)]),('lead',[('เดินทางไปไหน',9.5)])]),
  dict(t=10.1,e=19,l=[('lead',[('ก็ขอให้',10.14)]),('big',[('ขับขี่ปลอดภัย',10.66)]),('box',[('นะคะ',11.36)])])]),
dict(src='9387',a=10.86,b=17.14,z=[1.04,1.04],snap=[11.2,11.96],punch=12.42,pk=.24,fx=[('coins',11.6)],cues=[
  dict(t=10.88,e=12.36,l=[('st1',[('งานปัง!',10.9)]),('st2',[('เงินปัง!',11.6)])]),
  dict(t=12.4,e=14.9,l=[('lead',[('แล้วก็การใช้ชีวิต',12.46)]),('wave',[('ราบรื่น',14.28)])]),
  dict(t=14.9,e=19,l=[('wave',[('ราบรื่นนน',14.92)]),('lead',[('จนถึง',15.38),('สิ้นปี 27',15.76)]),('box',[('เลยนะคะ',16.62)])])]),
dict(src='9380',a=15.55,b=19.98,z=[1.62,1.95],fx=[('hearts',15.9)],cues=[
  dict(t=15.6,e=17.48,l=[('lead',[('พี่เอ๋',15.62),('ขอ',15.86)]),('big',[('ขอบพระคุณ',15.95)]),('key',[('ลูกค้าทุกท่าน',16.5)])]),
  dict(t=17.48,e=29,l=[('lead',[('ที่ให้',17.5)]),('big',[('ความไว้วางใจ',17.78)]),('key',[('ด้วยดีตลอดมา',18.96)]),('box',[('นะคะ',19.66)])])]),
dict(src='9380',a=20.38,b=22.10,z=[2.0,2.08],cut=1,cues=[
  dict(t=20.4,e=29,l=[('lead',[('แล้วมีโอกาส',20.45)]),('big',[('มาเจอกันใหม่',21.08)]),('box',[('นะคะ',21.9)])])]),
dict(src='9387',a=17.68,b=20.95,z=[1.4,1.62],fx=[('confetti',18.3)],cues=[
  dict(t=17.7,e=29,l=[('lead',[('แล้วก็',17.74)]),('big',[('สุขสันต์',18.24)]),('key',[('วันปีใหม่ค่า~',19.36)])])]),
dict(src='9380',a=22.12,b=25.62,z=[1.9,1.6],punch=23.9,cues=[
  dict(t=22.14,e=23.84,l=[('box',[('เซลส์เอ๋',22.2)]),('logo',[('used',22.8)])]),
  dict(t=23.9,e=29,l=[('key',[('สวัสดีปีใหม่ค่ะ',23.95)])])]),
]
END=3.4;t=0
if os.environ.get('VAR')=='short': # 25 s cut-down of the same material
    def c(i,b=None,**k):
        s=dict(S[i],**k);s['b']=b or s['b'];return s
    S=[c(0),c(1),c(2,4.62,fx=[('hearts',3.4)],cues=S[2]['cues'][:1]),c(6,cut=0),c(7),c(9,12.40,cues=S[9]['cues'][:1],punch=0),
       c(10,17.43,z=[1.8,1.95],cues=S[10]['cues'][:1]),c(12),
       dict(src='9380',a=24.08,b=25.66,z=[1.75,1.85],cues=[dict(t=24.1,e=29,l=[('big',[('สวัสดีปีใหม่',24.12)]),('box',[('ค่ะ~',24.8)])])])]
    END=25-sum(round((s['b']-s['a'])*30) for s in S)/30
V=os.environ.get('VAR','')
TT=V[4:]=='k'  # en35k = en35t with logo and captions inside TikTok's safe zone
if TT:V=V[:4]+'t'
THX=V[4:]=='t'  # en35t = en35n closing with his Thai thank-you
NOSUB=V[4:] in('n','t')  # en35n = en35h without the translation subtitles
if NOSUB:V=V[:4]+'h'
if V[:2] in('en','th'): # 25 s with Boss Max, English-led / Thai-led
    EN=V[:2]=='en';ADD=0
    def c(i,b=None,tr=None,**k):
        s=dict(S[i],**k);s['b']=b or s['b']
        if EN and tr: s['cues']=[dict(q,l=[x for x in q['l'] if x[0]!='sub']) for q in s['cues']];s['cues'].append(dict(t=s['a'],e=99,tr=1,l=[('tr',[(tr,s['a']+.25)])]))
        return s
    T=lambda a,e,x,n=None:dict(t=a,e=e,tr=1,l=([('name',[(n,a+.2)])] if n else [])+([('tr',[(x,a+.15)])] if x else []))
    hook=c(0,tr='The new year is here!',a=2.37,cues=S[0]['cues'][1:]);NM='บอสแม็ก' if not EN else 'Boss Max · บอสแม็ก'
    money=c(6,cut=0,tr='Money flowing in, all year long!')
    E=lambda i,a,n,tr=None,**k:c(i,a+n/30,tr=tr,a=a,**k)
    eq=dict(ae=[E(0,2.37,76,'The new year is here!',mute=.17,cues=S[0]['cues'][1:]),E(7,6.467,64,'Be lucky, be rich, be awesome!',cut=0,mute=.13)],
      k=[E(5,6.88,55,'Stay strong and healthy!',cut=0,z=[1.02,1.08]),E(6,8.86,85,'Money flowing in, all year long!',z=[1.28,1.36])],
      p=[E(9,10.86,46,'Great work, great money!',cues=S[9]['cues'][:1],punch=0),E(12,17.80,94,'Happy New Year!',cut=1)],
      n=[E(2,1.42,140)])
    if EN:eq['n'][0]['cues']=eq['n'][0]['cues']+[T(1.42,4.4,'May our customers be full of happiness'),T(4.4,99,'and travel safely!')]
    wish5=c(3);
    if EN:wish5['cues']=wish5['cues']+[T(4.6,7.55,'May all our customers find only happiness'),T(7.6,99,'and success in everything you do!')]
    thx=[dict(src='9418',a=6.42,b=7.93,z=[1.14,1.24],fx=[('hearts',6.6)],cues=[dict(t=6.42,e=99,l=[('big',[('ขอขอบคุณ',6.5)]),('key',[('ลูกค้าทุกท่าน',7.0)])])]),
      dict(src='9418',a=8.03,b=11.43,z=[1.34,1.42],cut=1,cues=[dict(t=8.03,e=99,l=[('lead',[('ที่',8.08),('ไว้วางใจ',8.2)]),('key',[('และสนับสนุนเรา',8.8)]),('box',[('ตลอดปีที่ผ่านมา',9.9)])])])]
    good=[
      dict(src='9425',a=1.72,b=3.56,z=[1.12,1.16],cues=[dict(t=1.72,e=99,l=[('lead',[('ขอให้',1.78),('ทุกคน',2.04)]),('key',[('สุขภาพ',2.4)]),('big',[('แข็งแรง',3.0)])])]),
      dict(src='9425',a=3.78,b=5.68,z=[1.34,1.4],cut=1,fx=[('stars',4.7)],cues=[dict(t=3.78,e=99,l=[('lead',[('คิดจะทำอะไร',3.8)]),('key',[('ก็ขอให้' if 0 else 'ให้',4.4)]),('big',[('สมปรารถนา',4.74)]),('box',[('ครับ',5.54)])])]),
      ]
    full0=c(0);joy=c(2,4.62,tr='May our customers be full of happiness',fx=[('hearts',3.4)],cues=S[2]['cues'][:1])
    luck=c(7,tr='Be lucky, be rich, be awesome!');work=c(9,12.40,tr='Great work, great money!',cues=S[9]['cues'][:1],punch=0)
    if EN: S=[
      dict(src='9412',a=2.62,b=4.13,z=[1.12,1.2],fx=[('confetti',2.7)],cues=[dict(t=2.62,e=99,l=[('big',[('Happy',2.68),('New Year!',2.86)]),('box',[('from all of us',3.4)])]),T(2.62,99,'สวัสดีปีใหม่จากพวกเราทุกคน')]),
      hook,
      dict(src='9414',a=7.58,b=10.42,z=[1.12,1.18],cues=[dict(t=7.6,e=8.93,l=[('lead',[('Wishing you',7.65),('and your',8.1)]),('big',[('loved ones',8.42)])]),dict(t=8.93,e=99,l=[('lead',[('all the best of',8.95)]),('st1',[('Health',9.92)])]),T(7.6,8.93,'ขอให้คุณและคนที่คุณรัก',NM),T(8.93,99,'มีสุขภาพดี มีความสุข และประสบความสำเร็จ')]),
      dict(src='9414',a=10.84,b=12.42,z=[1.34,1.38],cut=1,fx=[('stars',11.75)],cues=[dict(t=10.8,e=99,l=[('lead',[('all the best of',9)]),('st1',[('Health',9)]),('st2',[('Happiness',10.88)]),('st3',[('Success!',11.72)])]),T(10.3,99,'มีสุขภาพดี มีความสุข และประสบความสำเร็จ')]),
      money,
      dict(src='9412',a=6.16,b=9.30,z=[1.12,1.3],fx=[('hearts',6.6)],cues=[dict(t=6.16,e=99,l=[('big',[('Thank you',6.24)]),('key',[('for your trust',6.62),('& support',7.4)]),('box',[('over the past year',8.46)])]),T(6.16,99,'ขอบคุณที่ไว้วางใจกันมาตลอดทั้งปี')]),
      joy,luck,work,
      dict(src='9417',a=11.82,b=12.98,z=[1.2,1.34],cues=[dict(t=11.82,e=99,l=[('key',[('Have a great',11.9)]),('big',[('New Year!',12.45)])]),T(11.82,99,'ขอให้เป็นปีที่ดีนะครับ')])]
    else: S=[hook,
      dict(src='9424',a=2.82,b=6.62,z=[1.1,1.16],punch=4.46,fx=[('car',5.0)],cues=[dict(t=2.82,e=4.4,l=[('lead',[('ปีใหม่นี้',2.88)]),('big',[('จะใกล้',3.76),('หรือไกล',4.04)])]),dict(t=4.4,e=99,l=[('lead',[('เราพร้อม',4.46)]),('key',[('ดูแลท่าน',4.96)]),('big',[('ทุกเส้นทาง',5.6)]),('box',[('ครับ',6.4)])]),T(2.82,6.0,None,NM)]),
      money,
      dict(src='9425',a=1.72,b=3.56,z=[1.12,1.16],cues=[dict(t=1.72,e=99,l=[('lead',[('ขอให้',1.78),('ทุกคน',2.04)]),('key',[('สุขภาพ',2.4)]),('big',[('แข็งแรง',3.0)])])]),
      dict(src='9425',a=3.78,b=5.68,z=[1.34,1.4],cut=1,fx=[('stars',4.7)],cues=[dict(t=3.78,e=99,l=[('lead',[('คิดจะทำอะไร',3.8)]),('key',[('ก็ขอให้' if 0 else 'ให้',4.4)]),('big',[('สมปรารถนา',4.74)]),('box',[('ครับ',5.54)])])]),
      joy,luck,work,
      dict(src='9418',a=6.42,b=7.93,z=[1.14,1.24],fx=[('hearts',6.6)],cues=[dict(t=6.42,e=99,l=[('big',[('ขอขอบคุณ',6.5)]),('key',[('ลูกค้าทุกท่าน',7.0)])])]),
      dict(src='9426',a=4.40,b=5.53,z=[1.16,1.3],cues=[dict(t=4.4,e=99,l=[('big',[('สวัสดีปีใหม่',4.46)]),('box',[('ครับ',5.36)])])])]
    if V[2:4]=='35': # 35 s, Boss Max carries most of it
        P={(q['src'],q['a']):q for q in S};near=dict(src='9424',a=2.82,b=6.62,z=[1.1,1.16],punch=4.46,fx=[('car',5.0)],cues=[dict(t=2.82,e=4.4,l=[('lead',[('ปีใหม่นี้',2.88)]),('big',[('จะใกล้',3.76),('หรือไกล',4.04)])]),dict(t=4.4,e=99,l=[('lead',[('เราพร้อม',4.46)]),('key',[('ดูแลท่าน',4.96)]),('big',[('ทุกเส้นทาง',5.6)]),('box',[('ครับ',6.4)])])]+([T(2.82,99,'Near or far, we are with you on every road')] if EN else [])) 
        love=[
            dict(src='9411',a=1.46,b=4.04,z=[1.1,1.16],fx=[('hearts',2.7)],cues=[dict(t=1.46,e=99,l=[('lead',[('ขอให้ทุกคน',1.52)]),('key',[('ได้อยู่กับ',2.08)]),('big',[('คนที่รัก',2.72)]),('box',[('ในวันปีใหม่',3.22)])])]),
            dict(src='9411',a=4.24,b=7.93,z=[1.28,1.36],cut=1,fx=[('stars',5.8)],cues=[dict(t=4.24,e=5.62,l=[('lead',[('ได้ทำ',4.3)]),('big',[('สิ่งที่ชอบ',4.5)])]),dict(t=5.62,e=99,l=[('lead',[('และมี',5.66)]),('big',[('ความสุข',5.9)]),('key',[('ตลอดปี 2570',6.5)]),('box',[('ครับ',7.66)])])]),
        ]
        hny=P.get(('9412',2.62));wish=[P.get(('9414',a)) for a in(7.58,10.84)]
        if EN:
            hny['cues'][-1]=T(2.62,99,'สวัสดีปีใหม่จากพวกเราทุกคน',NM);wish[0]['cues'][1]=T(7.6,8.93,'ขอให้คุณและคนที่คุณรัก') if wish[0]['cues'][1].get('tr') else wish[0]['cues'][1]
            wish[0]['cues']=[q for q in wish[0]['cues'] if not q.get('tr')]+[T(7.6,8.93,'ขอให้คุณและคนที่คุณรัก'),T(8.93,99,'มีสุขภาพดี มีความสุข และประสบความสำเร็จ')]
            S=[hny,hook,
            dict(src='9414',a=1.48,b=3.34,z=[1.12,1.16],cues=[dict(t=1.48,e=99,l=[('lead',[("We're",1.56),('excited for',1.72)]),('big',[("what's ahead",2.54)])]),T(1.48,99,'พวกเราตื่นเต้นกับปีที่กำลังจะมาถึง')]),
            dict(src='9414',a=3.54,b=7.12,z=[1.34,1.42],cut=1,fx=[('stars',5.0)],cues=[dict(t=3.54,e=99,l=[('lead',[('look forward to',3.62)]),('key',[('serving you',4.4)]),('big',[('even better',4.94)]),('box',[('in 2027!',6.02)])]),T(3.54,99,'และพร้อมดูแลคุณให้ดียิ่งขึ้นในปี 2570')]),
            money,*wish,joy,near,P[('9412',6.16)],
            dict(src='9412',a=9.92,b=11.78,z=[1.36,1.44],cut=1,cues=[dict(t=9.92,e=99,l=[('lead',[('It truly means',9.98)]),('big',[('the world',10.86)]),('key',[('to us',11.26)])]),T(9.92,99,'มันมีความหมายกับพวกเรามากจริง ๆ')]),
            work,P[('9417',11.82)]]
        else:
            hi=P[('9426',4.4)];hi['cues'].append(T(4.4,99,None,NM));hi['fx']=[('confetti',4.5)]
            S=[hi,full0,near,money,
            *love,
            joy,P[('9425',1.72)],P[('9425',3.78)],work,P[('9418',6.42)],
            dict(src='9418',a=8.03,b=11.43,z=[1.34,1.42],cut=1,cues=[dict(t=8.03,e=99,l=[('lead',[('ที่',8.08),('ไว้วางใจ',8.2)]),('key',[('และสนับสนุนเรา',8.8)]),('box',[('ตลอดปีที่ผ่านมา',9.9)])])]),
            dict(src='9414',a=12.86,b=13.76,z=[1.16,1.26],cues=[dict(t=12.86,e=99,l=[('big',[('Happy',12.9),('New Year!',13.08)])])])]
    if V[4:] in('s','f','g','h'): # v1 cut + the pink-jacket presenter's full wish, right before her existing line
        w=wish5;i=next(i for i,q in enumerate(S) if q['src']=='9387');S.insert(i,w);S[i+1]=dict(S[i+1],cut=1,z=[1.3,1.36]);ADD=round((w['b']-w['a'])*30)/30
        if EN:S[1]=dict(S[1],mute=.17)
        if V[4:] in('f','g','h'): # back to 35 s: her scene stays, a few Boss Max lines go
            ADD=0;S=[q for q in S if (q['src'],q['a']) not in((('9424',2.82),('9417',11.82)) if EN else (('9425',3.78),('9418',8.03)))]
            if EN:S=S[:5]+[q for q in S if q['src']=='9387']+[q for q in S[5:] if q['src']!='9387']
            if V in('en35g','en35h'): # only his opening and thank-you stay English; Thai lines replace the other two
                love[0]['cues'].append(dict(T(1.46,99,'May you be with the ones you love'),y=1425));love[1]['cues']+=[dict(T(4.24,5.62,'do the things you enjoy'),y=1425),dict(T(5.62,99,'and be happy all year long!'),y=1425)]
                S=[q for x in S for q in([near] if (x['src'],x['a'])==('9414',1.48) else love if (x['src'],x['a'])==('9414',7.58) else [] if x['src']=='9414' else [x])]
    if V=='en35h': # no paper-slip scene: another Thai wish of his, with two neighbours' lines left whole to keep 35 s
        good[0]['cues'].append(T(1.72,99,'Stay healthy and strong, everyone!'));good[1]['cues'].append(T(3.78,99,'may every wish come true!'))
        full0['cues']=full0['cues']+[T(1.5,2.42,'Goodbye, old year'),T(2.42,99,'the new year is here!')]
        S=[q for x in S for q in(good if (x['src'],x['a'])==('9411',1.46) else [] if x['src']=='9411' else [full0] if x['src']=='9380' else eq['n'] if x['src']=='9361' else [x])]
    if V[4:]=='e': # equal airtime: 140 frames each for the four presenters, Boss Max clearly more
        k=lambda f,a:next(q for q in S if (q['src'],q['a'])==(f,a))
        if EN:S=[hny,eq['ae'][0],dict(k('9414',3.54),cut=0,z=[1.2,1.28]),*eq['k'],*wish,eq['ae'][1],*eq['n'],k('9412',6.16),*eq['p']]
        else:S=[hi,eq['ae'][0],near,*eq['k'],k('9411',1.46),k('9411',4.24),eq['ae'][1],*eq['n'],k('9418',6.42),*eq['p']]
    END=(35+ADD if V[2:4]=='35' else 25)-sum(round((s['b']-s['a'])*30) for s in S)/30
if THX:S=[q for x in S for q in(thx if (x['src'],x['a'])==('9412',6.16) else [] if (x['src'],x['a'])==('9412',9.92) else [x])];END=35-sum(round((q['b']-q['a'])*30) for q in S)/30
for s in S:
    n=round((s['b']-s['a'])*30);s['T']=round(t,4);s['n']=n;t+=n/30
if NOSUB:
    for s in S:s['cues']=[q for q in (dict(q,l=[x for x in q['l'] if x[0]!='tr']) for q in s['cues']) if q['l']]
D=dict(**({'tt':1} if TT else {}),shots=S,grid=round(t,4),dur=round(t+END,4),var=V[:2] if V[:2] in('en','th') else V)
if __name__=='__main__':
    json.dump(D,open(os.path.dirname(os.path.abspath(__file__))+'/edl.json','w'),ensure_ascii=False)
    for s in S:print(s['src'],s['T'],s['n'])
    print(D['grid'],D['dur'])
