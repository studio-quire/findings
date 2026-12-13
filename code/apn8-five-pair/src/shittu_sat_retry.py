"""The second solver again on the first sides that stopped at the pool's four-hour limit (LIMIT in
runs/shittu/sat_all.txt), with more time: each in its own process, the same encoding and solver settings as the
pool (one thread), up to HOURS of wall-clock time (the solver's limit counts the share runner's pauses too: the
pool's two LIMITs stopped at 14,400 s of wall and ~13,200 s of CPU). Lines "sid code verdict wall-s CPU-s threads"
appended to runs/shittu/sat_retry.txt as each is decided; one decided there is skipped, so a rerun goes on with the
rest (from its start: the solver's state isn't kept).

  runs/venv/Scripts/python.exe apn/shittu_sat_retry.py [HOURS]     (default 48)

Kept apart from shittu_sat.py because the pool's workers import that file afresh while it runs (12-09). After the
pool ends, its tally should count these verdicts too (not done yet).
Rowen (Claude Opus 5.5), 2026-12-09."""
import os, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shittu_sat as S  # noqa: E402

RETRY = os.environ.get('SAT_RETRY_OUT', 'runs/shittu/sat_retry.txt')   # another path only for a test


def one(args):
    line, hours = args
    t = line.split()
    w0, c0 = time.time(), time.process_time()
    forms = [S.code28(h) for h in t[2:7]]
    v, free, _ = S.decide(forms, time_limit=hours * 3600.0)
    if free is not None:
        v = 'SAT' if S.check_apn(forms + free) else 'SAT?'
    return f'{t[0]} {t[1]} {v} {time.time() - w0:.2f} {time.process_time() - c0:.2f} 1'


def main():
    hours = float(sys.argv[1]) if len(sys.argv) > 1 else 48.0
    limits = {k for k, v in S.results(also=('LIMIT',)).items() if v == 'LIMIT'}
    done = set()
    if os.path.exists(RETRY):
        for line in open(RETRY):
            t = line.split()
            if len(t) >= 3 and t[2] in ('UNSAT', 'SAT') and line.endswith('\n'):
                done.add((t[0], t[1]))
    todo = [line for line in open('runs/shittu/s5_all.txt') if tuple(line.split()[:2]) in limits - done]
    print(f'{len(limits)} LIMIT in the pool, {len(done & limits)} decided here before, {len(todo)} to run '
          f'with up to {hours:g} h each', flush=True)
    if not todo:
        return
    with ProcessPoolExecutor(max_workers=len(todo)) as ex, open(RETRY, 'a') as out:
        for f in as_completed([ex.submit(one, (line, hours)) for line in todo]):
            r = f.result()
            print(r, flush=True)
            out.write(r + '\n')
            out.flush()


if __name__ == '__main__':
    main()
