from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent/'tools'))
from unicorn import *
from unicorn.m68k_const import *
b=Path(__file__).with_name('program-be.bin').read_bytes()
def bcd(x): return int(str(x),16)
def run(n,level,old,action,health,time,perfect,sweep):
 u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68000);u.mem_map(0,0x200000);u.mem_write(0,b[:0x100000]);u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x10ff00);u.reg_write(UC_M68K_REG_A5,0x108000)
 def w(a,v,size=2):u.mem_write(a,v.to_bytes(size,'big'))
 w(0x10a796,(1<<n)-1,4);w(0x1000cf,level-1,1)
 for off,addr,val in [(0x6cde,0x10ebd2,health),(0x6ce2,0x10ebd0,time),(0x6ce6,0x10ebd4,perfect),(0x6cea,0x10ecd0,sweep),(0x6cee,0x10daa2,bcd(action)),(0x6cf2,0x10ecd4,bcd(old))]:w(0x108000+off,addr,4);w(addr,val)
 try:u.emu_start(0x8980a,0x8988a,count=20000)
 except UcError as e:raise RuntimeError(f'{e} at {u.reg_read(UC_M68K_REG_PC):x}')
 raw=int.from_bytes(u.mem_read(0x10daa2,2),'big');result=int(f'{raw:04x}');mult=b[0x3b976+8*(level-1)+n]+1
 expected=(action+(health+time+perfect+sweep)*mult+n*old)//(n+1)
 assert result==min(9999,expected),(result,expected)
 return result
cases=[(0,4,0,40,24,18,5,5),(1,4,144,40,24,18,5,5),(2,4,196,20,8,3,0,0),(0,8,0,40,24,18,5,5)]
for c in cases:print(c,'=>',run(*c))
# Extra verification against actual 68000 instructions, not a Python-only formula.
checks=0
for level in range(1,9):
 for n in range(7):
  run(n,level,237,43,22,17,5,5); checks+=1
print('Formula matrix:',checks,'passed')
def bonus(seconds,hp,perfect):
 u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68000);u.mem_map(0,0x200000);u.mem_write(0,b[:0x100000]);u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A5,0x108000);u.reg_write(UC_M68K_REG_A0,0x108100);u.reg_write(UC_M68K_REG_A7,0x10ff00)
 u.mem_write(0x10a7e6,bytes([bcd(seconds)]));u.mem_write(0x108238,hp.to_bytes(2,'big'));u.mem_write(0x10a7ea,bytes([0x40 if perfect else 0]));u.emu_start(0x2f234,0x2f276,count=100)
 vals=[int.from_bytes(u.mem_read(0x10ebd0+2*i,2),'big') for i in range(3)]
 assert vals==[bcd(seconds)//10,hp//10,5 if perfect else 0]
 return vals
for c in [(60,102,True),(50,80,False),(49,59,False),(30,9,False),(0,1,False)]: print('Round bonus',c,'=> time,health,perfect',bonus(*c))
print('Round bonus: 5 passed')
