import datetime as dt,json,os,urllib.request as u
from xml.sax.saxutils import escape
from profile_config import read_profile
from theme import ROOT, readable_text, resolve_theme
today=dt.datetime.now(dt.timezone.utc).date()
def api(query, variables):
 req=u.Request('https://api.github.com/graphql',json.dumps(dict(query=query, variables=variables)).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
 with u.urlopen(req,timeout=40) as res:r=json.load(res)
 if r.get('errors'):raise RuntimeError(r['errors'])
 user=r['data']['user']
 if user is None:raise RuntimeError("GitHub no encontró al usuario "+variables["login"])
 return user
def render(values,note,login):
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
 target=ROOT / 'assets/stats/activity.svg'
 target.parent.mkdir(parents=True,exist_ok=True)
 target.write_text(f'<!-- github: {login.lower()} -->\n'+s,encoding='utf-8')
def count(days,end):
 if not days:return 0,0,0
 run=best=0;d=min(days)
 while d<=end:
  run=run+1 if days.get(d) else 0;best=max(best,run);d+=dt.timedelta(days=1)
 return sum(days.values()),run,best
if __name__ == "__main__":
    login = read_profile()["profile"]["github"]
    years_query = """query($login: String!) {
      user(login: $login) { contributionsCollection { contributionYears } }
    }"""
    calendar_query = """query($login: String!, $start: DateTime!, $end: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $start, to: $end) {
          contributionCalendar { weeks { contributionDays { date contributionCount } } }
        }
      }
    }"""
    years = api(years_query, {"login": login})["contributionsCollection"]["contributionYears"]
    days = {}
    for year in years:
        variables = {
            "login": login,
            "start": f"{year}-01-01T00:00:00Z",
            "end": f"{year}-12-31T23:59:59Z",
        }
        calendar = api(calendar_query, variables)["contributionsCollection"]["contributionCalendar"]
        for week in calendar["weeks"]:
            for day in week["contributionDays"]:
                date = dt.date.fromisoformat(day["date"])
                if date.year == year and date <= today:
                    days[date] = day["contributionCount"]
    total, current, best = count(days, today)
    render([f"{total:,}", f"{current} d", f"{best} d"], f"GitHub calendar · visible contributions · through {today} UTC", login)
