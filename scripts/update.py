"""Render original warm editorial SVG cards from GitHub data. Python standard library only."""
import os, json, urllib.request, urllib.error, datetime as dt, math, html, calendar
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'assets'; A.mkdir(exist_ok=True)
USER='mdshahid286'; C='#a55e35'; G='#647c62'; INK='#292d27'; MUT='#696d61'; BG='#f8f3ea'; BORDER='#ded4c6'; S='#efe6d8'; COLORS=['#637b64','#c18a58','#d3aa60','#9aa98a','#b97554','#bcb5a7']
def esc(x): return html.escape(str(x),quote=True)
def text(x,y,t,size=18,fill=INK,weight=400,serif=False,anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="{"Georgia, serif" if serif else "Arial, sans-serif"}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{esc(t)}</text>'
def rect(x,y,w,h,fill=BG,stroke=BORDER,r=13): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'
def line(x,y,x2,y2,color=BORDER): return f'<path d="M{x} {y}H{x2}" stroke="{color}"/>' if y==y2 else f'<path d="M{x} {y}L{x2} {y2}" stroke="{color}"/>'
def svg(name,w,h,s,label):
    (A/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}"><title>{esc(label)}</title>{s}</svg>',encoding='utf-8')
def header(title,sub=''):
    return text(20,34,title,26,INK,700,True)+text(980,33,sub,12,MUT,anchor='end')+line(20,47,980,47)
def fmt(v): return '—' if v is None else f'{v:,}' if isinstance(v,int) else str(v)
def api(path, token, payload=None):
    req=urllib.request.Request('https://api.github.com'+path,data=json.dumps(payload).encode() if payload else None,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'mdshahid286-profile-renderer','Content-Type':'application/json','X-GitHub-Api-Version':'2022-11-28'})
    with urllib.request.urlopen(req,timeout=35) as r: return json.load(r)
Q='''query($login:String!, $cursor:String){ user(login:$login){ createdAt followers{totalCount} following{totalCount} repositories(first:100,after:$cursor,privacy:PUBLIC,ownerAffiliations:OWNER){totalCount pageInfo{hasNextPage endCursor} nodes{name isFork stargazerCount forkCount languages(first:100,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}} contributionsCollection {totalCommitContributions totalIssueContributions totalPullRequestContributions totalPullRequestReviewContributions totalRepositoryContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}} } }'''
def fetch():
    token=os.environ['METRICS_TOKEN']; cursor=None; repos=[]
    while True:
        r=api('/graphql',token,{'query':Q,'variables':{'login':USER,'cursor':cursor}})
        if r.get('errors'): raise RuntimeError('GraphQL error: '+str(r['errors']))
        u=r['data']['user']; conn=u['repositories']; repos.extend(conn['nodes'])
        if not conn['pageInfo']['hasNextPage']: break
        cursor=conn['pageInfo']['endCursor']
    cc=u['contributionsCollection']; cal=cc['contributionCalendar']; days={d['date']:d['contributionCount'] for w in cal['weeks'] for d in w['contributionDays']}; langs=Counter()
    for r in repos:
        if not r['isFork']:
            for e in r['languages']['edges']: langs[e['node']['name']]+=e['size']
    traffic=None
    try: traffic=api('/repos/'+USER+'/'+USER+'/traffic/views',os.environ.get('TRAFFIC_TOKEN') or token)
    except (urllib.error.HTTPError,urllib.error.URLError,TimeoutError): pass
    return dict(repos=conn['totalCount'],followers=u['followers']['totalCount'],following=u['following']['totalCount'],stars=sum(r['stargazerCount'] for r in repos),forks=sum(r['forkCount'] for r in repos),commits=cc['totalCommitContributions'],prs=cc['totalPullRequestContributions'],issues=cc['totalIssueContributions'],reviews=cc['totalPullRequestReviewContributions'],created=cc['totalRepositoryContributions'],total=cal['totalContributions'],days=days,langs=dict(langs),traffic=traffic,joined=u['createdAt'][:10],updated=dt.datetime.now(dt.timezone.utc).strftime('%d %b %Y · UTC'),live=True)
