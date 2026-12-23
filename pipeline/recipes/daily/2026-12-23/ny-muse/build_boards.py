import json,copy
c=json.load(open('/tmp/run/ny-muse/cutins.json')); I={k:v['id'] for k,v in c.items()}
T=lambda at:["TALK",0,1.0,{"at":at}]
B=lambda k,s,at:[I[k],s,1.0,{"at":at}]
def board(blocks,overlays,offer,end_title,end_photo,end_offer,kw,spare,seed):
    return {"mode":"ugc","voice_speed":1.0,"presenter":"maya","overlay_y":960,"blocks":blocks,"overlays":overlays,"offer":offer,
            "end_title":end_title,"end_photo":end_photo,"end_offer":end_offer,"keywords":kw,"spare_broll":spare,"music":{"seed":seed}}
V={}
# V1 Hobo Bag: the bag your daughter won't give back
body1=[
 {"talk":"talk/rest.mp4","text":"Then she'll borrow it, and you'll never see it again. And honestly, she has a point.","broll":[T(0)]},
 {"talk":"talk/c1.mp4","text":"Inside, it has divided compartments, so your keys stay away from your phone.","broll":[B('topzip2',0.3,0),B('keys2',5.8,7)]},
 {"talk":"talk/c2.mp4","text":"There's a hidden pocket on the back that sits flat against your body.","broll":[B('backpocket',4.4,0),B('worn365',18.3,8)]},
 {"talk":"talk/c3.mp4","text":"And the strap adjusts, from handbag to shoulder bag to crossbody.","broll":[T(0),B('worn365',17.0,7),B('worn570',0.8,10)]},
 {"talk":"talk/c4.mp4","text":"Spending your Christmas money? It's fifty percent off right now, with a free pouch wallet. Get one for you, and one for her.","broll":[T(0),B('pouch',0.6,10),T(15)]}]
ov1=[{"type":"tag","text":"DIVIDED COMPARTMENTS","block":2,"word":"divided","dur":2.4,"y":960},{"type":"tag","text":"HIDDEN BACK POCKET","block":3,"word":"hidden","dur":2.4,"y":960},{"type":"tag","text":"3 WAYS TO WEAR","block":4,"word":"strap","dur":2.2,"y":960}]
args1=(ov1,{"block":5,"word":"50","title":"50% OFF","sub":"+ FREE POUCH WALLET"},"The Luxury Hobo Bag","site/hobo_bag_colour_dark_sienna.jpg","50% OFF",["50%","free","pouch","wallet","daughter","hidden","pocket","compartments","crossbody"],[[I['leather'],4.5,1.0],[I['backpocket'],8.0,1.0]],3)
V['v1']={'H1':[{"talk":"talk/hookA.mp4","text":"Your daughter will say this bag is too young for you.","broll":[T(0)]}]+body1,
         'H2':[{"talk":"talk/hookB.mp4","text":"Buy this bag, and your daughter will try to keep it.","broll":[T(0)]}]+body1,'args':args1}
# V2 Hobo Bag: don't pay full price
body2=[
 {"talk":"talk/c1.mp4","text":"This bag is fifty percent off right now, and there's no code to type.","broll":[T(0)]},
 {"talk":"talk/c2.mp4","text":"Here's what you get. Divided compartments, so you're never digging for your keys.","broll":[T(0),B('topzip2',0.3,4),B('keys2',5.8,8)]},
 {"talk":"talk/c3.mp4","text":"A hidden pocket on the back for your phone and cards.","broll":[B('backpocket',3.8,0),B('backkeys',0.5,6)]},
 {"talk":"talk/c4.mp4","text":"A strap you can wear three ways.","broll":[B('strap',11.2,0),B('worn570',0.8,4)]},
 {"talk":"talk/c5.mp4","text":"And it looks like a designer bag, without the logo.","broll":[T(0)]},
 {"talk":"talk/c6.mp4","text":"Don't pay full price. Tap the link below.","broll":[T(0)]}]
ov2=[{"type":"tag","text":"DIVIDED COMPARTMENTS","block":2,"word":"divided","dur":2.4,"y":960},{"type":"tag","text":"HIDDEN BACK POCKET","block":3,"word":"hidden","dur":2.4,"y":960},{"type":"tag","text":"3 WAYS TO WEAR","block":4,"word":"strap","dur":2.2,"y":960}]
args2=(ov2,{"block":1,"word":"50","title":"50% OFF","sub":"+ FREE POUCH WALLET"},"The Luxury Hobo Bag","site/hobo_bag_colour_dark_sienna.jpg","50% OFF",["50%","free","pouch","wallet","full","price","hidden","pocket","compartments"],[[I['leather'],4.5,1.0],[I['worn399'],4.2,1.0]],4)
V['v2']={'H1':[{"talk":"talk/hook.mp4","text":"Before you spend your Christmas money on a bag at full price, watch this.","broll":[T(0)]}]+body2,
         'H2':[{"talk":"talk/hookB.mp4","text":"Don't pay full price for your next handbag.","broll":[T(0)]}]+body2,'args':args2}
