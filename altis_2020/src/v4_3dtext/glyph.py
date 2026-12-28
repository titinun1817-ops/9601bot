# shape Thai with HarfBuzz and dump glyph outlines per cluster, for true 3D extrusion in three.js
import uharfbuzz as hb,json
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
P='Kanit-Black.ttf';F=TTFont(P);GS=F.getGlyphSet();O=F.getGlyphOrder();U=F['head'].unitsPerEm;f=hb.Font(hb.Face(hb.Blob.from_file_path(P)))
def go(s):
    b=hb.Buffer();b.add_str(s);b.guess_segment_properties();hb.shape(f,b);x=0;C={}
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        r=DecomposingRecordingPen(GS);GS[O[i.codepoint]].draw(r);ox,oy=(x+p.x_offset)/U,p.y_offset/U;x+=p.x_advance
        c=C.setdefault(i.cluster,[]);c.append([[op,[[a/U+ox,q/U+oy] for a,q in v if True]] for op,v in r.value])
    return {'w':x/U,'c':[C[k] for k in sorted(C) if any(C[k]) and any(len(g) for g in C[k])]}
T=['รายได้','15,000','เครดิตดี','ฟรีดาวน์!','โตโยต้า','ALTIS','1.6G','ปี 2020','ตรวจสภาพ','ก่อนส่งมอบ','ผ่านศูนย์บริการอีซูซุ','รายการ','รับประกัน','1 ปี','25,000 กม.','หรือ','เครื่องยนต์','เกียร์','เฟืองท้าย','ฟรีดาวน์','ผ่อนเพียง','6 พัน','84 งวด','พร้อม','ของแถม','มากมาย!','มาชมรถได้ที่','โชว์รูมสงวนไทย','รถมือสอง','ลาดพร้าว 21','แล้วเจอกันค่ะ','สนใจ','ทักแชท']+list('0123456789')
open('glyph.js','w').write('window.GLYPH='+json.dumps({t:go(t) for t in T},ensure_ascii=False,separators=(',',':')))
g=go('พร้อม');print(len(g['c']),{o for c in g['c'] for q in c for o,_ in q})
