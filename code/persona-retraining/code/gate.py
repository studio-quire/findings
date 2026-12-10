"""Stand-in for the job runner's gate module (tools/share/gate.py on the machine where these ran), so the scripts
here import and run without it. The real module let the machine's job runner pause or stop a job while other work
needed the machine, and wrote files atomically; none of that changes what a run computes. This stub keeps the four
names common.py uses: no stop is ever requested, and a write still goes through a temporary file."""
import os


def stop_requested():
    return False


def exit_stopped(where='between steps'):
    print(f'stop requested: exiting ({where})', flush=True)
    raise SystemExit(3)


def exit_on_stop(poll_s=0.25):
    pass


def atomic_write(path, data):
    path = str(path)
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    tmp = f'{path}.{os.getpid()}.tmp'
    with open(tmp, 'wb') as f:
        f.write(data.encode('utf-8') if isinstance(data, str) else data)
    os.replace(tmp, path)