# V3 3-Piece Set: three reasons not to
body3=[
 {"talk":"talk/c1.mp4","text":"One: you like digging for your keys. This hobo has divided compartments, so everything has its own spot.","broll":[T(0),B('topzip2',0.3,7),B('inside',0.4,12)]},
 {"talk":"talk/c2.mp4","text":"Two: you like carrying a big bag everywhere. The crossbody is for the days you only need the essentials.","broll":[T(0)]},
 {"talk":"talk/c3.mp4","text":"Three: you don't like saving money. All three are sixty percent off right now.","broll":[T(0),["site/3_piece_set_00.jpg",0,1.0,{"at":6}]]},
 {"talk":"talk/c4.mp4","text":"No reasons left? Tap the link below.","broll":[T(0)]}]
ov3=[{"type":"tag","text":"REASON 1","block":1,"word":"one","dur":2.0,"y":960},{"type":"tag","text":"REASON 2","block":2,"word":"two","dur":2.0,"y":960},{"type":"tag","text":"REASON 3","block":3,"word":"three","dur":2.0,"y":960}]
args3=(ov3,{"block":3,"word":"60","title":"60% OFF","sub":"3 BAGS · 1 SET"},"The 3-Piece Hobo Bag Set","site/3_piece_set_00.jpg","60% OFF",["60%","three","set","reasons","keys","crossbody","compartments"],[[I['pouch'],0.6,1.0]],5)
V['v3']={'H1':[{"talk":"talk/hook.mp4","text":"Three reasons not to start the new year with this set.","broll":[T(0)]}]+body3,
         'H2':[{"talk":"talk/hookB.mp4","text":"Don't buy this set if you like digging for your keys.","broll":[T(0)]}]+body3,'args':args3}
# V4 Hobo 2.0: the one bag to bring
body4=[
 {"talk":"talk/c1.mp4","text":"At security, everything has its own compartment, so you grab what you need while the line waits.","broll":[T(0),B('h20_passport',4.0,2),B('h20_worn',7.4,8)]},
 {"talk":"talk/c2.mp4","text":"Your passport and cards go in a hidden pocket with RFID protection, and the zips lock.","broll":[B('h20_passport',8.4,0),B('h20_cards',0.3,5),B('h20_lock',0.5,12)]},
 {"talk":"talk/c3.mp4","text":"The strap is cut-resistant, and there's a crossbody strap for when you need both hands.","broll":[T(0),B('h20_crossbody',1.0,5),B('h20_worn2',0.4,10)]},
 {"talk":"talk/c4.mp4","text":"It's fifty percent off right now, with a free pouch wallet. Pack it first. Tap the link below.","broll":[T(0)]}]
ov4=[{"type":"tag","text":"RFID PROTECTION","block":2,"word":"rfid","dur":2.4,"y":960},{"type":"tag","text":"LOCKABLE ZIPS","block":2,"word":"zips","dur":2.0,"y":960},{"type":"tag","text":"CUT-RESISTANT STRAP","block":3,"word":"strap","dur":2.4,"y":960}]
args4=(ov4,{"block":4,"word":"50","title":"50% OFF","sub":"+ FREE POUCH WALLET"},"The Hobo 2.0","site/hobo_2_0_colour_galaxy_black.jpg","50% OFF",["50%","free","pouch","wallet","passport","rfid","lock","crossbody","security"],[[I['h20_hung'],5.0,1.0],[I['h20_worn'],4.0,1.0]],6)
V['v4']={'H1':[{"talk":"talk/hook.mp4","text":"Going away for New Year? This is the one bag to bring.","broll":[T(0)]}]+body4,
         'H2':[{"talk":"talk/hookB.mp4","text":"The one bag to bring through airport security.","broll":[T(0)]}]+body4,'args':args4}
for v,d in V.items():
    for h in ('H1','H2'):
        b=board(copy.deepcopy(d[h]),*d['args'])
        json.dump(b,open(f'/tmp/run/ny-muse/{v}/{v}_{h}.json','w'),indent=1)
print('ok')
