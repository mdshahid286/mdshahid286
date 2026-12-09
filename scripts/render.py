"""Render one completely opaque dashboard from local artwork and metrics.json."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import datetime as dt, json, math, calendar
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'assets'; S=2; W=1024; H=1570
BG='#f6f0e8'; PAPER='#fbf6ee'; INK='#272c25'; MUT='#686b60'; C='#a46037'; G='#687c62'; BORDER='#ded4c7'; PALE='#eee3d4'
F='/usr/share/fonts/truetype/liberation/'
def font(n,serif=False,bold=False,italic=False):
    name=('LiberationSerif' if serif else 'LiberationSans')+'-'+('BoldItalic' if bold and italic else 'Bold' if bold else 'Italic' if italic else 'Regular')+'.ttf'
    try: return ImageFont.truetype(name,n*S)
    except OSError: return ImageFont.truetype(F+name,n*S)

def render(m, output):
    im=Image.new('RGB',(W*S,H*S),BG); d=ImageDraw.Draw(im)
    def coords(v): return tuple(round(x*S) for x in v)
    def txt(x,y,t,n=16,color=INK,serif=False,bold=False,anchor='la',italic=False):
        d.text(coords((x,y)),str(t),font=font(n,serif,bold,italic),fill=color,anchor=anchor)
    def line(a,b,color=BORDER,width=1): d.line(coords((*a,*b)),fill=color,width=width*S)
    def card(x,y,w,h):
        d.rounded_rectangle(coords((x+1,y+3,x+w+1,y+h+3)),radius=12*S,fill='#eae1d5')
        d.rounded_rectangle(coords((x,y,x+w,y+h)),radius=12*S,fill=PAPER,outline=BORDER,width=S)
    def paste(n,x,y,w=None,h=None):
        i=Image.open(A/n).convert('RGB'); w=w or i.width; h=h or round(i.height*w/i.width); im.paste(i.resize((w*S,h*S),Image.Resampling.LANCZOS),coords((x,y)))
    def section(y,title,right=''):
        txt(30,y,title,29,INK,True,True); x=30+d.textlength(title,font=font(29,True,True))/S+20
        line((x,y+19),(994 if not right else 730,y+19))
        if right: txt(994,y+13,right,12,MUT,anchor='ra')
    def val(k):
        v=m.get(k); return '—' if v is None else f'{v:,}'
    def metric(x,y,w,h,label,key,accent=C):
        card(x,y,w,h); d.rounded_rectangle(coords((x+14,y+15,x+36,y+20)),radius=2*S,fill=accent)
        txt(x+14,y+24,val(key),29,INK,True,True); txt(x+14,y+60,label,12,MUT)
    paste('hero.png',0,0,W,335)
    status='RUN ACTIONS TO LOAD METRICS' if not m.get('date') else ('PARTIAL DATA · ' if m.get('warnings') else 'GITHUB DATA · ')+m['date']
    section(348,'GitHub at a Glance',status)
    for i,(label,key) in enumerate([('Public repos','repos'),('Commits · 1 yr','commits'),('Pull requests · 1 yr','prs'),('Issues · 1 yr','issues'),('Stars received','stars'),('Followers','followers')]): metric(30+i*163,391,151,82,label,key)
    card(30,487,594,188); txt(45,499,'Contribution Activity',21,INK,True,True); txt(608,504,val('total')+' contributions',12,MUT,anchor='ra')
    days=m.get('days',{}); palette=['#e6e3d9','#c8d4b8','#9ab589','#648c60','#356044']
    if days:
        end=dt.date.fromisoformat(max(days)); start=end-dt.timedelta(days=364); start-=dt.timedelta(days=(start.weekday()+1)%7); mx=max(1,max(days.values())); month=None
        for i in range((end-start).days+1):
            date=start+dt.timedelta(days=i); col=i//7; row=i%7; x=89+col*9.65; y=542+row*13.2
            if row==0 and date.month!=month: txt(x,525,calendar.month_abbr[date.month],9,MUT); month=date.month
            n=days.get(date.isoformat())
            if n is not None:
                level=0 if n==0 else min(4,math.ceil(4*n/mx)); d.rounded_rectangle(coords((x,y,x+8,y+11)),radius=1*S,fill=palette[level])
        for row,l in ((1,'Mon'),(3,'Wed'),(5,'Fri')): txt(48,542+row*13.2,l,11,MUT)
        txt(443,645,'Less',10,MUT)
        for i,p in enumerate(palette): d.rectangle(coords((470+i*15,646,481+i*15,657)),fill=p)
        txt(549,645,'More',10,MUT)
    else:
        txt(327,568,'Contribution calendar not available yet',16,MUT,anchor='ma'); txt(327,594,'Run the GitHub Actions workflow to load actual activity.',12,MUT,anchor='ma')
    for y,k,l,a in [(487,'current','Current streak',C),(583,'longest','Longest streak · 1 yr',G)]:
        card(638,y,356,90); txt(654,y+12,l,14,MUT); txt(654,y+33,val(k)+(' days' if k in m else ''),32,INK,True,True)
        d.polygon([coords(p) for p in [(854,y+89),(884,y+67),(908,y+75),(939,y+47),(963,y+59),(993,y+34),(993,y+89)]],fill='#e6dfcf' if a==C else '#dce3d1')
    card(30,689,333,170); txt(45,700,'Most Used Languages',20,INK,True,True)
    langs=sorted(m.get('languages',{}).items(),key=lambda p:-p[1]); total=sum(v for _,v in langs)
    if total:
        entries=langs[:5]; rest=sum(v for _,v in langs[5:]); entries+= [('Other',rest)] if rest else []
        cols=[G,'#cc9d53','#a0af8c','#bc805a','#a9a396','#d1b8a0']; start=-90
        for i,(n,v) in enumerate(entries):
            end=start+360*v/total; d.pieslice(coords((48,735,153,840)),start,end,fill=cols[i]); start=end
            y=735+i*18; d.ellipse(coords((166,y+3,175,y+12)),fill=cols[i]); txt(181,y,n[:18],11); txt(350,y,f'{v/total:.1%}',11,MUT,anchor='ra')
        d.ellipse(coords((76,763,125,812)),fill=PAPER); txt(100,788,'CODE',10,G,bold=True,anchor='mm')
    else: txt(196,781,'Language data unavailable',13,MUT,anchor='mm')
    card(376,689,300,170); txt(392,700,'Repository Reach',20,INK,True,True)
    for i,(l,k) in enumerate([('Stars received','stars'),('Forks received','forks'),('Following','following')]):
        y=738+i*35; txt(392,y,l,14,MUT); txt(658,y-3,val(k),22,INK,True,True,anchor='ra'); line((392,y+26),(658,y+26))
    card(689,689,305,170); txt(705,700,'Activity & Milestones',20,INK,True,True)
    for i,(l,k) in enumerate([('PR reviews · 1 yr','reviews'),('Active days · 1 yr','active'),('Repos created · 1 yr','created')]):
        y=738+i*35; txt(705,y,l,14,MUT); txt(977,y-3,val(k),22,INK,True,True,anchor='ra'); line((705,y+26),(977,y+26))
    section(877,'Featured Projects','SELECTED WORK · LINKS BELOW')
    projects=[('SkillFlux','Career development platform','AI · Learning · Full-stack','skillflux.png'),('PharmaIntelliX','Pharmaceutical data analysis','Python · Data science','pharma.png'),('Course-craft','Course creation and learning tools','JavaScript · Education','course.png'),('Smart Fridge','Intelligent fridge management','JavaScript · Smart systems','fridge.png'),('Shafra','Habit tracking application','React · Firebase','shafra.png')]
    for i,(name,desc,tags,icon) in enumerate(projects):
        x=30+(i%3)*325; y=920+(i//3)*116; card(x,y,314,106); paste(icon,x+11,y+15,43,43)
        txt(x+65,y+12,name,22,INK,True,True); txt(x+65,y+42,desc,12,MUT)
        d.rounded_rectangle(coords((x+65,y+69,x+298,y+91)),radius=10*S,fill=PALE); txt(x+75,y+73,tags,12,INK)
    paste('mountain.png',680,1035,314,105)
    section(1151,'Tech Stack & Tools','ENGINEERING TOOLKIT')
    for i,(label,items) in enumerate([('Languages',['Python','Java','JavaScript']),('Full-stack',['React','Node.js','MongoDB','Firebase']),('AI / ML / Data',['LangChain','OpenAI API','Data analysis']),('Tools & Methods',['Git','GitHub','MERN','API integration'])]):
        x=30+i*244; card(x,1194,232,106); txt(x+13,1205,label,19,INK,True,True)
        for j,item in enumerate(items):
            xx=x+13+(j%2)*106; yy=1238+(j//2)*28; d.rounded_rectangle(coords((xx,yy,xx+101,yy+23)),radius=8*S,fill=PALE if i%2==0 else '#e4e8d9'); txt(xx+7,yy+5,item,12,INK)
    section(1320,'Highlights & Achievements','MEASURED · NOT GRADED')
    for i,(l,k) in enumerate([('Contributions · 1 yr','total'),('Active days · 1 yr','active'),('Longest streak · 1 yr','longest'),('Stars received','stars')]): metric(30+i*244,1363,232,78,l,k,G)
    card(30,1452,964,65); txt(512,1463,'Build thoughtfully. Engineer intelligently.',25,INK,True,True,anchor='ma',italic=True); txt(512,1494,'Turn ideas into useful systems.',17,G,True,anchor='ma',italic=True)
    paste('landscape.png',0,1514,1024,56)
    # Explicit labels: data may be incomplete; no fake chart or grade.
    im.save(output,optimize=True)
    return im

if __name__=='__main__':
    data=json.loads((A/'metrics.json').read_text()); render(data,A/'dashboard.png'); print('Rendered opaque dashboard.png')
