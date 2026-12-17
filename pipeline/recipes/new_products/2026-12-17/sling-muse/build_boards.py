import json, re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open('scripts.json'))
def toks(t): return [w for w in re.sub(r"[^A-Za-z0-9' ]", " ", t.replace('-', ' ')).split()]
def at(key, phrase):
    w = toks(S[key]); p = toks(phrase)
    for i in range(len(w) - len(p) + 1):
        if [x.lower() for x in w[i:i+len(p)]] == [x.lower() for x in p]: return i
    raise SystemExit(f"{key}: '{phrase}' not found")
B = lambda f: f"broll/{f}.mp4"
# cuts: list of (src or TALK, phrase, start_in_clip)
V = {
 1: ('beige', [("TALK","If you're",0), (B("L12_openbag"),"Pickpockets go",0.3)],
              [("TALK","This one's",0), (B("L01_ring_beige"),"Both zippers",0.4), (B("L02_back_beige"),"and your phone",0.8), ("TALK","And right now",0)],
     [("RING-LOCK ZIPPERS",1,"zippers"),("PHONE POCKET ON THE BACK",1,"phone")]),
 2: ('black', [("TALK","Someone bumps",0), (B("L12_openbag"),"someone else goes",0.4)],
              [("TALK","So wear it",0), (B("L06_bump_black"),"and clip both",0.2), ("TALK","To open it",0), (B("L07_cafe_black"),"That's the point",0.5), ("TALK","with thirty days",0)],
     [("WORN IN FRONT",1,"front"),("RING-LOCK ZIPPERS",1,"clip")]),
 3: ('brown', [("TALK","Quick test",0)],
              [("TALK","If it's behind",0), (B("L11_market_brown"),"This one sits",0.3), (B("L08_ring_brown"),"Zip it",0.3), ("TALK","No key",0)],
     [("WORN IN FRONT",1,"front"),("PRESS THE RING TO OPEN",1,"press")]),
 4: ('beige', [("TALK","Packing for",0)],
              [(B("L03_rfid_beige"),"Cards go",0.5), (B("L02_back_beige"),"Your phone goes",0.8), (B("L05_front_beige"),"Earbuds and",1.2), (B("L01_ring_beige"),"Then both",0.4), ("TALK","And right now",0)],
     [("4 RFID-BLOCKING SLOTS",1,"RFID"),("BACK PHONE POCKET",1,"back"),("MAGNETIC FRONT POCKET",1,"Earbuds")]),
 5: ('brown', [("TALK","Anti theft",0)],
              [(B("L11_market_brown"),"Soft faux",0.2), (B("L13_colors"),"in three colors",0.5), (B("L08_ring_brown"),"But both",0.3), (B("L10_rfid_brown"),"and there are",0.6), ("TALK","And right now",0)],
     [("3 COLORS",1,"three"),("RING-LOCK ZIPPERS",1,"zippers"),("4 RFID-BLOCKING SLOTS",1,"RFID")]),
 6: ('black', [("TALK","Wearing a",0)],
              [(B("L12_openbag"),"Worn behind",0.2), (B("L06_bump_black"),"Worn in front",0.2), ("TALK","That's how",0)],
     [("WORN IN FRONT",1,"front"),("RING-LOCK ZIPPERS",1,"clipped")]),
 7: ('beige', [("TALK","Four places",0), (B("L04_metro_beige"),"the metro",0.3), ("TALK","markets and",0)],
              [("TALK","In all four",0), (B("L01_ring_beige"),"Zippers on",0.4), (B("L02_back_beige"),"phone against",0.8), (B("L03_rfid_beige"),"cards in",0.5), (B("L04_metro_beige"),"It's only",1.5), ("TALK","And right now",0)],
     [("RING-LOCK ZIPPERS",1,"Zippers"),("4 RFID-BLOCKING SLOTS",1,"RFID"),("10.6 OZ",1,"ounces")]),
 8: ('brown', [("TALK","Where's your",0)],
              [("TALK","This bag has",0), (B("L09_back_brown"),"It lies flat",0.2), (B("L11_market_brown"),"It's the one",0.5), ("TALK","And right now",0)],
     [("BACK PHONE POCKET",1,"back"),("FITS PHONES UP TO 6.9\"",1,"fits")]),
 9: ('beige', [("TALK","Know someone",0)],
              [(B("L04_metro_beige"),"It's worn in",0.2), (B("L01_ring_beige"),"both zippers clip",0.4), (B("L03_rfid_beige"),"and it has",0.5), (B("L13_colors"),"It also",0.5), ("TALK","And right now",0)],
     [("WORN IN FRONT",1,"front"),("4 RFID-BLOCKING SLOTS",1,"RFID"),("3 COLORS",1,"three")]),
 10: ('beige', None,
              [("TALK","Before your",0), (B("L01_ring_beige"),"both zippers",0.4), (B("L02_back_beige"),"and your phone",0.8), ("TALK","Thirty days",0)],
     [("WORN IN FRONT",0,"front"),("RING-LOCK ZIPPERS",0,"zippers")]),
}
END = {'beige': 'site/white_brown.jpg', 'black': 'site/white_black.jpg', 'brown': 'site/white_brown.jpg'}
for v, (col, hook, body, tags) in V.items():
    blocks = []
    for kind, cuts in (('hook', hook), ('body', body)):
        if cuts is None: continue
        key = f"V{v:02d}_{kind}"
        br = [[c if c != "TALK" else "TALK", st, 1.0, {"at": at(key, ph)}] for c, ph, st in cuts]
        blk = {"talk": f"talk/{key}.mp4", "text": S[key], "broll": br}
        blocks.append(blk)
    nb = len(blocks) - 1
    ov = [{"type": "tag", "text": t, "block": (b if hook else 0) if v != 10 else 0, "word": w.lower(), "dur": 2.2, "y": 960} for t, b, w in tags]
    board = {"mode": "ugc", "voice_speed": 1.0, "presenter": "maya", "overlay_y": 960, "blocks": blocks, "overlays": ov,
             "offer": {"block": nb, "word": "50", "title": "50% OFF", "sub": "30-DAY MONEY-BACK GUARANTEE"},
             "end_title": "The Anti-Theft Sling Bag", "end_photo": END[col], "end_offer": "50% OFF",
             "keywords": ["front", "ring", "RFID", "pocket", "50%", "fifty", "thirty", "behind", "pickpockets", "zippers", "back"],
             "music": {"seed": 10 + v}}
    json.dump(board, open(f"board_V{v:02d}.json", "w"), indent=1)
    print("board", v, len(blocks), "blocks")
