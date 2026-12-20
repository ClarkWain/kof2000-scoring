from pathlib import Path
import json,csv,html
r=Path(__file__).parent
names={0:'K′',2:'红丸',9:'罗伯特',11:'坂崎琢磨',14:'克拉克',20:'King（琼）',21:'玛丽',25:'陈国汉',26:'蔡宝健',27:'全勋',28:'草薙京',30:'八神',31:'瓦妮莎',32:'麟',33:'塞斯',34:'库拉'}
allrows=[]
for name in ['super','followup','mechanism','special']:
 p=r/(name+'-results.json')
 if p.exists():allrows+=json.loads(p.read_text(encoding='utf8'))
by={x['case']:x for x in allrows}
selected=[
 (0,'连锁驱动','k_dash_chain_normal','extended_k_dash_chain_max','眼镜及乱舞均命中'),
 (2,'雷光拳','benimaru_raikou_normal','extended_benimaru_raikou_max','本次近距离命中'),
 (9,'龙虎乱舞','robert_ranbu_normal','extended_robert_ranbu_max','完整乱舞'),
 (11,'龙虎乱舞','takuma_ranbu_normal','extended_takuma_ranbu_max','完整乱舞'),
 (14,'终结阿根廷攻击','clark_argentine_long_normal','clark_argentine_long_max','等至摔投收尾结束'),
 (20,'幻象之舞','king_illusion_normal','extended_king_illusion_max','完整乱舞'),
 (21,'动感闪光','mary_dynamite_corrected_normal','mary_dynamite_corrected_max','更正输入后的完整流程'),
 (25,'铁球大压杀','chang_press_normal','extended_chang_press_max','MAX仅观测30；不宣称两段60可达'),
 (26,'凤凰脚','choi_phoenix_normal','extended_choi_phoenix_max','完整乱舞'),
 (27,'凤凰裂爪脚','jhun_phoenix_normal','extended_jhun_phoenix_max','多个独立攻击对象有效入账'),
 (28,'大蛇薙','kyo_orochinagi_normal','extended_kyo_orochinagi_max','MAX此处是释放火焰命中；贴身蓄力另观测30'),
 (30,'八稚女','iori_yaotome_normal','extended_iori_yaotome_max','完整乱舞'),
 (31,'猛击拳击手／冠军拳击手','vanessa_puncher_normal','extended_vanessa_puncher_max','普通名猛击；MAX名冠军；非另一超杀疯狂拳击手'),
 (32,'乱舞·毒蛾','lin_ranbu_normal','extended_lin_ranbu_max','完整乱舞'),
 (33,'胴取七闷杀','seth_seven_counter_normal_85','seth_seven_counter_max_85','对手攻击成功触发；造成伤害；0不是未触发样本'),
 (34,'钻石冰刃','kula_edge_normal','extended_kula_edge_max','独立冰刃对象均有效入账')]
def link(c):
 return 'runtime-validation/results/'+c+'/'+c+'.csv'
header=['人物','招式','普通基础分增量','MAX基础分增量','普通非零加分帧数','MAX非零加分帧数','本次普通最大HIT计数','本次MAX最大HIT计数','条件','普通证据','MAX证据']
table=[]
for ch,move,a,b,note in selected:
 if a not in by or b not in by:continue
 x,y=by[a],by[b]
 table.append([names[ch],move,x['score_increment'],y['score_increment'],len(x['changes']),len(y['changes']),x['max_hit_bcd'],y['max_hit_bcd'],note,link(a),link(b)])
with (r.parent/'16人代表超必杀-运行核对表.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(header);w.writerows(table)
summary=['16人代表超必杀：指定测试条件下的完整流程结果','注意：不是16人全招式表，也不是最大值排行榜。HIT记录值0表示本次计数器没有增加，不代表没有造成伤害。','人物 / 招式 / 普通 / MAX / 条件']
summary += [' / '.join(map(str,[x[0],x[1],x[2],x[3],x[8]])) for x in table]
summary+=['','C投/D投：本次32个完成流程中，麟D投20，其余31个10。','具体计数、时序与实验输入见CSV和原始日志。']
(r.parent/'16人代表超必杀-运行核对表.txt').write_text('\n'.join(summary),encoding='utf8')
def td(v):return '<td>'+html.escape(str(v))+'</td>'
h='''<!doctype html><meta charset="utf-8"><title>KOF2000计分证据目录</title><style>body{font:16px/1.6 system-ui;margin:40px;max-width:1500px;color:#18202d}table{border-collapse:collapse;width:100%;margin:20px 0}th,td{padding:8px;border:1px solid #ccd3df;text-align:left}th{background:#edf2fa}small{color:#596273}a{color:#1754aa}</style><h1>KOF2000计分证据目录</h1><p>2026-10-13。原ROM未改；调试条件包括角色、位置、能量、存档恢复和冻结计时。目标红丸。BIOS诊断适配的限制见 runtime-provenance.json。结算公式的子程序验证与双人招式运行观测分别列证。</p><p><b>本页完整保留实验尝试，未成功命中的0、输入失败和中途记录不能作为招式整招定值。</b>全招式/所有距离尚未穷尽。普通与MAX仅为对应案例，不代表所有招式都有MAX版。</p><h2>经过选择与复核的16人代表招式</h2><table><tr>'''+''.join('<th>'+v+'</th>' for v in header[:9])+ '<th>证据</th></tr>'
for row in table:
 h+='<tr>'+''.join(td(v) for v in row[:9])+'<td><a href="'+row[9]+'">普通</a> / <a href="'+row[10]+'">MAX</a></td></tr>'
h+='</table><h2>完整实验索引（包含无效与待审尝试）</h2><table><tr><th>用例</th><th>角色</th><th>观测增量</th><th>最大HIT计数</th><th>对方最终体力</th><th>逐帧/写入</th><th>审查提示</th></tr>'
for x in allrows:
 c=x['case'];note='测试尝试；须结合输入和动作身份判断'
 if c.startswith(('mary_dynamite_normal','mary_dynamite_max')):note='无效：输入错误，不是该招式零分'
 elif c.startswith('seth_seven') and ('counter' not in c or c.endswith('105')):note='未成功触发；不能用0作招式结论'
 elif c in ('clark_argentine_normal','clark_argentine_max'):note='中途420帧；以long版本为准'
 elif c=='lin_poison_normal':note='连按缺少中立帧；动作身份未通过，不是毒手功1分'
 elif c.startswith('throw_'):note='普通投完整流程；麟D20，其余10'
 elif c.startswith('extended_'):note='延长到1200帧；用于替代首批中途记录'
 elif x['score_increment']==0 and x['hp2_final']==102:note='未造成伤害；可能打空/输入失败/防御，不作零分招式结论'
 h+='<tr>'+''.join(td(v) for v in [c,names.get(x['character'],x['character']),x['score_increment'],x['max_hit_bcd'],x['hp2_final']])+f'<td><a href="{link(c)}">逐帧</a> / <a href="{link(c)[:-4]}-writes.csv">写入</a></td>'+td(note)+'</tr>'
h+='</table><p>四次字节写入属于一次BCD加法，不能当成四次加分。表中非零加分帧数按逐帧计数器变化统计，同帧若有多次提交应另看写入日志。</p>'
(r.parent/'计分验证证据目录.html').write_text(h,encoding='utf8')
print('attempts',len(allrows),'curated fighters',len(table))
