from run_case import run,r
import csv,json
dirs={'1':6,'2':2,'3':10,'4':4,'5':0,'6':8,'7':5,'8':1,'9':9}
def motion(seq,button,start=30,step=4):
 out=[[start+i*step,step,dirs[d]] for i,d in enumerate(seq)]
 out[-1][1]=6;out[-1][2]|=button
 return out
cases=[]
def add(name,ch,seq,button,gap=40,charge=False):
 inp=motion(seq,button)
 if charge:inp=[[20,90,dirs[seq[0]]],[111,8,dirs[seq[-1]]|button]]
 cases.append(dict(name=name,state=f'char_{ch:02x}',frames=600,energy=True,x1=350,x2=350+gap,inputs=inp,snapshots=False,freeze_timer=True))
specs=[
 (0,'trigger','236','AC',60,False),(0,'crow','623','AC',35,False),(0,'minute','214','BD',50,False),
 (2,'raijin','236','AC',45,False),(2,'iai','236','BD',40,False),(2,'vacuum','214','AC',35,False),(2,'inazuma','623','BD',35,False),
 (9,'ryugeki','46','AC',70,True),(9,'hien','46','BD',40,True),(9,'renbu','28','AC',0,True),(9,'ryuzan','28','BD',35,True),
 (11,'kooh','236','AC',70,False),(11,'hien','16','BD',45,True),(11,'shoran','63214','BD',40,False),(11,'moko','214','AC',35,False),(11,'zanretsu','646','AC',35,False),
 (14,'gatling','46','AC',35,True),(14,'argentine','41236','BD',0,False),(14,'mount','41236','AC',0,False),(14,'napalm','623','AC',0,False),(14,'franken','623','BD',35,False),
 (20,'venom','236','BD',70,False),(20,'rose','623','AC',35,False),(20,'tornado','623','BD',35,False),(20,'mirage','63214','AC',35,False),(20,'trap','63214','BD',35,False),(20,'miragedance','41236','AC',0,False),
 (21,'spinfall','236','AC',35,False),(21,'straight','46','BD',55,True),(21,'vertical','623','BD',35,False),
 (25,'ironball','46','AC',55,True),(25,'throw','632146','AC',0,False),
 (26,'tornado','28','AC',35,True),(26,'flying','28','BD',45,True),(26,'thrust','46','AC',55,True),(26,'flip','214','AC',40,False),(26,'sorrow','623','BD',35,False),
 (27,'crescent','214','BD',35,False),(27,'airblast','214','AC',35,False),(27,'sand','28','AC',35,True),
 (28,'oni','623','AC',35,False),(28,'koma','421','BD',35,False),(28,'75','236','BD',35,False),(28,'轹铁','63214','BD',35,False),(28,'aragami','236','AC',35,False),(28,'kototsuki','63214','AC',45,False),
 (30,'oni','623','AC',35,False),(30,'kototsuki','63214','BD',45,False),(30,'aoi_first','214','AC',35,False),(30,'kuzu','632146','AC',0,False),(30,'yami','236','AC',70,False),
 (31,'machinegun','41236','AC',35,False),(31,'dash','46','AC',55,True),(31,'upper','623','AC',35,False),
 (32,'flying','63214','BD',45,False),(32,'red','623','AC',35,False),(32,'zan','236','AC',35,False),(32,'hair','236','BD',45,False),
 (33,'shoyo','236','AC',35,False),(33,'kyugetsu','63214','BD',35,False),
 (34,'breath','236','AC',40,False),(34,'crow','623','AC',35,False),(34,'reflect','214','AC',55,False)]
buttons={'A':16,'B':32,'C':64,'D':128}
for ch,name,seq,bs,gap,charge in specs:
 for b in bs:add(f'special_{ch:02x}_{name}_{b}',ch,seq,buttons[b],gap,charge)
results=[]
for filename,names in [('super-results.json',['k_dash_chain_normal','k_dash_chain_max','jhun_phoenix_normal']),('mechanism-results.json',['clark_max_commit_trace','seth_seven_counter_normal_85'])]:
 for original in json.loads((r/filename).read_text(encoding='utf8')):
  if original['case'] in names:
   c=original['config'].copy();c['name']='video_'+c['name'];c['frames']=900;c['recording']=True;c['snapshots']=False;c['freeze_timer']=True;cases.append(c)
for original in json.loads((r/'super-results.json').read_text(encoding='utf8')):
 if original['case'].endswith('_max') and not original['case'].startswith(('mary_','seth_','clark_')):
  c=original['config'].copy();c['name']='extended_'+c['name'];c['frames']=1200;c['freeze_timer']=True;c['snapshots']=False;c['verify_program']=False;cases.insert(0,c)
def evaluate(c):
 out=run(c);rows=list(csv.DictReader((out/(c['name']+'.csv')).open()));v=rows[-1]
 changes=[dict(frame=x['frame'],score_bcd=x['score1'],hit_bcd=x['hit2'],hp2=x['hp2']) for i,x in enumerate(rows) if i and x['score1']!=rows[i-1]['score1']]
 result=dict(case=c['name'],character=int(rows[0]['p1char'],16),score_increment=int(v['score1'])-int(rows[0]['score1']),max_hit_bcd=max(int(x['hit2']) for x in rows if x['hit2'].isdigit()),hp2_final=int(v['hp2'],16),p1_final_state=v['p1state'],p2_final_state=v['p2state'],changes=changes,config=c,status='observed_attempt_requires_move_identity_review')
 return result
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=4) as pool:
 for result in pool.map(evaluate,cases):
  results.append(result);(r/'special-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
  print('RESULT',result['case'],result['score_increment'],result['max_hit_bcd'],result['hp2_final'],flush=True)
