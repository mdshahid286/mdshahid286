"""Collect public GitHub data. Never substitute fake counts for inaccessible fields."""
import datetime as dt
import json
import os
import urllib.request
import urllib.error
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER = 'mdshahid286'
Q = '''query($login:String!, $from:DateTime!, $to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){totalCommitContributions totalIssueContributions totalPullRequestContributions totalPullRequestReviewContributions totalRepositoryContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'''

def request(path, token='', payload=None):
    headers={'Accept':'application/vnd.github+json','User-Agent':'profile-dashboard','X-GitHub-Api-Version':'2022-11-28'}
    if token: headers['Authorization']='Bearer '+token
    if payload is not None: headers['Content-Type']='application/json'
    req=urllib.request.Request('https://api.github.com'+path, headers=headers, data=json.dumps(payload).encode() if payload is not None else None)
    with urllib.request.urlopen(req, timeout=25) as res:
        data=json.load(res)
    if isinstance(data,dict) and data.get('errors'): raise RuntimeError('GitHub GraphQL returned errors')
    return data

def public(path, token):
    try: return request(path,token)
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
        if not token: raise
        return request(path)

def repositories(token):
    rows=[]; page=1
    while True:
        batch=public(f'/users/{USER}/repos?type=owner&per_page=100&page={page}',token)
        if not isinstance(batch,list): raise ValueError('Unexpected repository response')
        rows.extend(r for r in batch if not r.get('private') and r['owner']['login'].lower()==USER.lower())
        if len(batch)<100: return rows
        page+=1

def streaks(days, today):
    if not days: return None,None
    run=best=0; prior=None
    for key in sorted(days):
        d=dt.date.fromisoformat(key)
        run=(run+1 if prior and d-prior==dt.timedelta(days=1) else 1) if days[key]>0 else 0
        best=max(best,run); prior=d
    last=today
    if days.get(last.isoformat(),0)==0: last-=dt.timedelta(days=1)
    current=0
    while days.get(last.isoformat(),0)>0:
        current+=1; last-=dt.timedelta(days=1)
    return current,best

def collect(token, contribution_token=None, now=None):
    now=now or dt.datetime.now(dt.timezone.utc); today=now.date(); out={'date':today.isoformat(),'warnings':[]}
    try:
        u=public('/users/'+USER,token)
        out.update(repos=u['public_repos'],followers=u['followers'],following=u['following'],profile_date=today.isoformat())
    except Exception as e:
        out['warnings'].append('Profile counts unavailable: '+type(e).__name__)
    try:
        repos=repositories(token)
        out.update(repos=len(repos),stars=sum(r['stargazers_count'] for r in repos),forks=sum(r['forks_count'] for r in repos),repo_date=today.isoformat())
        langs=Counter(); failures=0
        for r in repos:
            if r['fork']: continue
            try: langs.update(public('/repos/'+r['full_name']+'/languages',token))
            except Exception: failures+=1
        if not failures: out['languages']=dict(langs)
        else: out['warnings'].append('Language data incomplete; chart withheld')
    except Exception as e:
        out['warnings'].append('Repository metrics unavailable: '+type(e).__name__)
    try:
        start=dt.datetime.combine(today-dt.timedelta(days=364),dt.time.min,dt.timezone.utc)
        result=request('/graphql',contribution_token or token,{'query':Q,'variables':{'login':USER,'from':start.isoformat(),'to':now.isoformat()}})
        c=result['data']['user']['contributionsCollection']; cal=c['contributionCalendar']
        days={d['date']:d['contributionCount'] for w in cal['weeks'] for d in w['contributionDays'] if start.date().isoformat()<=d['date']<=today.isoformat()}
        if not days: raise ValueError('No calendar dates returned')
        cur,best=streaks(days,today)
        out.update(commits=c['totalCommitContributions'],prs=c['totalPullRequestContributions'],issues=c['totalIssueContributions'],reviews=c['totalPullRequestReviewContributions'],created=c['totalRepositoryContributions'],total=cal['totalContributions'],days=days,current=cur,longest=best,active=sum(n>0 for n in days.values()),contribution_date=today.isoformat())
    except Exception as e:
        out['warnings'].append('Contribution data unavailable: '+type(e).__name__)
    return out

def main():
    path=ROOT/'assets'/'metrics.json'
    data=collect(os.environ.get('GITHUB_TOKEN',''),os.environ.get('PROFILE_METRICS_TOKEN') or None)
    if not any(k in data for k in ('profile_date','repo_date','contribution_date')):
        raise SystemExit('All GitHub requests failed; existing dashboard preserved.')
    for warning in data['warnings']: print('::warning::'+warning)
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print('Metrics fetched. Available groups:',', '.join(k for k in ('profile_date','repo_date','contribution_date') if k in data))

if __name__=='__main__': main()
