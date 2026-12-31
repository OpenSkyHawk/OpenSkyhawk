const T=["Test registration","Test backlight","Try it","Build it","Editor"];const P=["","idea:","idea ","suggest:","tab:","#","suggest/","idea/"];
const want=["r30333402","r2070291276","r2519518796","r1641900431"];
const f={fnv:s=>{let h=0x811c9dc5;for(const c of Buffer.from(s)){h^=c;h=Math.imul(h,16777619)}return h>>>0},dj:s=>{let h=5381;for(const c of Buffer.from(s))h=(Math.imul(h,33)+c)>>>0;return h},dx:s=>{let h=5381;for(const c of Buffer.from(s))h=(Math.imul(h,33)^c)>>>0;return h},j:s=>{let h=0;for(const c of Buffer.from(s))h=(Math.imul(h,31)+c)>>>0;return h}};
for(const t of [...T,"try_it.tab.txt","build_it.tab.txt","try_it.tab","build_it.tab","project/try_it.tab.txt"])for(const p of P)for(const k in f){const r="r"+f[k](p+t);if(want.includes(r))console.log(k,JSON.stringify(p+t),r)}
