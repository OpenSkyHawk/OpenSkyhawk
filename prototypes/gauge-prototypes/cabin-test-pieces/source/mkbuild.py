import json
P='<scratch>/cad-f783/project/'
F,B='+z','-z'
def m(add,on,frm,**k):
    d={"add":add,"on":on,"from":frm}; d.update({a.replace('wth','with'):b for a,b in k.items()}); return d
def s(title,note,moves=None,show=None,inputs=None):
    d={"title":title,"note":"\n".join(note)}
    if moves: d["moves"]=moves
    if show: d["show"]=show
    if inputs: d["inputs"]=inputs
    return d
IR=dict(by="press",wth="soldering_iron")
SC=dict(by="screw",wth="screwdriver")
def pre(g,l): return [g+'.'+x for x in l] if isinstance(l,list) else g+'.'+l
def inserts(g,G):
    return s(G+": fit the inserts",["Press four M3 inserts into the front of the front section, at the corners, for the mounting screws.","Turn it over and press four more into the back, for the case screws.","Heat the iron to about 240 °C. Stop when each insert is flush."],
     [m(g+'.bezel_inserts',g+'.rear',F,up=F,**IR),m(g+'.case_inserts',g+'.rear',B,up=B,**IR)])
def clear(g,G):
    return s(G+": check the two-color prints",["The clear parts are printed in place, so there is nothing to join here. The picture only shows where they are.","Look through the three small windows: each clear rod should stand free in its shaft, and light at one window shouldn't show at the next.","The clear end of the bezel's skirt should be round and free of strings."],
     [m(g+'.light',g+'.lower_half',F,up=F,by="press"),m(g+'.bezel_band',g+'.bezel',B,up=B,by="press")])
def front(g,G):
    return s(G+": close the front",["Peel the film off the clear window and wipe it. Glue its edge into the white front ring.","Push the ring's four tabs into the front section until three of them click. The fourth only lines it up.","Check that the needle still turns freely."],
     [m(g+'.front_ring',g+'.dial',F,up=F),m(g+'.window',g+'.front_ring',F,glue=True)])
def lower(g,G,extra=[]):
    return s(G+": put on the lower half",["Hold the gauge with its connector at the bottom. Bring the lower half up from below.","Its key meets the short flat at the bottom of the boards. The edge of the rear board goes into the groove.","The three clear rods end just behind the small power lights. Don't force them."]+extra,
     [m(g+'.lower_half',g+'.main_board','-y',up='+y')])
def upper(g,G,L):
    return s(G+": close and screw the case",["Bring the upper half down until its groove drops over the lip on the lower half. The seam should close by hand. If it doesn't, look for a board edge outside its groove.",
      "Drive in four M3 x {%s.case_screws.length as length} screws from behind, through the deep holes. Use a long, thin cross-head driver, 6 mm across at most."%g,"Tighten them a little at a time, gently. A gap of about 0.25 mm stays between the case and the front section."],
     [m(g+'.upper_half',g+'.lower_half','+y',up='+y'),m(g+'.case_screws',g+'.upper_half',B,up=B,**SC)],inputs=[g+'.case_screws.length = '+L])
def mount(g,G,last):
    return s(G+": mount it in the panel",["Push the gauge into its hole from behind, connector at the bottom.","Lay the bezel on from the front. Its skirt goes down into the hole.",
      "Drive four M3 x {%s.bezel_screws.length as length} screws through the bezel and the panel into the inserts. Tighten them evenly and gently: only about 1 mm of acrylic is left between each screw hole and the big hole, and it can crack."%g,"Plug the cable in from behind. The plug ends about level with the back of the case, so look once how you will get it out again."],
     [m(g+'.rear','panel_back',B,up=F),m(g+'.bezel','panel_face',F,up=F),m(g+'.bezel_screws',g+'.bezel',F,**SC),m(g+'.cable_plug',g+'.plug',B,up=B,by="press")],inputs=[g+'.bezel_screws.length = 16 mm'])
