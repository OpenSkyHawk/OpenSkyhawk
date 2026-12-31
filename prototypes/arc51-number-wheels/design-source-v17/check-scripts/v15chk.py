import re,sys
s=open('scripts/fliptie.py').read(); s=s[:s.index('for SRC in')].replace('radio-files-v13','radio-files-v15')
exec(s)
import os
for f in sorted(os.listdir(D)):
    if f.endswith('.3mf'): rep(f)
