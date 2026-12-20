from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent/'tools'))
from capstone import *
b=Path(__file__).with_name('program-be.bin').read_bytes();md=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_000);md.skipdata=True
patterns=[bytes.fromhex(s) for s in sys.argv[1:]]
for pat in patterns:
 print('PATTERN',pat.hex());start=0
 while (p:=b.find(pat,start,0x100000))>=0:
  start=p+2
  if p%2:continue
  print('MATCH',hex(p))
  for i in md.disasm(b[max(0,p-8):p+14],max(0,p-8)):print(f'{i.address:06x}: {i.mnemonic:10} {i.op_str}')
