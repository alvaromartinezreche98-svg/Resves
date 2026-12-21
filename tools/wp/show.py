import dom,re,sys
import engine as E
page,sel=sys.argv[1],sys.argv[2]
f=E.PAGES[page][1 if '--pt' in sys.argv else 0]
r=dom.parse(open('/home/coder/resves-preview'+f+'index.html').read())
s=r.one('body').one(sel).outer
s=re.sub(r'<!--.*?-->','',s,flags=re.S); s=re.sub(r'\n\s*\n','\n',s)
s=re.sub(r'<svg\b[^>]*>.*?</svg>','<svg…/>',s,flags=re.S)
s=re.sub(r'(<span class="(sw|w|mw)"[^>]*>(<span[^>]*>)?[^<]*(</span>)?</span> ?){3,}','[W…]',s)
s=re.sub(r'[ \t]{2,}',' ',s)
print(s)
