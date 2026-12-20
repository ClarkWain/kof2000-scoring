from pathlib import Path
import subprocess,json,sys
r=Path(__file__).parent.resolve()
def lua(x):
 if x is None:return 'nil'
 if isinstance(x,bool):return str(x).lower()
 if isinstance(x,(int,float)):return str(x)
 if isinstance(x,str):return json.dumps(x.replace('\\','/'),ensure_ascii=False)
 if isinstance(x,list):return '{'+','.join(lua(v) for v in x)+'}'
 return '{'+','.join('['+lua(k)+']='+lua(v) for k,v in x.items())+'}'
def run(c):
 name=c['name'];out=r/'results'/name;out.mkdir(parents=True,exist_ok=True)
 c=dict(c, output=str(out/name))
 script=out/'case.lua';script.write_text('local CASE='+lua(c)+'\n'+(r/'case_harness.lua').read_text(encoding='utf8'),encoding='utf8')
 args=[str(r/'mame/mame.exe'),'kof2000n','-rompath',str(r/'roms'),'-bios','euro','-video','none','-sound','none','-nothrottle','-skip_gameinfo','-autoboot_delay','0','-autoboot_script',str(script),'-state',c.get('state','baseline.sta'),'-snapshot_directory',str(out),'-seconds_to_run','90']
 args += ['-nvram_directory',str(out/'nvram'),'-cfg_directory',str(out/'cfg'),'-diff_directory',str(out/'diff')]
 with (out/'stdout.txt').open('w',encoding='utf8') as f:
  p=subprocess.run(args,cwd=r/'mame',stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=60)
 print(name,'exit',p.returncode)
 print((out/'stdout.txt').read_text(encoding='utf8',errors='replace')[-300:])
 return out
if __name__=='__main__':
 c=json.loads(Path(sys.argv[1]).read_text(encoding='utf8')) if len(sys.argv)>1 else {'name':'k_dash_A','frames':180,'x1':120,'x2':150,'inputs':[[30,6,16]],'snapshots':True}
 run(c)
