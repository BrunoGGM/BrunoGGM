import datetime as dt,json,os,urllib.request as u
from pathlib import Path
from xml.sax.saxutils import escape
today=dt.datetime.now(dt.timezone.utc).date()
def api(q):
 req=u.Request('https://api.github.com/graphql',json.dumps(dict(query=q)).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
 with u.urlopen(req,timeout=40) as res:r=json.load(res)
 if r.get('errors'):raise RuntimeError(r['errors'])
 return r['data']['user']
def render(values,note):
 s='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="222" viewBox="0 0 1000 222"><rect width="1000" height="222" fill="#162c39"/><rect x="28" y="2" width="945" height="194" rx="8" fill="#101923" stroke="#baa5ff"/><path fill="#baa5ff" d="M28 2h945v40H28z"/><g font-family="monospace" font-weight="bold">'
 def label(x,y,v,c,size,align='middle'):
  return f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{c}">{escape(str(v))}</text>'
 s+=label(45,29,'~/github/stats.monitor','#141727',17,'start')+label(940,29,'_ ×','#141727',17)
 for i,(v,k,c) in enumerate(zip(values,['Contributions','Current streak','Longest streak'],['#53efbe','#ff78ba','#ffcf62'])):
  x=185+i*315;s+=label(x,101,v,c,38)+label(x,134,k,'#e6edf3',17)
 s+=label(500,175,note,'#afc4d1',14)+'</g></svg>'
 Path("assets/stats").mkdir(parents=True,exist_ok=True)
 Path('assets/stats/activity.svg').write_text(s)
def count(days,end):
 run=best=0;d=min(days)
 while d<=end:
  run=run+1 if days.get(d) else 0;best=max(best,run);d+=dt.timedelta(days=1)
 return sum(days.values()),run,best
if __name__=='__main__':
 days={}
 for y in api('query {user(login:"BrunoGGM"){contributionsCollection{contributionYears}}}')['contributionsCollection']['contributionYears']:
  q='query {user(login:"BrunoGGM"){contributionsCollection(from:"YEAR-01-01T00:00:00Z",to:"YEAR-12-31T23:59:59Z"){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'.replace('YEAR',str(y))
  for week in api(q)['contributionsCollection']['contributionCalendar']['weeks']:
   for day in week['contributionDays']:
    d=dt.date.fromisoformat(day['date'])
    if d.year==y and d<=today:days[d]=day['contributionCount']
 total,current,best=count(days,today)
 render([f'{total:,}',str(current)+' d',str(best)+' d'],f'GitHub calendar · visible contributions · through {today} UTC')
