#!/usr/bin/env python3
"""Generate edl_v7.json (absolute times) from v7 blocks. Edit BLOCKS, then run this, then build_v7.py.
Each block: shots [(kind, src, in, dur, opts)], overlays [(png, rel_start, rel_end)], voice [(kind, seg, rel_at[, dur])]
"""
import json, os

O = {1: 2.3, 2: 5.4, 3: 3.7, 4: 5.1, 5: 4.2, 6: 6.0, 7: 10.4, 8: 9.9, 9: 6.8, 10: 8.0, 11: 2.4, 12: 3.66}  # owner seg lengths
F = {1: 10.5, 2: 5.62}
LOGOS = "logos"

def V(src, ss, dur, **o): return dict(k="v", src=src, **{"in": ss}, dur=dur, **o)
def R(ss, dur): return dict(k="ref", src="", **{"in": ss}, dur=dur)
def I(src, dur): return dict(k="img", src=src, **{"in": 0}, dur=dur)

BLOCKS = [
  # 0:00 GXZ เลี้ยวเข้าป้ายบริษัท (ช็อต 14) — เจ้าของ (เสียงทับ) "งานผม... รถหยุดไม่ได้ครับ"
  dict(name="hook", shots=[V("SHOT14", 0, 4.0)], logos=True,
       voice=[("own", 1, 0.6)], ov=[("sub_o1", 0.6, 3.0)]),
  # 0:04 สัมภาษณ์เจ้าของ ภาพกลาง (ยังไม่ได้ถ่าย)
  dict(name="owner_mid", shots=[I("sk_owner_mid", 5.8)], logos=True,
       voice=[("own", 2, 0.2)], ov=[("lt_owner", 0.3, 5.6), ("todo", 0, 5.8), ("sub_o2", 0.2, 3.9), ("sub_o2b", 3.9, 5.7)]),
  # 0:08 ลานจอด มุมไกล (ช็อต 4) — 357 คัน [ยืนยันก่อนขึ้นจอ]
  dict(name="yard", shots=[V("C_D_0019", 0.0, 4.2)], logos=True,
       voice=[("own", 3, 0.2)], ov=[("sub_o3", 0.2, 4.0)]),
  dict(name="card1", shots=[I("card1", 2.0)], logos=False, voice=[], ov=[]),
  # 0:14 ป้าย Mermaid & Prime (ช็อต 1-2)
  dict(name="sign", shots=[V("SHOT1", 0, 5.6)], logos=True,
       voice=[("own", 4, 0.2)], ov=[("h_price", 1.6, 5.6), ("sub_o4", 0.2, 2.7), ("sub_o4b", 2.7, 5.5)]),
  # 0:22 เจ้าของภาพใกล้ → เดินผ่านแถวรถ (ช็อต 6) + วงล้อ 1
  dict(name="owner_close", shots=[I("sk_owner_close", 2.2), V("K_IMG_4152", 0.5, 2.8)], logos=True,
       voice=[("own", 5, 0.2)], ov=[("todo", 0, 2.2), ("sub_o5", 0.2, 4.6), ("wheel1", 0.4, 5.0)]),
  dict(name="card2", shots=[I("card2", 2.0)], logos=False, voice=[], ov=[]),
  # 0:34 GXZ ออกจากลานไปขึ้นของ (ช็อต 13) + โดรนรถวิ่ง
  dict(name="leave", shots=[V("IMG_7868", 12.0, 3.2), V("SHOT13", 0, 3.2)], logos=True,
       voice=[("own", 6, 0.2)], ov=[("sub_o6", 0.2, 2.9), ("sub_o6b", 2.9, 6.3)]),
  # 0:44 TELETEC + อบรมคนขับ
  dict(name="teletec", shots=[V("IMG_7900", 3.0, 3.0), V("IMG_7945", 1.0, 3.5), V("IMG_7943", 20.0, 4.3)], logos=True,
       voice=[("own", 7, 0.2)], ov=[("h_teletec", 3.0, 10.8), ("sub_o7", 0.2, 2.3), ("sub_o7b", 2.3, 6.0), ("sub_o7c", 6.0, 7.9), ("sub_o7d", 7.9, 10.7)]),
  # งานพี่แก่น: คนขับพูดจริงเรื่อง TELETEC (ครอป 4K ครึ่งตัว + ฟุตเทจในแคบที่นิ่ง)
  dict(name="kaen", shots=[R(3.95, 2.05), V("K_IMG_7804", 40.0, 2.7), V("K_IMG_7803", 8.0, 2.5), R(11.2, 1.9),
                           V("K_IMG_7812", 30.0, 3.2), R(33.2, 3.2)], logos=True,
       voice=[("ref", 3.95, 0.0, 9.15), ("ref", 30.0, 9.15, 6.4)],
       ov=[("lt_driver", 0.1, 2.0), ("sub_k1", 0.0, 2.75), ("sub_k2", 2.75, 4.75), ("sub_k3", 4.75, 7.25), ("sub_k4", 7.25, 9.15),
           ("h_hours", 10.0, 15.55), ("sub_k5", 9.15, 15.55)]),
  # 0:55 เจ้าของ → ภาพวันแข่ง (ยังไม่ได้ถ่าย) — ห้ามบอกว่าได้รางวัล
  dict(name="contest", shots=[V("IMG_7946", 0.5, 3.5), I("sk_contest", 6.7)], logos=True,
       voice=[("own", 8, 0.2)], ov=[("todo", 3.5, 10.2), ("h_rep", 3.6, 10.2), ("sub_o8", 0.2, 3.3), ("sub_o8b", 3.3, 6.8), ("sub_o8c", 6.8, 10.1)]),
  # 1:05 สัมภาษณ์คนขับหัวลากหญิง (ยังไม่ได้ถ่าย)
  dict(name="female", shots=[I("sk_female", 10.9)], logos=True,
       voice=[("fem", 1, 0.2)], ov=[("lt_female", 0.3, 4.0), ("todo", 0, 10.9), ("sub_f1", 0.2, 3.5), ("sub_f1b", 3.5, 7.2), ("sub_f1c", 7.2, 10.8)]),
  # 1:15 คนขับหญิงขับจริง ภาพเงียบ + วงล้อ 2
  dict(name="female_drive", shots=[I("sk_female_drive", 6.0)], logos=True,
       voice=[("fem", 2, 0.2)], ov=[("todo", 0, 6.0), ("sub_f2", 0.2, 5.9), ("wheel2", 0.6, 6.0)]),
  dict(name="card3", shots=[I("card3", 2.0)], logos=False, voice=[], ov=[]),
  # 1:26 เดินตรวจรถ + เช็คน้ำมันเครื่อง (ช็อต 9-10)
  dict(name="check", shots=[V("IMG_7869", 1.0, 2.4), V("IMG_7872", 4.0, 2.4), V("IMG_7876", 6.0, 2.4)], logos=True,
       voice=[("own", 9, 0.2)], ov=[("h_2mai", 3.4, 7.2), ("sub_o9", 0.2, 2.8), ("sub_o9b", 2.8, 7.1)]),
  # 1:36 ศูนย์บริการอีซูซุ + สตาร์ทเครื่อง (ช็อต 12) + วงล้อครบ
  dict(name="service", shots=[I("sk_service", 4.2), V("IMG_7882", 0.2, 3.7), V("IMG_7885", 0.3, 0.5)], logos=True,
       voice=[("own", 10, 0.2)], ov=[("todo", 0, 4.2), ("sub_o10", 0.2, 4.4), ("sub_o10b", 4.4, 8.3), ("wheel3", 3.8, 8.4)]),
  # 1:46 เจ้าของมองเลนส์ — เพลงหยุด 1 จังหวะ
  dict(name="lens", shots=[I("sk_owner_lens", 3.4)], logos=True, music_stop=(0.0, 0.6),
       voice=[("own", 11, 0.5)], ov=[("todo", 0, 3.4), ("sub_o11", 0.5, 3.3)]),
  # 1:53 คนขับเดินเข้าหากล้อง (ช็อต 7) → การ์ดจบ
  dict(name="drivers", shots=[V("SHOT7", 0, 5.0)], logos=True,
       voice=[("own", 12, 0.3)], ov=[("sub_o12", 0.3, 4.9)]),
  dict(name="end", shots=[I("end", 0)], logos=False, voice=[], ov=[]),
]

