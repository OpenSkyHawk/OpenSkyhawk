W=<scratch>/cabpcb; B=$1; N=Gauge_Motor_Board; [ $B = main ] && N=Gauge_Main_Board
F="~/Desktop/Dev Projects/A-4 Test/PCB/Center_Console/Instrument_Panel/$N/$N"; K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
cp "$F.kicad_pro" $W/$B.pro.bak; cp "$F.kicad_prl" $W/$B.prl.bak
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 $W/place.py "$@" 2>&1 | grep -v 'assert\|Debug'
cp $W/$B.pro.bak "$F.kicad_pro"; cp $W/$B.prl.bak "$F.kicad_prl"
$K pcb drc --schematic-parity --severity-all --format json -o $W/$B.drc.json "$F.kicad_pcb" >/dev/null
python3 - $W/$B.drc.json <<'P'
import json,collections,sys
j=json.load(open(sys.argv[1])); print('unrouted',len(j['unconnected_items']),'parity',[(v['type'],v['description'][:90],[i['description'][:40] for i in v['items']]) for v in j['schematic_parity']][:6]); c=collections.Counter()
for v in j['violations']:
    c[v['type']]+=1
    if c[v['type']]<6: print(v['severity'],v['type'],v['description'][:100],[i['description'][:55] for i in v['items']])
print(dict(c))
P
for s in top bottom; do $K pcb render --side $s --background opaque -w 1100 --height 1100 --zoom 1.0 -o $W/$B.$s.png "$F.kicad_pcb" >/dev/null; done
[ $B = motor ] && $K pcb render --side top --rotate "-60,0,0" --background opaque -w 1100 --height 1100 -o $W/motor.side.png "$F.kicad_pcb" >/dev/null; cp $W/$B.prl.bak "$F.kicad_prl"; cmp $W/$B.pro.bak "$F.kicad_pro" && echo settings unchanged