c,a='cabin','altimeter'
steps=[
 clear(c,"Cabin"),
 inserts(c,"Cabin"),
 s("Cabin: solder the front board",["First solder the small parts and the chips on the back, and the 8 red LEDs on the front. Check each LED's plus side with a meter first: on board 0.1.0 the small triangle marks plus, but the LED's cut corner marks minus.",
   "Solder the slotted sensor flat on the front, just above the center hole. Cut its leads off close behind the board, 0.5 mm at most.",
   "Lay the 0.4 mm motor spacer on the back, with its window over those joints. Put the motor on it and solder its four pins from the front. Leave this motor's stop in.",
   "Solder the two 6-pin headers on the back. Slide a 0.8 mm pin spacer onto each."],
  [m('cabin.driver','cabin.board',B,up=B,**IR),m('cabin.leds','cabin.board',F,up=F,**IR),m('cabin.zero_sensor','cabin.board',F,**IR),m('cabin.spacer','cabin.board',B,up=B),m('cabin.motor','cabin.spacer',B),m('cabin.pin_spacers','cabin.board',B)],inputs=['cabin.pin_spacers.t = 0.8 mm']),
 s("Cabin: solder the rear board",["Solder the small parts, then the two 6-pin sockets on the front. Plug them onto the front board's headers while you solder, so they line up.","The 9-pin connector goes on the back. Trim its pins on the front to 0.8 mm.","Trim the 2-pin jumper's pins as short as you can too."],
  [m('cabin.plug','cabin.main_board',B,up=B,**IR)]),
 s("Cabin: lay the front board in",["Lay the front board on the back of the front section, LEDs toward the front.","The joints of the pin rows go into the two side pockets. The short flat on the board's edge is at the bottom.","Nothing holds it yet, so keep a hand on it until the case is closed."],
  [m('cabin.board','cabin.rear',B,up=B)]),
 s("Cabin: press on the zero disc",["Stand the motor's flat back on the bench, front up. Never press with the motor hanging free: that pulls on its solder joints.","Press the zero disc onto the shaft with its tab toward the board.","Turn it round once, gently. The tab must pass through the sensor's slot and touch nothing."],
  [m('cabin.zero_disc','cabin.motor',F,up=F,by="press")]),
 s("Cabin: fit the white ring and dial",["Lay the white deflection ring in round the LEDs, slope toward you, with its gaps at the sides. Fix it with three small drops of glue under its rim.","Lay the dial on the ten posts, with its notch on the key at the bottom."],
  [m('cabin.deflector','cabin.rear',F,up=F,glue=True),m('cabin.dial','cabin.rear',F)]),
 s("Cabin: press on the needle",["Keep the motor's back on the bench. Lay a {cabin.needle.lift as length:1} spacer on the dial under the needle.","Turn the needle until its notch drops over the rib in the disc, then press it on. It fits only one way.","Glue the dark cover on its hub, and take the spacer out."],
  [m('cabin.needle','cabin.zero_disc',F,up=F,by="press"),m('cabin.cover','cabin.needle',F,glue=True)],inputs=['cabin.needle.lift = 1.2 mm']),
 front(c,"Cabin"),
 s("Cabin: set the jumper",["Put the cap ON the 2-pin jumper beside the connector on the rear board. On means one motor board, which is what this gauge has.","The case covers the jumper, so you can't reach it later."],show=['cabin.main_board']),
 s("Cabin: plug on the rear board",["Hold both boards with the flat at the bottom and the connector at the bottom rear.","Check that both pin rows sit right over their sockets before you push. The rows stand a little above the middle, so a board turned half round misses. One pin too far to a side could still go in, and that puts 12 V on the wrong pins.","Push it on, then look from the side: every pin is in, and no pin shows beside a socket."],
  [m('cabin.main_board','cabin.board',B,up=B)]),
 s("Cabin: test it before you close it",["Plug the cable in for now and switch on the power.","Look for three small power lights (12, 5 and 3.3 V), 8 red LEDs, a needle that runs its whole range, and a sensor that sees the disc's tab.","Infrared may shine through the black plastic. If the sensor never changes, test it with a piece of card in the slot.","Unplug the cable again. The case won't go on over it."],show=['cabin.main_board','cabin.plug','cabin.leds','cabin.needle','cabin.zero_sensor']),
 lower(c,"Cabin"),
 upper(c,"Cabin",'20 mm'),

 s("Altimeter: free two spare motors",["Both pointers need an X27.589 with no end stop. Nobody has tested this yet, and we don't know where the stop is inside.","Start with a spare that you can afford to lose. Take a photo of every layer as you open it, and look for a small bump that ends its travel.","Remove as little as you can, clear every crumb and close it.","It should turn freely many times, both ways. If it doesn't, stop here."],show=['altimeter.needle_motor','altimeter.index_motor']),
 clear(a,"Altimeter"),
 inserts(a,"Altimeter"),
 s("Altimeter: check the boards first",["This gauge has three boards. The front and rear ones are the same designs as in the cabin gauge. The middle one, for the index's motor, has not been drawn yet.","The model shows plain stand-ins for all three, with the older pin rows. Check the case against the real boards before you print it."],show=['altimeter.needle_board','altimeter.index_board','altimeter.main_board']),
 s("Altimeter: solder the front board",["Solder the 8 red LEDs and one slotted sensor on the front. Cut the sensor's leads to 0.5 mm at most behind the board.","Lay a 0.4 mm motor spacer over those joints, put the needle's motor on it, and solder its pins from the front.","Solder a 6-pin socket at each side of the back. Plug a loose stacking socket into each."],
  [m('altimeter.leds','altimeter.needle_board',F,up=F,**IR),m('altimeter.zero_sensors[0]','altimeter.needle_board',F,**IR),m('altimeter.spacers[0]','altimeter.needle_board',B,up=B),m('altimeter.needle_motor','altimeter.spacers[0]',B),m('altimeter.sockets','altimeter.needle_board',B,**IR),m('altimeter.loose_sockets','altimeter.sockets',B)]),
 s("Altimeter: solder the middle board",["Solder the other sensor on the front, and trim its leads the same way.","Add the second motor spacer and the index's motor on the back.","Solder the two long-pin stacking sockets and the 5-pin socket on the back, with the long pins toward the front board."],
  [m('altimeter.zero_sensors[1]','altimeter.index_board',F,up=F,**IR),m('altimeter.spacers[1]','altimeter.index_board',B,up=B),m('altimeter.index_motor','altimeter.spacers[1]',B),m(['altimeter.long_sockets','altimeter.mid_socket'],'altimeter.index_board',B,**IR)]),
 s("Altimeter: solder the rear board",["Solder two 6-pin headers and one 5-pin header on the front. Slide a {altimeter.pin_spacers.t as length} pin spacer onto each.","The 9-pin connector goes on the back. Trim its pins on the front to 0.8 mm, because the index's motor sits just in front of them."],
  [m(['altimeter.headers','altimeter.mid_header'],'altimeter.main_board',F,up=F,**IR),m('altimeter.pin_spacers','altimeter.headers',F),m('altimeter.mid_spacer','altimeter.mid_header',F),m('altimeter.plug','altimeter.main_board',B,up=B,**IR)],inputs=['altimeter.pin_spacers.t = 2 mm']),
 s("Altimeter: press on the zero discs",["Rest each motor's back flat on the bench.","Press one disc on each shaft, with its tab toward the board.","Turn each one round once. The tab must pass through the slot and touch nothing."],
  [m('altimeter.zero_disc','altimeter.needle_motor',F,up=F,by="press"),m('altimeter.index_disc','altimeter.index_motor',F,by="press")]),
 s("Altimeter: stack the motor boards",["Lay the front board on the back of the front section, with its flat at the bottom.","Plug the middle board onto it. Look from the side: every pin must be in.","Leave the rear board off for now. The index's motor needs the bench behind it."],
  [m('altimeter.needle_board','altimeter.rear',B,up=B),m('altimeter.index_board','altimeter.needle_board',B)]),
 s("Altimeter: fit the gear and sleeve",["Stand the back of the index's motor on the bench, front up.","Put the black gear's long hub down through the hole below the center of the front board. Turn it until its notch drops over the rib in the disc behind, then press it on.","The gear turns above the front disc and must not touch it.","Lower the white sleeve over the center shaft until the gears mesh."],
  [m('altimeter.index_drive','altimeter.index_motor',F,up=F,by="press"),m('altimeter.sleeve','altimeter.rear',F)]),
 s("Altimeter: fit the white ring and dial",["Lay the white deflection ring in round the LEDs, slope toward you, with its gaps at the sides. Fix it with three small drops of glue under its rim.","Lay the dial on the ten posts, with its notch on the key at the bottom. The hole in the dial guides the sleeve."],
  [m('altimeter.deflector','altimeter.rear',F,up=F,glue=True),m('altimeter.dial','altimeter.rear',F)]),
 s("Altimeter: press on index and needle",["Turn the index's motor until its tab is in the middle of the back sensor's slot. Point the index straight down at 0 and press it on.",
   "The needle's motor needs backing too. There is about 8.4 mm between it and the middle board. Slide a stack of card or wood that fits snugly in from the top, away from the gear. This is not tried yet, so press gently.",
   "Slide the needle's hub down the sleeve and turn it until its notch drops over the rib in the disc. Press it on, and take the packing out.","Run the pointers past each other. About 0.9 mm of air should show between them."],
  [m('altimeter.index','altimeter.sleeve',F,up=F,by="press"),m('altimeter.needle','altimeter.zero_disc',F,by="press")]),
 front(a,"Altimeter"),
 s("Altimeter: leave the jumper off",["Take the cap OFF the 2-pin jumper beside the connector on the rear board. Off means two motor boards, which is what this gauge has.","The case covers the jumper, so you can't reach it later. The stand-in board in the model doesn't show it."],show=['altimeter.main_board']),
 s("Altimeter: plug on the rear board",["Line up all three pin rows, with the connector at the bottom rear. Check them before you push: a board one pin off, or turned round, puts 12 V on the wrong pins.","Push it on. Look from the side: every pin is in, and none shows beside a socket."],
  [m('altimeter.main_board','altimeter.index_board',B,up=B)]),
 s("Altimeter: test it before you close it",["Plug the cable in for now and switch on the power.","Look for the three small power lights, the 8 red LEDs, and both pointers turning all the way round without touching.","Come up to each zero sensor ten times from the same side. The pointer should stop at the same place. Do it with the red LEDs off, and again at full brightness.","Unplug the cable again. The case won't go on over it."],show=['altimeter.main_board','altimeter.needle','altimeter.index','altimeter.zero_sensors']),
 lower(a,"Altimeter",["The middle board's edge has a groove of its own."]),
 upper(a,"Altimeter",'40 mm'),
 s("Stack the three panel layers",["Lay the white layer on the black one, and the engraving sheet on top with its black side up.","The big hole and the four screw holes must line up through all three."],
  [m('panel_white','panel_back',F,up=F),m('panel_face','panel_white',F)]),
 mount(c,"Cabin",0), mount(a,"Altimeter",0),
 s("Take a gauge out again",["Unplug the cable. Take out the four front screws, and the gauge comes out backward in one piece.","Four screws at the back open the case, upper half first. The boards then unplug.","The pointers have to come off before a motor board can."],show=['cabin.rear','altimeter.rear']),
]
black=["front_section.part","case_lower.part","case_upper.part","alt_case_lower.part","alt_case_upper.part","bezel.part","cabin_bezel.part","motor_spacer.part","pin_spacer.part"]
tab={"title":"Build it","about":"Make the parts, then put either gauge together","show":"build","plain":True,"format":"4.161",
 "made":{"cabin":"none"},
 "cut":{"laser":{"sheet":["495 mm","265 mm"],"kerf":"0.15 mm"}},
 "buy":[
  {"name":"{material} sheet, 1/8 in, black","parts":["panel_back.part"],"count":"{sheets}","note":"For the back of the panel. An offcut will do.","inputs":["material = Black acrylic"]},
  {"name":"{material} sheet, 1/8 in, translucent white","parts":["panel_white.part"],"count":"{sheets}","note":"For the middle of the panel. An offcut will do.","inputs":["material = White acrylic"]},
  {"name":"{material} sheet, 1/16 in, black over white","parts":["panel_face.part","alt_dial.part","cabin_dial.part"],"count":"{sheets}","note":"Laser engraving stock, for: {parts}","inputs":["material = Two-ply acrylic"]},
  {"name":"{material} sheet, 1/16 in","parts":["window.part"],"count":"{sheets}","note":"An offcut will do, for: {parts}","inputs":["material = Clear acrylic"]},
  {"name":"{material} filament, black","parts":black,"note":"About {parts.mass as mass}, for: {parts}. Black keeps the light in.","inputs":["material = PETG"]},
  {"name":"{material} filament","parts":["bezel_band.part","light_guide.part"],"note":"About {parts.mass as mass}. It prints together with the black bezels and lower case halves, as the second color.","inputs":["material = Clear PETG"]},
  {"name":"{material} filament, for the lights","parts":["deflector.part","lit_ring.part"],"note":"About {parts.mass as mass}, for: {parts}. A plain bright white throws back the most light.","inputs":["material = White PETG"]},
  {"name":"{material} filament, white and black","parts":["index_sleeve.part","index_gear.part"],"note":"About {parts.mass as mass}. The sleeve is white and the motor's gear is black.","inputs":["material = PETG"]},
  {"name":"{material} filament, white and black","parts":["turn_needle.part","alt_needle.part","alt_index.part","hub_cover.part","mark_disc.part"],"note":"About {parts.mass as mass}. Needles in white. Zero discs, hub cover and the index in black, with the index's triangle in white.","inputs":["material = PLA"]},
  {"name":"Cabin gauge's two circuit boards, with their small parts","note":"Gauge Motor Board and Gauge Main Board 0.1.0, made from their KiCad files"},
  {"name":"Altimeter's three circuit boards","parts":["stack_motor_board.part","stack_index_board.part","stack_main_board.part"],"note":"The model has plain stand-ins. The front and rear boards are the cabin gauge's designs. The middle one isn't drawn yet."},
  {"name":"Jumper cap, 2.54 mm","note":"For the cabin gauge's rear board. The altimeter goes without."},
  {"name":"Solder"},{"name":"Super glue, gel"},
  {"name":"Card or thin wood","note":"To back the altimeter's needle motor while you press, and a {cabin.needle.lift as length:1} slip for the cabin needle"}],
 "tools":["Laser cutter","3D printer","Soldering iron","Long cross-head screwdriver, 6 mm across at most","Flush cutters","Calipers","Multimeter"],
 "inputs":["cabin.rear.stack_t = 7.9375 mm","altimeter.rear.stack_t = 7.9375 mm","cabin.bezel.panel_screw_d = 3.4 mm" if False else "cabin.rear.bezel_screw_d = 3 mm","altimeter.bezel.screw_d = 3 mm"],
 "before":[
  {"title":"Measure your real parts first","note":"The connector, sockets, headers and inserts are drawn at their usual sizes. Measure yours before you print the cases.\nMeasure the boards too. The model takes them as 1.6 mm thick.\nThe inserts are M3 x 3 mm long, 4.2 mm across, for 4.0 mm holes. That hole size has been tried and works."},
  {"title":"Print a lower half first","note":"Its lip, screw holes and connector opening are the tightest fits. Print the matching upper half next and try the lip before you print the rest.\nWalls, infill and layers can stay at your slicer's defaults."},
  {"title":"Test your engraving sheet","note":"The dials are lit from behind. Engrave a few marks on a scrap and hold a red LED behind it in the dark, 8 mm away for the cabin dial and 12 mm for the altimeter.\nThe marks should glow evenly while the black stays black."}],
 "making":[
  {"parts":["case_lower.part","alt_case_lower.part","light_guide.part"],"steps":[{"title":"Print the lower halves","note":"Black, with clear as the second color. Stand each on its closed back.\nThe clear windows, numbers and rods print in place. No supports.","do":"printer_3d"}]},
  {"parts":["bezel.part","cabin_bezel.part","bezel_band.part"],"steps":[{"title":"Print the bezels face down","note":"Black, changing to clear for the last part of the skirt. No supports.\nThe skirt's wall is only 0.7 mm, so handle it gently.","do":"printer_3d"}]},
  {"parts":["panel_face.part"],"steps":[{"title":"Cut the panel's face","note":"Black side up. Cut the blue holes first, then the red outline.\nThis is a plain piece of panel to try the gauges in, with no writing.","do":"laser_cutter"}]},
  {"parts":["cabin_dial.part","alt_dial.part"],"inputs":["method = laser"],"steps":[{"title":"Engrave the dials","note":"Black side up, with the film off. Engrave the filled shapes until the white shows.\nLeave the sheet where it is for the cutting.","do":{"tool":"laser_engraver","on":"legend"}},{"title":"Cut them out","note":"Cut the blue holes first, then the red outline.","do":"laser_cutter"}]}],
 "flexible":["cabin.light","altimeter.light"],
 "steps":steps}
json.dump(tab,open(P+'build_it.tab.txt','w'),indent=1,ensure_ascii=False)
print(len(steps))
