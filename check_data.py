"""Check the observation archive without requiring an emulator or ROM."""
import csv
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent
run = root / 'runtime-validation'
def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.reader(f))

def require(condition, message):
    if not condition:
        raise ValueError(message)

observed = {}
for file in sorted(run.glob('*-results.json')):
    for record in json.loads(file.read_text(encoding='utf-8')):
        key = record['case']
        require(key not in observed, f'duplicate case {key}')
        folder = run / 'results' / key
        frames = rows(folder / (key + '.csv'))[1:]
        require(len(frames) == record['config']['frames'], key + ' frame count')
        require(all(int(v[0]) == i for i, v in enumerate(frames, 1)), key + ' frame order')
        require((folder / (key + '-writes.csv')).is_file(), key + ' write log')
        delta = int(frames[-1][6]) - int(frames[0][6])
        hits = max(int(v[8]) for v in frames if v[8].isdigit())
        changes = sum(a[6] != b[6] for a,b in zip(frames, frames[1:]))
        require(delta == record['score_increment'], key + ' base')
        require(hits == record['max_hit_bcd'], key + ' hits')
        require(int(frames[-1][12],16) == record['hp2_final'], key + ' health')
        observed[key] = delta, changes, hits

table = rows(root / '16人代表超必杀-运行核对表.csv')[1:]
require(len(table) == 16, 'character count')
for row in table:
    for i in range(2):
        log = root / row[9+i]
        require(log.is_file(), row[9+i])
        require(observed[log.stem] == tuple(int(row[j+i]) for j in (2,4,6)), row[0])
throws = {k:v[0] for k,v in observed.items() if k.startswith('throw_')}
require(len(throws) == 32 and throws.pop('throw_32_128') == 20 and set(throws.values()) == {10}, 'throws')
links = re.findall(r'href="([^"]+)"', (root/'计分验证证据目录.html').read_text(encoding='utf-8'))
for link in links:
    require((root/link).is_file(), link)
print(f'{len(observed)} attempts checked, 16 x 2 featured cases, 32 throws, {len(links)} local links OK')
