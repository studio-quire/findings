"""Stand-in for the job runner's gate module (tools/share/gate.py on the machine where these ran), so the scripts
here import and run without it. The real module paused jobs while other work needed the machine and paced the GPU;
neither changes what a run computes. This stub keeps the two names the scripts use: run_time(), a clock for
timeouts, and Pacer, called after each GPU step to sleep for pacing, here a no-op."""
import time


def run_time():
    return time.monotonic()


class Pacer:
    def __init__(self, every=3.0):
        pass

    def __call__(self, busy_s):
        pass
