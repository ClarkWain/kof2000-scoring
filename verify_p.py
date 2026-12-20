from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent/'tools'))
from unicorn import *
from unicorn.m68k_const import *
b=Path(__file__).with_name('program-be.bin').read_bytes()
def make(score,idx,budget):
 u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68000);u.mem_map(0,0x200000);u.mem_write(0,b[:0x100000]);u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x10ff00);u.reg_write(UC_M68K_REG_A4,0x108300)
 u.mem_write(0x1083b2,(0x108100).to_bytes(4,'big'));u.mem_write(0x1083b6,(0x108100).to_bytes(4,'big'))
 u.mem_write(0x108208,bytes([idx,budget]));u.mem_write(0x1081fc,int(str(score),16).to_bytes(4,'big'))
 return u
def event(u):
 u.emu_start(0x1b55e,0x1b57c,count=100)
 u.emu_start(0x1b594,0x1b5c0,count=100)
 return int(u.mem_read(0x1081fc,4).hex()),u.mem_read(0x108209,1)[0]
for i,v in enumerate([0,1,2,3,4,5,6,7,8,9,10,25,15,20,30,40]):
 u=make(0,i,1);r=event(u);assert r==(v,0),(i,r)
 assert event(u)==(v,0)
print('16 selector values and exhausted budgets: 32 checks passed')
u=make(0,15,255)
for i in range(256): r=event(u);assert r==(min(i+1,255)*40,max(254-i,0))
print('budget=255: 255 grants of 40, then no grant; full counter=',r)
for old,idx in [(9998,2),(9999,15),(9999980,15)]:
 u=make(old,idx,1);r=event(u);low=int(u.mem_read(0x1081fe,2).hex());print('old',old,'selector',idx,'=> full',r[0],'low-four-digits',low)
print('PASS: machine instructions executed, synthetic inputs only')
# Verify the actual round-end word copy and next-round restoration.
u=make(9999,15,1);event(u);u.reg_write(UC_M68K_REG_A5,0x108000)
u.emu_start(0x2f112,0x2f118,count=20)
assert int(u.mem_read(0x10daa2,2).hex())==39
u.mem_write(0x1081fe,b'\x00\x00');u.emu_start(0x2f986,0x2f98c,count=20)
assert int(u.mem_read(0x1081fe,2).hex())==39
print('Actual transfer and restore: P=39 preserved, 2 checks passed')
u=make(0,15,1);event(u);u.emu_start(0x1b594,0x1b5c0,count=100)
assert int(u.mem_read(0x1081fc,4).hex())==80
print('Commit does not clear pending value: verified; NOT proof of a gameplay repeat exploit')
