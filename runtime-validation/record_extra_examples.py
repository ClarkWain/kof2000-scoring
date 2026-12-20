from run_case import run,r
import json,csv
from concurrent.futures import ThreadPoolExecutor
src=json.loads((r/'mechanism-results.json').read_text(encoding='utf8'))
cases=[]
for x in src:
 if x['case'] in ('normal_stand_64','throw_32_128'):
  c=x['config'].copy();c.update(name='video_'+x['case'],frames=360,recording=True,snapshots=False);cases.append(c)
def record(c):
 out=run(c);a=list(csv.DictReader((out/(c['name']+'.csv')).open()));v=a[-1]
 return dict(case=c['name'],character=int(a[0]['p1char'],16),score_increment=int(v['score1'])-int(a[0]['score1']),max_hit_bcd=max(int(x['hit2']) for x in a if x['hit2'].isdigit()),hp2_final=int(v['hp2'],16),p1_final_state=v['p1state'],p2_final_state=v['p2state'],changes=[dict(frame=x['frame'],score_bcd=x['score1']) for i,x in enumerate(a) if i and x['score1']!=a[i-1]['score1']],config=c)
with ThreadPoolExecutor(max_workers=2) as p:
 results=list(p.map(record,cases))
(r/'video-extra-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print([(x['case'],x['score_increment']) for x in results])