SUB = {k: v for k, v in []}
# placeholders resolved after drone review
SHOT_MAP = json.load(open(os.path.join(os.path.dirname(__file__), "shot_map.json"))) if os.path.exists(
    os.path.join(os.path.dirname(__file__), "shot_map.json")) else {}

TOTAL_TARGET = 120.0
t, shots, ovs, voice, spans, stop = 0.0, [], [], [], [], [0, 0]
fixed = sum(sum(s["dur"] for s in b["shots"]) for b in BLOCKS)
for b in BLOCKS:
    if b["name"] == "end":
        b["shots"][0]["dur"] = round(TOTAL_TARGET - fixed, 2)
    bstart = t
    for s in b["shots"]:
        if s["src"] in SHOT_MAP:
            m = SHOT_MAP[s["src"]]; s.update(src=m["src"], **{"in": m["in"]}); s.update({k: v for k, v in m.items() if k not in ("src", "in")})
        shots.append(s); t += s["dur"]
    bdur = t - bstart
    if b.get("logos"): ovs.append([LOGOS, round(bstart, 2), round(t, 2)])
    for png, a, e in b["ov"]: ovs.append([png, round(bstart + a, 2), round(bstart + e, 2)])
    for vv in b["voice"]:
        if vv[0] == "ref":
            voice.append(["ref", vv[1], round(bstart + vv[2], 2), vv[3]]); spans.append([bstart + vv[2], vv[3]])
        else:
            voice.append([vv[0], vv[1], round(bstart + vv[2], 2)])
            spans.append([bstart + vv[2], (O if vv[0] == "own" else F)[vv[1]]])
    if "music_stop" in b: stop = [round(bstart + b["music_stop"][0], 2), round(bstart + b["music_stop"][1], 2)]
    print(f"{bstart:6.2f}  {b['name']}")
edl = dict(shots=shots, overlays=ovs, voice=voice, voice_spans=[[round(a, 2), round(d, 2)] for a, d in spans],
           music_stop=stop, nat=[])
json.dump(edl, open(os.path.join(os.path.dirname(__file__), "edl_v7.json"), "w"), ensure_ascii=False, indent=1)
print("total", round(t, 2))
