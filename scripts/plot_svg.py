"""SVG drawing commands for the study design and aggregate results, in print points."""

import csv
from math import hypot
from xml.sax.saxutils import escape

INK='#152838'
LIGHT='#D4DEE4'
PALE='#EDF2F5'
BLUE='#005E83'
RUST='#A24516'


class Plot:
    def __init__(self,height):
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="345pt" height="{height}pt" viewBox="0 0 345 {height}">',f'<rect width="345" height="{height}" fill="white"/>']
    def label(self,x,y,msg,sz=7,b=False,colour=INK,anchor='l'):
        msg=str(msg)
        align={'l':'start','m':'middle','r':'end'}[anchor]
        self.svg.append(f'<text x="{x}" y="{y+.34*sz}" text-anchor="{align}" font-family="Arial" font-size="{sz}" font-weight="{700 if b else 400}" fill="{colour}">{escape(msg)}</text>')
    def rect(self,x,y,r,t,c):
        self.svg.append(f'<rect x="{x}" y="{y}" width="{r-x}" height="{t-y}" fill="{c}"/>')
    def line(self,x,y,r,t,c=LIGHT,width=.5):
        self.svg.append(f'<line x1="{x}" x2="{r}" y1="{y}" y2="{t}" stroke="{c}" stroke-width="{width}"/>')
    def symbol(self,x,y,k):
        color=[BLUE,RUST,'#4D4856',INK][k]
        if k==0:
            self.svg.append(f'<circle cx="{x}" cy="{y}" r="1.48" fill="{color}"/>')
            return
        d=[None,[(-1.44,-1.44),(1.44,-1.44),(1.44,1.44),(-1.44,1.44)],[(0,-1.8),(-1.85,1.43),(1.85,1.43)],[(0,-2.2),(2.2,0),(0,2.2),(-2.2,0)]][k]
        pts=[(x+a,y+b) for a,b in d]
        self.svg.append('<polygon fill="'+color+'" points="'+' '.join(f'{a},{b}' for a,b in pts)+'"/>')
    def save(self,output,name):
        (output/(name+'.svg')).write_text('\n'.join(self.svg+['</svg>'])+'\n',encoding='utf8',newline='\n')


def arrow(g,x,y,r,t,c=INK):
    g.line(x,y,r,t,c,.88)
    length=hypot(r-x,t-y)
    dx,dy=(r-x)/length,(t-y)/length
    for sign in [-1,1]:
        g.line(r,t,r-3*dx+sign*1.9*dy,t-3*dy-sign*1.9*dx,c,.88)

def overview(output):
    g=Plot(155)
    def card(l,t,r,b,h,body,fg=BLUE,bg=PALE):
        g.rect(l,t,r,b,bg)
        g.rect(l,t,l+1.7,b,fg)
        g.label(l+6,t+8,h,8.25,True,fg)
        for k,line in enumerate(body):
            g.label(l+6,t+19+k*9.2,line,7.7)
    card(0,1,85,91,'Recorded inputs',['Height','Waist girth','Upper-arm girth','Recorded sex'])
    g.line(6,57,79,57,'#ADBFCA')
    for i,msg in enumerate(['1,000 for training','300 for evaluation','Reused in checks']):
        g.label(6,65+9*i,msg,7.65,i<2)
    card(102,1,204,30,'Direct route',['Use all four inputs'])
    card(102,40,204,91,'Synthetic route',['Fit the original mesh','Build alternatives','Render binary masks'])
    card(221,1,335,30,'Numerical predictor',['Multilayer perceptron'])
    card(221,40,335,91,'Visual predictor + sex',['M0   Original only','M1   Add reconstructions','M2   Add agreement loss'])
    for y in (16,65):
        arrow(g,85,y,101,y);arrow(g,204,y,220,y)
    card(0,111,158,153,'Recorded DXA body fat',['Training labels for both routes','Test labels after prediction freeze'],RUST,'#F8F0E9')
    card(176,111,345,153,'Training and evaluation',['Fit to training labels. Score test error','and measure spread across shapes.'],INK,'#EFF1F3')
    arrow(g,158,132,175,132,RUST)
    g.line(283,91,283,100,INK,.88)
    g.line(283,100,215,100,INK,.88)
    arrow(g,215,100,215,110)
    # Both predictors feed the training and evaluation box.
    g.line(335,15,344,15,INK,.88)
    g.line(344,15,344,100,INK,.88)
    g.line(344,100,283,100,INK,.88)
    g.save(output,'overview')

def joint(output,profile):
    with profile.open(encoding='utf-8') as f:
        data={(r['endpoint'],int(r['n'])):r for r in csv.DictReader(f)}
    g=Plot(125)
    for l,txt in [(1,'Participants'),(150,'M1'),(180,'M2'),(268,'M2 − M1 [95% interval]')]:
        g.label(l,6,txt,7.9,True,anchor='l' if l==1 else 'm')
    def val(x,sign=False):
        return format(float(x),'+.3f' if sign else '.3f').replace('-','−')
    for index,(endpoint,name,lo,hi) in enumerate([('nuisance','Omitted shift (pp)',-.85,.06),('absolute_slope','Absolute slope (pp/cm)',-.02,.05)]):
        t=14+index*55
        col=BLUE if index==0 else RUST
        g.rect(0,t,345,t+13,PALE if index==0 else '#F7EFEA')
        g.label(2,t+6.4,name,8.25,True,col)
        def X(x):return 205+(x-lo)/(hi-lo)*133
        for v in ([-.8,-.6,-.4,-.2,0] if not index else [-.02,0,.02,.04]):
            g.label(X(v),t+6.4,format(v,'g').replace('-','−'),7.55,False,col,'m')
            g.line(X(v),t+14,X(v),t+48,INK if not v else LIGHT,.7 if not v else .35)
        for j,(n,lab) in enumerate([(282,'Joint sample'),(65,'No rise in crossing count')]):
            r=data[endpoint,n]
            y=t+23+j*17
            g.label(2,y,f'{lab} (n = {n})',8,j==0)
            for x,k in [(150,'M1'),(180,'M2')]:
                g.label(x,y,val(r[k]),8.1,j==0,anchor='m')
            a,m,b=[X(float(r[k])) for k in ('lo','delta','hi')]
            assert 204<=a<=m<=b<=339
            g.line(a,y,b,y,col,1.1)
            for x in [a,b]:g.line(x,y-2.7,x,y+2.7,col,.9)
            g.symbol(m,y,3 if j==0 else 1)
    g.save(output,'selectivity')
