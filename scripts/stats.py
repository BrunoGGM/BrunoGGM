import datetime as dt,json,os,sys,urllib.request as u
from pathlib import Path
from xml.sax.saxutils import escape
sys.path.insert(0,str(Path(__file__).resolve().parent))
from theme import readable_text, resolve_theme
today=dt.datetime.now(dt.timezone.utc).date()
def api(q):
 req=u.Request('https://api.github.com/graphql',json.dumps(dict(query=q)).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
 with u.urlopen(req,timeout=40) as res:r=json.load(res)
 if r.get('errors'):raise RuntimeError(r['errors'])
 return r['data']['user']
def render(values,note):
 palette=resolve_theme()
 c=palette['colors']
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="222" viewBox="0 0 1000 222"><rect width="1000" height="222" fill="{palette["desk"]}"/><rect x="28" y="2" width="945" height="194" rx="8" fill="{palette["panel"]}" stroke="{palette["border"]}"/><path fill="{c["color6"]}" d="M28 2h945v40H28z"/><g font-family="monospace" font-weight="bold">'
 def label(x,y,v,c,size,align='middle'):
  return f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{c}">{escape(str(v))}</text>'
 text=palette['ink']
 header_text=readable_text(c['color6'])
 s+=label(45,29,'~/github/stats.monitor',header_text,17,'start')+label(940,29,'_ ×',header_text,17)
 value_colors = [readable_text(palette['panel'])] * 3
 for i,(v,k,value_color) in enumerate(zip(values,['Contributions','Current streak','Longest streak'],value_colors)):
  x=185+i*315;s+=label(x,101,v,value_color,38)+label(x,134,k,text,17)
 note_color=readable_text(palette['panel'])
 s+=label(500,175,note,note_color,14)+'</g></svg>'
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
