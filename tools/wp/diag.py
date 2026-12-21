import dom, sys
P='/home/coder/resves-preview/'
PAIRS=[('index.html','pt/index.html'),('private-offices/index.html','pt/escritorios-privados/index.html'),('the-space/index.html','pt/o-espaco/index.html'),('membership/index.html','pt/planos/index.html'),('about/index.html','pt/sobre-nos/index.html'),('contact/index.html','pt/contacto/index.html'),('privacy-policy/index.html','pt/politica-de-privacidade/index.html'),('thank-you/quote/index.html','pt/obrigado/proposta/index.html'),('blog/index.html','pt/blog/index.html')]
def sig(n): return (n.tag, tuple(sorted(c for c in n.classes)))
def walk(a,b,path,out):
    ea,eb=a.elements(),b.elements()
    if [sig(x) for x in ea]!=[sig(x) for x in eb]:
        out['struct'].append((path, len(ea), len(eb))); return
    ta=[t.text.strip() for t in a.children if t.tag is None and t.text.strip()]
    tb=[t.text.strip() for t in b.children if t.tag is None and t.text.strip()]
    if ta!=tb: out['text']+=1
    for k in set(a.attrs)|set(b.attrs):
        if a.get(k)!=b.get(k): out['attr'].add(k)
    for x,y in zip(ea,eb): walk(x,y,path+'>'+x.tag+('.'+x.classes[0] if x.classes else ''),out)
for en,pt in PAIRS:
    A=dom.parse(open(P+en).read()); B=dom.parse(open(P+pt).read())
    ma,mb=A.one('body'),B.one('body')
    print('==',en)
    for x,y in zip(ma.elements(),mb.elements()):
        out={'struct':[],'text':0,'attr':set()}
        walk(x,y,x.tag,out)
        lab=x.tag+'.'+(x.classes[0] if x.classes else '')+'#'+(x.get('id') or '')
        print('  ',lab[:40].ljust(40),'textdiff',out['text'],'attrs',sorted(out['attr'])[:8],'STRUCT',out['struct'][:3])
        if x.tag=='main':
            for xx,yy in zip(x.elements(),y.elements()):
                out={'struct':[],'text':0,'attr':set()}; walk(xx,yy,xx.tag,out)
                print('     ',(xx.tag+'.'+(xx.classes[1] if len(xx.classes)>1 else xx.classes[0] if xx.classes else '')).ljust(30),'t',out['text'],'a',sorted(out['attr'])[:6],'S',out['struct'][:2])
