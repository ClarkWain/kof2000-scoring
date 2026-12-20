from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent/'tools'))
from capstone import *
b=Path(__file__).with_name('program-be.bin').read_bytes();md=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_000);md.skipdata=True
start=int(sys.argv[1],16);size=int(sys.argv[2],16)
for i in md.disasm(b[start:start+size],start): print(f'{i.address:06x}: {i.bytes.hex():20} {i.mnemonic:10} {i.op_str}')
