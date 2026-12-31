set -e
P=<scratch>; cd $P/cad-74f0/project
python3 $P/guide.py | tail -1; python3 $P/nostrip.py; python3 $P/units.py; python3 $P/joined.py; python3 $P/allwires.py; python3 $P/page/gen.py
sed -i '' 's/"format": "4.162"/"format": "4.163"/' build_it.tab.txt $P/p?_*only*/build_it.tab.txt
