from run_case import r
import subprocess,sys
chars=[int(x,16) for x in sys.argv[1:]] or [0x1e]
for char in chars:
 script=r/f'boot_{char:02x}.lua';script.write_text('local TARGET='+str(char)+'\n'+(r/'boot_probe.lua').read_text(encoding='utf8'),encoding='utf8')
 out=r/'states';out.mkdir(exist_ok=True)
 args=[str(r/'mame/mame.exe'),'kof2000n','-rompath',str(r/'roms'),'-bios','euro','-video','none','-sound','none','-nothrottle','-skip_gameinfo','-autoboot_delay','0','-autoboot_script',str(script),'-seconds_to_run','60','-snapshot_directory',str(out/f'{char:02x}')]
 with (out/f'{char:02x}-stdout.txt').open('w') as f:
  subprocess.run(args,cwd=r/'mame',stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=90)
 (out/f'{char:02x}-boot.txt').write_text((r/'boot-probe.txt').read_text())
 print(f'{char:02x}: '+(r/'boot-probe.txt').read_text().splitlines()[-1],flush=True)
