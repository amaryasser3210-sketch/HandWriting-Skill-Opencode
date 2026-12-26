#!/usr/bin/env python3
"""Render a UTF-8 text file to a PDF in the user's handwriting font."""
import argparse, random, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('input'); ap.add_argument('-o','--output',default='handwritten.pdf')
ap.add_argument('--font',default=str(Path(__file__).resolve().parent.parent/'assets'/'my-handwriting.otf'))
ap.add_argument('--size',type=float,default=11,help='capital height in points')
ap.add_argument('--seed',type=int,default=None)
ap.add_argument('--plain',action='store_true',help='no ruled lines')
a=ap.parse_args()
F=TTFont(a.font); gs=F.getGlyphSet(); cm=F.getBestCmap()
class P(BasePen):
    def __init__(s,p): super().__init__(gs); s.p=p
    def _moveTo(s,q): s.p.moveTo(*q)
    def _lineTo(s,q): s.p.lineTo(*q)
    def _curveToOne(s,q,r,t): s.p.curveTo(*q,*r,*t)
    def _closePath(s): s.p.close()
b=BoundsPen(gs); gs[cm[ord('H')]].draw(b); CAP=b.bounds[3]
W,H=A4; U=random.uniform
S={'=':(.6,[[(.05,.55),(.55,.57)],[(.05,.3),(.55,.32)]]),
'+':(.62,[[(.05,.42),(.57,.44)],[(.31,.7),(.3,.16)]]),
'×':(.55,[[(.08,.65),(.47,.2)],[(.47,.63),(.08,.2)]]),
'/':(.45,[[(.04,-.05),(.4,.98)]]),
'|':(.22,[[(.11,-.1),(.11,1.05)]]),
'>':(.6,[[(.08,.72),(.52,.45),(.08,.16)]]),
'%':(.75,[[(.1,.05),(.62,.95)],[(.15,.95),(.03,.82),(.15,.68),(.27,.82),(.15,.95)],[(.58,.32),(.46,.19),(.58,.05),(.7,.19),(.58,.32)]]),
'°':(.34,[[(.17,1.08),(.05,.96),(.17,.84),(.29,.96),(.17,1.08)]]),
'·':(.3,[[(.13,.42),(.16,.43)]]),
'√':(.65,[[(.02,.42),(.14,.48),(.27,.02),(.48,1.02),(.68,1.04)]]),
'α':(.72,[[(.66,.62),(.44,.14),(.24,.02),(.07,.2),(.1,.48),(.28,.62),(.46,.48),(.56,.12),(.68,.04)]]),
'Ω':(.85,[[(.05,.04),(.3,.05),(.14,.35),(.14,.72),(.42,.96),(.7,.74),(.7,.36),(.54,.05),(.8,.05)]])}
def glyph(c,ch,x,y,h,bold):
    sup = ch=='²'
    if sup: ch='2'; y+=h*.55; h*=.6
    c.saveState(); c.translate(x,y); c.rotate(U(-3,3))
    hh=h*U(.93,1.08)
    if ch in S:
        w,strokes=S[ch]; c.setLineWidth(h*(.13 if bold else .09)); c.setLineCap(1); c.setLineJoin(1)
        for st in strokes:
            pts=[((a+U(-.03,.03))*hh,(b_+U(-.03,.03))*hh) for a,b_ in st]
            p=c.beginPath(); p.moveTo(*pts[0])
            for q in pts[1:]: p.lineTo(*q)
            c.drawPath(p,fill=0,stroke=1)
        adv=w*hh
    else:
        g=cm[ord(ch)]; k=hh/CAP; p=c.beginPath(); gs[g].draw(P(p)); c.scale(k*U(.95,1.05),k)
        c.setLineWidth((28 if bold else 7))
        c.drawPath(p,fill=1,stroke=1,fillMode=1); adv=gs[g].width*k
    c.restoreState()
    return adv*(1.05 if sup else 1)
def wobble(c,x1,y1,x2,y2):
    p=c.beginPath(); p.moveTo(x1,y1+U(-1,1)); dx=x2-x1; dy=y2-y1
    p.curveTo(x1+dx*.33+U(-1,1),y1+dy*.33+U(-1.8,1.8),x1+dx*.66+U(-1,1),y1+dy*.66+U(-1.8,1.8),x2,y2+U(-1,1))
    c.drawPath(p,fill=0,stroke=1)

text=Path(a.input).read_text(encoding='utf-8-sig').expandtabs(4)
for k,v in {'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u2013':'-','\u2014':'-','\u2212':'-'}.items():
    if ord(k) not in cm: text=text.replace(k,v)
missing=sorted({ch for l in text.splitlines() for ch in l.lstrip('#').removeprefix('> ') if not ch.isspace() and ch not in S and ch!='\u00b2' and ord(ch) not in cm})
if missing: print('Warning, not in font, left as blank gaps:',' '.join(missing),file=sys.stderr)
random.seed(a.seed)
c=canvas.Canvas(a.output,pagesize=A4)
LH=a.size*2.1
def page():
    if not a.plain:
        c.setStrokeColorRGB(.74,.82,.92); c.setLineWidth(.5)
        y=H-62
        while y>40: c.line(30,y-3,W-30,y-3); y-=LH
        c.setStrokeColorRGB(.92,.6,.6); c.line(62,20,62,H-20)
def width(word,h):
    n=0
    for ch in word:
        if ch in S: n+=S[ch][0]*h
        elif ch=='\u00b2': n+=h*.5
        elif ord(ch) in cm: n+=gs[cm[ord(ch)]].width*h/CAP
        else: n+=h*.6
        n+=.5
    return n*1.08
page(); y=H-62
def newline():
    global y
    y-=LH
    if y<50: c.showPage(); page(); y=H-62
for line in text.splitlines():
    kind=''
    if line.startswith('#'): kind='h'; line=line.lstrip('#').strip()
    elif line.startswith('> '): kind='r'; line=line[2:]
    if not line.strip(): newline(); continue
    if kind=='h' and y<150: c.showPage(); page(); y=H-62
    base=a.size*U(.93,1.07); left=72+U(-3,6)+(24 if kind=='r' else 0)
    x=x0=left; slope=U(-.003,.004); ink=(.07,.11,.39)
    def finish():
        c.setStrokeColorRGB(*ink); c.setLineWidth(.8); end=(x-x0)*slope
        if kind=='r':
            l,rt,lo,hi=x0-7,x+2,y-6,y+base+5
            wobble(c,l,lo,rt,lo+end); wobble(c,rt,lo+end,rt,hi+end)
            wobble(c,rt,hi+end,l,hi); wobble(c,l,hi,l,lo)
        if kind=='h': wobble(c,x0,y-4,x-5,y-4+end)
    queue=line.split(' ')
    while queue:
        word=queue.pop(0); h=base*U(.91,1.09)
        if x+width(word,h)>W-35:
            if x>x0: finish(); newline(); x=x0; queue.insert(0,word); continue
            n=len(word)
            while n>1 and width(word[:n],h)>W-35-x0: n-=1
            if n<len(word): queue.insert(0,word[n:]); word=word[:n]
        wy=U(-1.3,1.3)
        for ch in word:
            c.setFillColorRGB(*ink); c.setStrokeColorRGB(*ink)
            if ch in S or ch=='\u00b2' or ord(ch) in cm:
                x+=glyph(c,ch,x,y+wy+(x-x0)*slope+U(-.45,.45),h,kind=='h')
            else: x+=h*.6
            x+=U(-.2,.7)
        x+=base*U(.45,.8)
    finish(); newline()
c.save()
print('Saved',a.output)
