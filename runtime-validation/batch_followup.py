from run_case import run,r
import csv,json
dirs={'1':6,'2':2,'3':10,'4':4,'5':0,'6':8,'7':5,'8':1,'9':9}
def motion(seq,button,start=30,step=4,hold=6):
 out=[[start+i*step,step,dirs[d]] for i,d in enumerate(seq)]
 out[-1][1]=hold;out[-1][2]|=button
 return out
cases=[]
def add(name,ch,seq,btn,gap=40,**kw):
 c=dict(name=name,state=f'char_{ch:02x}',frames=900,energy=True,x1=350,x2=350+gap,inputs=motion(seq,btn),snapshots=True,freeze_timer=True)
 c.update(kw);cases.append(c)
for suffix,btn in [('normal',32),('max',160)]:add('mary_dynamite_corrected_'+suffix,21,'236236',btn,35)
for suffix,btn in [('normal',16),('max',80)]:
 add('clark_argentine_long_'+suffix,14,'6321463214',btn,24)
 add('seth_seven_close_'+suffix,33,'2363214',btn,0)
for gap in (0,20,70,110):add('chang_press_max_gap'+str(gap),25,'236236',80,gap)
for gap in (0,20,70,110):add('kyo_max_hold_gap'+str(gap),28,'2141236',80,gap,inputs=motion('2141236',80,hold=90))
for name,ch,seq,btn,maxbtn,gap in [
 ('k_dash_heat',0,'236236',16,80,60),('benimaru_phantom',2,'236236',32,None,30),
 ('mary_rose',21,'2363214',16,None,35),('mary_typhoon',21,'6321463214',32,None,0),
 ('chang_rampage',25,'2363214',16,None,40),('chang_flight',25,'236236',32,None,40),
 ('seth_palm',33,'236236',16,None,35),('robert_haoh',9,'641236',16,None,70),
 ('robert_dragon',9,'236236',32,None,35),('takuma_haoh',11,'641236',16,None,70),
 ('takuma_kishin',11,'236236',16,None,0),('king_flash',20,'214214',32,None,35),
 ('choi_tornado',26,'6321463214',16,None,35),('vanessa_crazy',31,'236236',16,None,0),
 ('lin_shadow',32,'4123641236',32,None,35),('lin_poison',32,'222',80,None,35),
 ('clark_running',14,'4123641236',32,None,35),('kula_freeze',34,'6321463214',80,None,60)]:
 add(name+'_normal',ch,seq,btn,gap)
 if maxbtn:add(name+'_max',ch,seq,maxbtn,gap)
results=[]
for c in cases:
 out=run(c); rows=list(csv.DictReader((out/(c['name']+'.csv')).open()))
 changes=[{'frame':v['frame'],'score_bcd':v['score1'],'hit_bcd':v['hit2'],'p1state':v['p1state'],'hp2':v['hp2']} for i,v in enumerate(rows) if i and v['score1']!=rows[i-1]['score1']]
 v=rows[-1]
 result=dict(case=c['name'],character=int(rows[0]['p1char'],16),score_increment=int(v['score1'])-int(rows[0]['score1']),max_hit_bcd=max(int(v['hit2']) for v in rows if v['hit2'].isdigit()),hp2_final=int(v['hp2'],16),p1_final_state=v['p1state'],p2_final_state=v['p2state'],changes=changes,config=c)
 results.append(result);(r/'followup-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
 print('RESULT',result['case'],result['score_increment'],'hits',result['max_hit_bcd'],'hp2',result['hp2_final'],'states',v['p1state'],v['p2state'],flush=True)
