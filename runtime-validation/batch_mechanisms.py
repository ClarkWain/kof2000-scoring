from run_case import run,r
import json,csv
dirs={'1':6,'2':2,'3':10,'4':4,'5':0,'6':8,'7':5,'8':1,'9':9}
def motion(seq,btn,start=30,step=4):
 a=[[start+i*step,step,dirs[d]] for i,d in enumerate(seq)];a[-1][1]=6;a[-1][2]|=btn;return a
cases=[]
def add(name,ch,inputs,gap=40,**kw):
 c=dict(name=name,state=f'char_{ch:02x}',frames=900,energy=True,x1=350,x2=350+gap,inputs=inputs,snapshots=True,freeze_timer=True);c.update(kw);cases.append(c)
for btn,variant in [(16,'normal'),(80,'max')]:
 for t in (85,105):add('seth_seven_counter_'+variant+'_'+str(t),33,motion('2363214',btn),0,p2inputs=[[t,8,64]])
add('clark_max_commit_trace',14,motion('6321463214',80),24)
for gap in (100,160):
 for btn,variant in [(16,'normal'),(80,'max')]:add('k_dash_heat_far_'+variant+str(gap),0,motion('236236',btn),gap)
for btn in (16,64):
 add('iori_aoi_three_'+str(btn),30,motion('214',btn)+motion('214',btn,65)+motion('214',btn,95),35)
 add('k_dash_crow_follow_'+str(btn),0,motion('623',btn)+[[70,8,136]],35)
add('iori_projectile_guard',30,motion('236',16),80,p2mask=8)
add('iori_yaotome_guard',30,motion('2363214',16),40,p2mask=8)
add('iori_projectile_whiff',30,motion('236',16),80,p2inputs=[[35,5,1]])
for b in (16,32,64,128):
 add('normal_stand_'+str(b),0,[[30,6,b]],35)
 add('normal_crouch_'+str(b),0,[[20,40,2],[30,6,b]],35)
 add('normal_jump_'+str(b),0,[[20,5,9],[38,6,b]],60)
for ch in (0,2,9,11,14,20,21,25,26,27,28,30,31,32,33,34):
 for b in (64,128):add('throw_'+str(ch)+'_'+str(b),ch,[[30,6,b|8]],0)
results=[]
for c in cases:
 out=run(c);a=list(csv.DictReader((out/(c['name']+'.csv')).open()));v=a[-1]
 changes=[dict(frame=x['frame'],score_bcd=x['score1'],hit_bcd=x['hit2'],hp2=x['hp2']) for i,x in enumerate(a) if i and x['score1']!=a[i-1]['score1']]
 z=dict(case=c['name'],character=int(a[0]['p1char'],16),score_increment=int(v['score1'])-int(a[0]['score1']),max_hit_bcd=max(int(x['hit2']) for x in a if x['hit2'].isdigit()),hp2_final=int(v['hp2'],16),hp1_final=int(v['hp1'],16),p1_final_state=v['p1state'],p2_final_state=v['p2state'],changes=changes,config=c)
 results.append(z);(r/'mechanism-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8');print('RESULT',z['case'],z['score_increment'],z['max_hit_bcd'],z['hp2_final'],flush=True)
