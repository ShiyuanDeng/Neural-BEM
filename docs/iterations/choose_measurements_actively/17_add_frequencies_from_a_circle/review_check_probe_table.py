"""Reviewer's table of the single fits (reviewer-fable, 29 December 2026). Reads review_check_probe.txt; runs no fit.

    python docs/iterations/choose_measurements_actively/17_add_frequencies_from_a_circle/review_check_probe_table.py
"""
import re
from pathlib import Path

HERE = Path(__file__).parent
LABELS = 'ABCDEFGHIJKLM'
STOP_PAIRS = (('A', 'G'), ('D', 'M'), ('H', 'I'), ('J', 'K'), ('E', 'L'))          # the same schedule without and with the noise stop
rows, names, current = [], {}, None
for line in (HERE/'review_check_probe.txt').read_text().split('\n'):
    head = re.match(r'^(\w+) draw (\d), (\d) pairs.*Reached from the right outline: cost ([0-9.]+), area ([0-9.]+)%.*'
                    r'16 all at once: cost ([0-9.]+), ([0-9.]+)%', line)
    if head:
        current = dict(name=f'{head[1]} {head[2]}@{head[3]}', shape=head[1], right=float(head[5]), fits={},
                       all_at_once=(float(head[6]), float(head[4]), float(head[7])))
        rows.append(current)
        continue
    fit = re.match(r'^  ([A-M]) (.*?): cost ([0-9.]+) at 48.*\((MATCH|LOWER|no match)\).*area ([0-9.]+)%.*passes (True|False)', line)
    if fit and current:
        names[fit[1]] = fit[2]
        current['fits'][fit[1]] = dict(kind=fit[4], area=float(fit[5]), passes=fit[6] == 'True')
mark = dict(MATCH='=', LOWER='<')
print("Each cell: = cost within one unit of the right valley's at 48 and 96 nodes, < more than one unit lower, x neither; area error %; p = passes its own paired check")
print(f"{'row':15s}" + ''.join(f'{c:>8}' for c in LABELS))
for row in rows:
    print(f"{row['name']:15s}" + ''.join(
        f"{mark.get(f['kind'], 'x')+format(f['area'], '.1f')+('p' if f['passes'] else ''):>8}" for f in (row['fits'][c] for c in LABELS)))
good = lambda row, c: row['fits'][c]['kind'] != 'no match'
print('\nEach schedule: match, lower, mean area error % with each row capped at 100, passes its own check, star rows reached of 4, misses')
for c in LABELS:
    fits = [row['fits'][c] for row in rows]
    print(f"  {c} {names[c]}: {sum(f['kind'] == 'MATCH' for f in fits)}, {sum(f['kind'] == 'LOWER' for f in fits)}, "
          f"{sum(min(f['area'], 100.) for f in fits)/len(fits):.1f}, {sum(f['passes'] for f in fits)}, "
          f"{sum(good(row, c) for row in rows if row['shape'] == 'star')}, {[row['name'] for row in rows if not good(row, c)]}")
close = lambda row: abs(row['all_at_once'][0]-row['all_at_once'][1]) <= 1. or row['all_at_once'][0] < row['all_at_once'][1]
print(f"  16 all at once on the same rows (48 nodes only): {sum(close(row) for row in rows)} at or below the right valley's cost, "
      f"mean area {sum(min(row['all_at_once'][2], 100.) for row in rows)/len(rows):.1f}, misses {[row['name'] for row in rows if not close(row)]}")
print(f"  fit from the right outline: mean area {sum(row['right'] for row in rows)/len(rows):.1f}")
print('\nThe noise stop: rows gained and lost against the same schedule without it')
gained = lost = 0
for off, on in STOP_PAIRS:
    plus = [row['name'] for row in rows if good(row, on) and not good(row, off)]
    minus = [row['name'] for row in rows if good(row, off) and not good(row, on)]
    gained, lost = gained+len(plus), lost+len(minus)
    print(f'  {off} > {on}: gained {plus}, lost {minus}')
print(f'  in all: gained {gained}, lost {lost}')
print("\nRows of 16 (all at once) that each schedule keeps, and rows it adds")
for c in LABELS:
    print(f"  {c}: keeps {sum(good(row, c) for row in rows if close(row))} of {sum(close(row) for row in rows)}, adds {[row['name'] for row in rows if good(row, c) and not close(row)]}")
