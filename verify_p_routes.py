from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent/'tools'))
from unicorn import *
from unicorn.m68k_const import *
b=Path(__file__).with_name('program-be.bin').read_bytes()
def cpu():
 u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68000);u.mem_map(0,0x200000);u.mem_write(0,b[:0x100000]);u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x10ff00);u.reg_write(UC_M68K_REG_A4,0x108100);return u
u=cpu();u.reg_write(UC_M68K_REG_D0,0x16);u.reg_write(UC_M68K_REG_A0,0x10f000);u.emu_start(0x1f984,0x1f9c0,count=100)
entries=[int.from_bytes(u.mem_read(0x10f000+4*i,4),'big') for i in range(3)]
assert entries==[0x22e34,0x22e72,0x22e76];print('Character 0x16 dispatch:',[hex(v) for v in entries])
for flag,idx,points in [(0,14,30),(1,15,40)]:
 u=cpu();u.mem_write(0x1081e4,bytes([flag]));u.emu_start(0x6db26,0x6db54,count=100)
 assert bytes(u.mem_read(0x108208,2))==bytes([idx,1])
 u.reg_write(UC_M68K_REG_A4,0x108300);u.mem_write(0x1083b2,(0x108100).to_bytes(4,'big'));u.mem_write(0x1083b6,(0x108100).to_bytes(4,'big'))
 for repeat in range(2):
  u.emu_start(0x1b55e,0x1b57c,count=100);u.emu_start(0x1b594,0x1b5c0,count=100)
  assert int(u.mem_read(0x1081fc,4).hex())==points
 print('Character branch flag',flag,'=>',points,'points once; second preparation grants zero')
for collision in [0,0xA,0xB]:
 u=cpu();u.mem_write(0x1081b2,(0x108300).to_bytes(4,'big'));u.mem_write(0x1081ac,bytes([collision]));u.emu_start(0x1c750,0x1c82e,count=200)
 index=u.reg_read(UC_M68K_REG_D0);target=int.from_bytes(b[0x1c250+4*index:0x1c254+4*index],'big')
 assert (index,target)=={0:(0,0x1c2ec),10:(3,0x1c488),11:(4,0x1c4fc)}[collision]
 print('Collision',hex(collision),'dispatch',index,hex(target))
print('PASS: isolated ROM subroutines only; no full-game move-name or guard verification')