def streaks(days):
    seq=sorted(days); longest=run=0; prev=None
    for d in seq:
        date=dt.date.fromisoformat(d)
        run=(run+1 if prev and date-prev==dt.timedelta(days=1) else 1) if days[d] else 0; longest=max(longest,run); prev=date
    if not seq: return None,None
    end=dt.date.fromisoformat(seq[-1]); today=dt.datetime.now(dt.timezone.utc).date()
    if today-end>dt.timedelta(days=1): return 0,longest
    if not days[seq[-1]]: end-=dt.timedelta(days=1)
    current=0
    while days.get(end.isoformat(),0)>0: current+=1; end-=dt.timedelta(days=1)
    return current,longest

def render(d):
    s=rect(0,0,1000,178,BG,'none',0)+header('GitHub at a Glance', 'UPDATED '+d['updated'] if d.get('live') else 'PUBLIC SNAPSHOT · RUN WORKFLOW TO REFRESH')
    labels=[('repos','Repositories'),('commits','Commits · 1 yr'),('prs','Pull requests · 1 yr'),('issues','Issues · 1 yr'),('stars','Stars received'),('followers','Followers')]
    for i,(key,label) in enumerate(labels):
        x=20+i*161; s+=rect(x,59,151,99,'#fbf7f0')+rect(x+13,72,22,5,C,C,2)+text(x+13,117,fmt(d.get(key)),30,INK,700,True)+text(x+13,139,label,12,MUT)
    svg('overview.svg',1000,178,s,'GitHub metrics: '+', '.join(label+' '+fmt(d.get(key)) for key,label in labels))
    days=d.get('days',{}); cur,longest=streaks(days); total=d.get('total'); s=rect(0,0,1000,251,BG,'none',0)+rect(20,10,623,230,'#fbf7f0')+text(37,39,'Contribution Activity',23,INK,700,True)+text(626,38,fmt(total)+' contributions · past year',12,MUT,anchor='end')
    if days:
        end=dt.date.fromisoformat(max(days)); start=end-dt.timedelta(days=364); start-=dt.timedelta(days=(start.weekday()+1)%7); maxv=max(days.values(),default=1); lastmonth=None
        for i in range((end-start).days+1):
            date=start+dt.timedelta(days=i); col=i//7; row=i%7; n=days.get(date.isoformat()); x=76+col*10.2; y=77+row*17
            if row==0 and date.month!=lastmonth: s+=text(x,66,calendar.month_abbr[date.month],9,MUT); lastmonth=date.month
            if n is not None: s+=rect(x,y,8.7,13,['#e7e3d8','#c7d3b5','#94b384','#65885d','#365f44'][0 if n==0 else min(4,max(1,math.ceil(4*n/max(1,maxv))))],'none',1.4)
        for row,label in [(1,'Mon'),(3,'Wed'),(5,'Fri')]: s+=text(37,87+row*17,label,10,MUT)
        s+=text(443,218,'Less',10,MUT)
        for i,col in enumerate(['#e7e3d8','#c7d3b5','#94b384','#65885d','#365f44']): s+=rect(474+i*16,207,13,13,col,'none',2)
        s+=text(560,218,'More',10,MUT)
    else: s+=text(331,133,'Calendar awaits first data refresh',17,MUT,anchor='middle')+text(331,158,'No sample contributions are displayed.',12,MUT,anchor='middle')
    for y,label,value,accent in [(10,'Current streak',cur,C),(129,'Longest streak · past year',longest,G)]:
        s+=rect(657,y,323,111,'#fbf7f0')+f'<path d="M658 {y+110} Q710 {y+74} 754 {y+93} T850 {y+78} T979 {y+57} V{y+110} Z" fill="{accent}" opacity=".12"/>'+text(678,y+35,label,15,MUT)+text(678,y+78,fmt(value)+(' days' if value is not None else ''),30,INK,700,True)
    svg('activity.svg',1000,251,s,'Contribution calendar, current streak '+fmt(cur)+', longest streak '+fmt(longest))
    s=rect(0,0,1000,257,BG,'none',0); langs=d.get('langs',{}); top=sorted(langs.items(),key=lambda x:-x[1]); denom=sum(langs.values()); entries=top[:5]; rest=sum(v for _,v in top[5:]); entries+= [('Other',rest)] if rest else []
    s+=rect(20,7,375,238,'#fbf7f0')+text(37,36,'Most Used Languages',21,INK,700,True)
    if denom:
        cx,cy,r=107,129,53; circ=2*math.pi*r; offset=0
        for i,(name,v) in enumerate(entries):
            seg=circ*v/denom; s+=f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{COLORS[i]}" stroke-width="21" stroke-dasharray="{seg:.2f} {circ-seg:.2f}" stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 {cx} {cy})"/>'; offset+=seg
            y=66+i*25; s+=rect(182,y-10,10,10,COLORS[i],'none',3)+text(199,y,name[:19],12,INK)+text(378,y,f'{v/denom:.1%}',12,MUT,anchor='end')
        s+=text(cx,134,'CODE',13,INK,700,anchor='middle')
    else: s+=text(207,131,'Awaiting repository language data',13,MUT,anchor='middle')
    s+=text(37,228,'Public, owned, non-fork repositories · by bytes',11,MUT)
    traffic=d.get('traffic'); s+=rect(407,7,276,238,'#fbf7f0')+text(425,36,'Profile Repo Views',20,INK,700,True)+text(425,82,fmt(traffic['count'] if traffic else None),32,INK,700,True)+text(425,103,'Last 14 days · README repository',11,MUT)
    if traffic and traffic.get('views'):
        vs=[v['count'] for v in traffic['views']]; mx=max(1,max(vs)); pts=[(425+i*239/max(1,len(vs)-1),194-v*65/mx) for i,v in enumerate(vs)]; p=' '.join(f'{x:.1f},{y:.1f}' for x,y in pts); s+=f'<polygon points="425,194 {p} {pts[-1][0]:.1f},194" fill="{G}" opacity=".16"/><polyline points="{p}" fill="none" stroke="{G}" stroke-width="2"/>'+text(425,226,fmt(traffic.get('uniques'))+' unique visitors',12,MUT)
    else: s+=text(425,160,'Traffic permission required',12,MUT)+text(425,179,'Not a public lifetime count',11,MUT)
    s+=rect(695,7,285,238,'#fbf7f0')+text(713,36,'Activity & Reach',21,INK,700,True)
    for i,(key,label) in enumerate([('forks','Forks received'),('reviews','PR reviews · 1 yr'),('following','Following'),('created','Repos created · 1 yr')]):
        y=75+i*41; s+=text(713,y,label,13,MUT)+text(963,y,fmt(d.get(key)),21,INK,700,True,anchor='end')+line(713,y+12,963,y+12)
    svg('analytics.svg',1000,257,s,'Language breakdown, profile repository views, forks, reviews and following')
    s=rect(0,0,1000,154,BG,'none',0)+header('Highlights & Milestones','PAST YEAR · PUBLIC ACTIVITY')
    for i,(label,value) in enumerate([('Contributions',total),('Active days',sum(v>0 for v in days.values()) if days else None),('Longest streak',longest),('Public repos',d.get('repos'))]):
        x=20+i*243; s+=rect(x,60,232,78,'#fbf7f0')+text(x+13,91,fmt(value),25,INK,700,True)+text(x+13,115,label,12,MUT)
    svg('highlights.svg',1000,154,s,'Highlights: '+fmt(total)+' contributions, '+fmt(longest)+' longest streak days')
if __name__=='__main__':
    import sys
    if '--initial' in sys.argv: render({'repos':15,'followers':5,'following':5,'updated':'05 Dec 2026','live':False})
    else: render(fetch())
