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

# Follow-up experiments are separate from the original move archive.
qa = root / 'questions'

def samples(name):
    with (qa / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

ratings = samples('settlements.csv')
require(len(ratings) == 16, 'follow-up settlement count')
previous = {}
for r in ratings:
    case = r['case']
    n = int(r['progress'], 16).bit_count()
    bonus = sum(int(r[k]) for k in ('health', 'tbonus', 'perfect', 'sweep'))
    old = int(r['old'])
    require(r['level'] == '8' and previous.get(case, 0) == old, case + ' previous score')
    result = (n * old + int(r['base']) + 9 * bonus) // (n + 1)
    require(result == int(r['output']), case + ' settlement at ' + r['frame'])
    previous[case] = result

credits = rows(qa / 'lin-credits.csv')[1:]
total = 0
last_frame = 0
throws_by_round = [0, 0, 0]
for rnd, frame, seconds, hp, enemy_hp, action, delta, base in credits:
    total += int(delta)
    require(int(frame) > last_frame and total == int(base) and hp == '102', 'Lin frame ' + frame)
    last_frame = int(frame)
    if action == 'F9':
        require(delta == '10', 'Lin throw credit')
        throws_by_round[int(rnd) - 1] += 1
require(throws_by_round == [16, 16, 18] and len(credits) == 52 and total == 507, 'Lin credits')
key = {(r['case'], int(r['frame'])): r for r in samples('key-frames.csv')}
times = [key['lin-tas', frame]['time'] for frame in (2632, 4763, 6860)]
require(sum(int(t, 16) // 10 for t in times) == 14, 'Lin time bonus')
require(key['lin-tas', 7153]['output'] == key['lin-tas', 7363]['old'] == '1083', 'Lin result')
for case, end, after, next_round in [('iori-c', 44520, 44568, 47265), ('vanessa', 20685, 20733, 22168)]:
    a, b, c = (key[case, f] for f in (end, after, next_round))
    require(a['p2'] == '22' and a['old'] == b['old'] == c['old'], case + ' Kula rating')
    require(a['base'] == c['base'] and (int(a['progress'], 16) ^ int(c['progress'], 16)) == 0x100,
            case + ' Kula carry')

p = {(r['case'], int(r['f'])): r for r in samples('probes.csv')}
for case in ('boost0', 'boost112', 'boost224', 'farboost112', 'farboost224'):
    start = int(p[case, 239]['p1'])
    require(start == int(case in ('boost112', 'boost224')), case + ' activation')
    require(int(p[case, 252]['p1']) - start == 3, case + ' punch')
for case in ('tech36', 'tech39', 'tech42', 'techD36', 'techD40'):
    r = p[case, 460]
    require((r['p1'], r['p2'], r['hp2']) == ('0', '1', '102'), case + ' throw escape')
for case in ('assistchar_00', 'assistchar_1e', 'assistchar_20'):
    r = p[case, 460]
    require(int(r['hp2']) < 102 and r['p1'] == '0', case + ' striker')
van = samples('vanessa.csv')
require(len(van) == 36 and all(r['delta'] == '3' for r in van), 'Vanessa credits')
for i in (0, 12, 24):
    frames = [int(r['frame']) for r in van[i:i+12]]
    require(all(b - a == 29 for a, b in zip(frames, frames[1:])), 'Vanessa timing')

for path in (root / 'README.md', root / 'single-player/README.md', qa / 'README.md'):
    for link in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding='utf-8')):
        if not link.startswith(('https://', 'http://', '#')):
            require((path.parent / link.split('#')[0]).is_file(), link)
print('16 settlements, Lin 1083, Kula carry, boost, throw escape, striker, Vanessa and FAQ links OK')
