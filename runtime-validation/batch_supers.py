from run_case import run,r
import csv,json,hashlib
dirs={'1':6,'2':2,'3':10,'4':4,'5':0,'6':8,'7':5,'8':1,'9':9}
def motion(seq,button,start=30,step=4):
 out=[[start+i*step,step,dirs[d]] for i,d in enumerate(seq)]
 out[-1][1]=6;out[-1][2]|=button
 return out
cases=[
 ('kula_edge',0x22,'236236',16,80,80),
 ('jhun_phoenix',0x1b,'236236',32,160,40),
 ('benimaru_raikou',2,'236236',16,80,35),
 ('iori_yami_sogi',0x1e,'236236',16,None,40),
 ('iori_yaotome',0x1e,'2363214',16,80,40),
 ('k_dash_chain',0,'2363214',16,80,70),
 ('mary_dynamite',0x15,'2363214',32,160,35),
 ('chang_press',0x19,'236236',16,80,40),
 ('kyo_orochinagi',0x1c,'2141236',16,80,40),
 ('seth_seven',0x21,'2363214',16,80,30),
 ('robert_ranbu',9,'2363214',16,80,40),
 ('takuma_ranbu',11,'2363214',16,80,40),
 ('king_illusion',20,'2363214',32,160,40),
 ('choi_phoenix',26,'2363214',32,160,40),
 ('vanessa_puncher',31,'2141236',16,80,40),
 ('lin_ranbu',32,'2141236',16,80,40),
 ('clark_argentine',14,'6321463214',16,80,24),
]
results=[]
for name,ch,seq,button,maxbutton,gap in cases:
 for suffix,btn in [('normal',button),('max',maxbutton)]:
  if btn is None:continue
  c={'name':name+'_'+suffix,'state':f'char_{ch:02x}','frames':420,'energy':True,'x1':350,'x2':350+gap,'inputs':motion(seq,btn),'snapshots':True,'verify_program':name=='kula_edge' and suffix=='normal'}
  out=run(c)
  rows=list(csv.DictReader((out/(c['name']+'.csv')).open()))
  score=lambda x:int(x,16) # preserve packed BCD separately below
  last=rows[-1];raw=last['score1'];bcd=int(raw) if all(x in '0123456789' for x in raw) else None
  changes=[{'frame':v['frame'],'score_bcd':v['score1'],'hit_bcd':v['hit2'],'p1state':v['p1state'],'hp2':v['hp2']} for i,v in enumerate(rows) if i and v['score1']!=rows[i-1]['score1']]
  result={'case':c['name'],'character':int(rows[0]['p1char'],16),'score_increment':bcd-int(rows[0]['score1']),'max_hit_bcd':max(int(v['hit2']) for v in rows if v['hit2'].isdigit()),'hp2_final':int(last['hp2'],16),'changes':changes,'config':c}
  if c['verify_program']:
   actual=(out/(c['name']+'-program.bin')).read_bytes();expected=(r.parent/'program-be.bin').read_bytes()[:0x100000]
   result['fixed_program_exact_match']=actual==expected;result['fixed_program_sha256']=hashlib.sha256(actual).hexdigest()
  results.append(result);(r/'super-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
  print('RESULT',result['case'],result['score_increment'],'hits',result['max_hit_bcd'],'hp2',result['hp2_final'],flush=True)
