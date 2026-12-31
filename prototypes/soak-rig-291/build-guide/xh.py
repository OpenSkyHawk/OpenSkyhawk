# 4-pin XH header and plug, as separate parts. Run in the project folder
open('xh_header.part.txt','w').write('''partdown 3
part "4-pin XH header" {
  material "PA66" (density: 1300 kg/m3)
  color "#f1ecdc"
  bought
  designation "JST XH header, 4-pin, straight, B4B-XH-A"

  // Sizes from KiCad's model of the B4B-XH-A. Origin is on the board, in the middle of the housing. Pin 1 is at -x, and the open slots are on the +y side
  sketch base_plan on xy { base = rect(12.4 mm, 5.75 mm) }
  base = extrude(base_plan, 1.85 mm)
  sketch low_plan on xy(1.85 mm) { low = rect(12.4 mm, 5.75 mm) - rect(10.7 mm, 4.15 mm, center: [0, -0.05 mm]) }
  low = extrude(low_plan, 1.45 mm)
  // The plug's ribs slide into two slots, and the ends have a gap each
  sketch high_plan on xy(3.3 mm) { high = rect(12.4 mm, 5.75 mm) - rect(10.7 mm, 4.15 mm, center: [0, -0.05 mm]) - repeat(rect(1.5 mm, 2 mm, center: [0, 2.6 mm]), at: [[-3.5 mm, 0], [3.5 mm, 0]]) - repeat(rect(1.4 mm, 1 mm, center: [0, 1.525 mm]), at: [[-6 mm, 0], [6 mm, 0]]) }
  high = extrude(high_plan, 3.7 mm)
  sketch pin_plan on xy(1.85 mm) { pins = repeat(rect(0.64 mm, 0.64 mm), at: [[-3.75 mm, 0.525 mm], [-1.25 mm, 0.525 mm], [1.25 mm, 0.525 mm], [3.75 mm, 0.525 mm]]) }
  pins = extrude(pin_plan, 4.8 mm)
  color pins "#c9a94e"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
open('xh_plug.part.txt','w').write('''partdown 3
part "4-pin XH plug" {
  material "PA66" (density: 1300 kg/m3)
  color "#ffffff"
  bought
  designation "JST XH plug housing, 4-pin, XHP-4, with 4 crimps"

  // rough: the shape is an estimate. The pin places and the 9.8 mm from the board to its top, once plugged in, follow the XH series. Origin is where the header stands on the board
  sketch nose_plan on xy(2.6 mm) { nose = rect(10.3 mm, 3.75 mm, center: [0, -0.05 mm]) - repeat(rect(1.1 mm, 1.1 mm), at: [[-3.75 mm, 0.525 mm], [-1.25 mm, 0.525 mm], [1.25 mm, 0.525 mm], [3.75 mm, 0.525 mm]]) }
  nose = extrude(nose_plan, 4.6 mm)
  sketch top_plan on xy(7.2 mm) { top = rect(11.6 mm, 5.2 mm) - repeat(circle(d: 1.9 mm), at: [[-3.75 mm, 0.525 mm], [-1.25 mm, 0.525 mm], [1.25 mm, 0.525 mm], [3.75 mm, 0.525 mm]]) }
  top = extrude(top_plan, 2.6 mm)
  sketch rib_plan on xy(3.6 mm) { ribs = repeat(rect(1.1 mm, 1 mm, center: [0, 2.2 mm]), at: [[-3.5 mm, 0], [3.5 mm, 0]]) }
  ribs = extrude(rib_plan, 6.2 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
def cut(f,edits):
    s=open(f).read()
    for a,b in edits: assert s.count(a)==1,(f,a); s=s.replace(a,b)
    open(f,'w').write(s)
H1='''  // rough: a 4-pin header is about 12.4 x 5.75 mm. This block is the header, its plug and about 10 mm for the wires to bend
  sketch head_plan on xy(pad + 1.6 mm) { head = rect(12.4 mm, 5.75 mm, center: [head_x, 0]) }
  head = extrude(head_plan, 20 mm)
'''
cut('perf_link.part.txt',[('Perfboard strip with link header','Perfboard strip for the ShiftBus panel'),(H1,''),('  color head "#ddd8c8"\n',''),
 ('. Carries a 4-pin JST XH header for a link to the gauges panel',' and the 4-pin XH header P4. Keep 20 mm free above the header, for its plug and the bend of its wires'),
 ('  frame seat','  frame header = place(origin: [head_x, 0, pad + 1.6 mm], z: [0, 0, 1], x: [1, 0, 0])\n  frame seat')])
H2='''  // rough: a 4-pin header is about 12.4 x 5.75 mm. Each block is a header, its plug and about 10 mm for the wires to bend
  sketch head_plan on xy(pad + 1.6 mm) { head = repeat(rect(12.4 mm, 5.75 mm), at: [[-head_x, 0], [head_x, 0]]) }
  head = extrude(head_plan, 20 mm)
'''
cut('perf_links.part.txt',[('Perfboard strip with two link headers','Perfboard strip for the left wall'),(H2,''),('  color head "#ddd8c8"\n',''),
 ("for the displays panel's I2C switch\n","for the displays panel's I2C switch. Keep 20 mm free above them, for the plugs and the bend of their wires\n"),
 ('  frame seat','''  // Pin 1 of each is at its +x end
  frame p3 = place(origin: [head_x, 0, pad + 1.6 mm], z: [0, 0, 1], x: [-1, 0, 0])
  frame mux = place(origin: [-head_x, 0, pad + 1.6 mm], z: [0, 0, 1], x: [-1, 0, 0])
  frame seat''')])
cut('p4_shiftbus.asm.txt',[('strip.seat, same_way: true)\n','''strip.seat, same_way: true)
  // Header P4 on the strip. The right gauge's cable plugs in here
  use header = part("xh_header.part")
  joint header_on = fixed(strip.header, header.seat, same_way: true)
''')])
cut('main.asm.txt',[('link_strip.seat, same_way: true)\n','''link_strip.seat, same_way: true)
  // Headers P3 and MUX on that strip, and the plugs on the panels' own cables
  use header_p3 = part("xh_header.part")
  joint header_p3_on = fixed(link_strip.p3, header_p3.seat, same_way: true)
  use header_mux = part("xh_header.part")
  joint header_mux_on = fixed(link_strip.mux, header_mux.seat, same_way: true)
  use plug_p3 = part("xh_plug.part")
  joint plug_p3_on = fixed(header_p3.seat, plug_p3.seat, same_way: true)
  use plug_mux = part("xh_plug.part")
  joint plug_mux_on = fixed(header_mux.seat, plug_mux.seat, same_way: true)
''')])
s=open('main.asm.txt').read(); i=s.index('joint p4_shiftbus_on'); j=s.index('\n',i)+1
open('main.asm.txt','w').write(s[:j]+'''  use plug_p4 = part("xh_plug.part")
  joint plug_p4_on = fixed(p4_shiftbus.header.seat, plug_p4.seat, same_way: true)
'''+s[j:])
