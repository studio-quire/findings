"""Summaries of cube runs: per cube the number of P passing p440sat_pscan's first-side test, time, verdict; and the
amortized time per such P.  Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).

    runs/venv/Scripts/python.exe apn/p440sat_cubestat.py results.jsonl pscan_list.txt k
"""
import json
import sys


def main():
    path, plist, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
    mask = (1 << k) - 1
    cnt = {}
    for t in open(plist).read().split():
        v = int(t, 16) & mask
        cnt[v] = cnt.get(v, 0) + 1
    tot_t = tot_p = 0
    for line in open(path, encoding='utf-8'):
        if not line.strip():
            continue
        r = json.loads(line)
        if r['k'] != k:
            continue
        n = cnt.get(r['value'], 0)
        print(f"cube {r['value']:5d}: {r['result']:7s} {r['seconds']:8.2f}s  valid P {n:5d}  "
              f"{(r['seconds'] / n if n else 0):.3f} s/P")
        if r['result'] != 'UNKNOWN':
            tot_t += r['seconds']
            tot_p += n
    if tot_p:
        print(f'decided cubes: {tot_t:.1f}s over {tot_p} valid P = {tot_t / tot_p:.4f} s per valid P')


if __name__ == '__main__':
    main()
