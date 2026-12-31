# Turns, order and joining for the Build it tab. Runs last in guide.py
F=[0,-0.9397,0.342]; K=[0,0.9397,-0.342]; U=[0,0.342,0.9397]
def views(d):
    st=d['steps']
    def S(k):
        r=[x for x in st if k in x['title']]; assert len(r)==1,(k,len(r)); return r[0]
    c,g,s,l='p1_controls.','p2_gauges.','p3_displays.','p4_shiftbus.'
    def drop(names):
        for x in st:
            for m in x.get('moves',[]):
                a=m.get('add')
                if a is None: continue
                m['add']=[q for q in(a if isinstance(a,list) else [a]) if q not in names]
            if 'moves' in x: x['moves']=[m for m in x['moves'] if m.get('add')!=[]]
    # Colors printed together with their part are one print. Join them in the first step, so that they never lie about loose
    drop([c+'controls_clear',c+'controls_white',g+'gauges_clear',g+'gauges_white',s+'displays_white',l+'lights_white','bridge_cover_guides','bridge_cover_labels','pdu_cover_dots','pdu_cover_labels'])
    x=st[0]; x.pop('show',None)
    x['moves']=[{"add":[c+'controls_clear',c+'controls_white'],"on":c+'controls',"from":F,"up":F},{"add":[g+'gauges_clear',g+'gauges_white'],"on":g+'gauges',"from":F},{"add":s+'displays_white',"on":s+'displays',"from":F},{"add":l+'lights_white',"on":l+'lights',"from":F},
     {"add":['bridge_cover_guides','bridge_cover_labels'],"on":'bridge_cover',"from":'+z',"up":'+z'},{"add":['pdu_cover_dots','pdu_cover_labels'],"on":'pdu_cover',"from":'+z'}]
    x['note']+="\nThe drawing first joins each printed part's white, black and clear pieces. Yours come off the printer as one piece."
    def mv(k,moves,show=None): x=S(k); x['moves']=moves; x.pop('show',None)
    def up(k,i,v): S(k)['moves'][i]['up']=v
    A=lambda add,on,fr,upv=None,**k:{"add":add,"on":on,"from":fr,**({"up":upv} if upv else {}),**k}
    drop([c+'ladder'])
    mv('solder the resistor ladder',[A(c+'ladder',c+'twelve_way',K,K)])
    x=S('Panel 1 (3'); x['moves'][0]['up']=K
    x=S('fit the button and LED'); x['moves'][0]['up']=F; x['moves'][1]['up']=K
    up('fit the pots and encoders',0,K); up('Panel 1 (7',0,K); up('Panel 1 (8',0,F)
    x=S('Panel 2 (1')['moves']; x[0]['up']=K
    up('press on the needles',0,F)
    x=S('Panel 4 (1')['moves']
    for m in x: m['up']=F if m['from']==F else K
    up('Panel 4 (2',0,F)
    mv('Panel 4 (3',[A([l+'shift_out[1]',l+'strip'],l+'carrier',F,F),A(l+'header',l+'strip',F),A([l+'shift_in[0]',l+'shift_in[1]',l+'shift_out[0]'],l+'carrier',K,K)])
    x=S('Panel 4 (4'); mv('Panel 4 (4',[A(l+'carrier',l+'lights',K,U)])
    x['note']+="\nSolder with the carrier lying loose behind the panel. Screw it on in the next step.\nThe drawing shows the carrier already in its place, so that the wires look the way they end up."
    x=S('Panel 4 (5'); mv('Panel 4 (5',[A(l+'carrier_screws',l+'carrier',F,F,by='screw',**{'with':'hex_key'}),{"on":l+'lights',"up":K}])
    up('Stand (1 ',0,K)
    for m in S('Stand (2 ')['moves']: m['up']=m['from']
    
    S('Stand (4 ')['moves']=[{"on":"right_wall","up":"-x"}]; S('Stand (5 ')['moves']=[{"on":"left_wall","up":"+x"}]
    up('Stand (10 ',0,K); up('Stand (12 ',0,'-z'); up('Stand (13 ',0,'+z'); up('Stand (14 ',0,'+z')
    S('Connect (6')['moves']=[A('plug_p4',l+'header',U,slide=[f'{v*14:.2f} mm' for v in F])]
