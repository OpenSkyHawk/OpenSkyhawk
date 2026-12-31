E=[("\\nTurn the right gauge's needle to its low stop by hand while the power is off, since it doesn't find its own zero.",""),
("\\nThe right gauge doesn't find its zero by itself, so expect to set its needle again at the first power-up.",""),
("\\nThe three encoders' push buttons do nothing yet. They are wired for a later firmware version.","\\nPress each encoder's knob too. On the controls panel, the top one flips the taxi light switch and the lower one the UHF radio's squelch switch. On the ShiftBus panel, it holds in the ASN-41 latitude knob's button."),
("The left and middle gauges find zero at their stops when they start. The right one, marked 595, takes wherever its needle is as zero. ","All three gauges run to their low stops when they start, to find zero. ")]
for f,n in(('full_build.json',4),('cad-74f0/project/build_it.tab.txt',3),('p2_gauges_only/build_it.tab.txt',1)):
    s=open(f).read(); c=0
    for a,b in E: c+=s.count(a); s=s.replace(a,b)
    assert c==n,(f,c); open(f,'w').write(s)
