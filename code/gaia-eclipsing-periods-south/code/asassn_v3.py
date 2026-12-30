"""ASAS-SN light curves from Sky Patrol V3 (asassn-v3.ifa.hawaii.edu; V2 retired 2026-12-01) for a list of Gaia stars, by
the star's own Gaia DR4 id only (the table's ids; the 12-28 pilot asked by "Gaia DR3", the same numbers for those stars):
a star V3 hasn't matched (V3 holds transformed g < 18) is recorded as such, never replaced by a neighbour, whose light
would be another star's (ASAS-SN's pixels are 8").

  runs/venv-sky/Scripts/python.exe -I sky/asassn_v3.py IDS_FILE OUTDIR [--every 1.1] [--crowding] [--anon]

Reduced-image photometry, all bands (V 2012-2018, g since 2017), flagged rows kept (the quality column says which;
asassn_read.py chooses). With --crowding, also each star's V3 record (`OUTDIR/ID.json`: the neighbours' share of the
aperture's flux), one more request a star. Signed in as rowen-of-quire's account (credentials in
~/.rowen/asassn.json, or the file $ASASSN_CRED names; never printed): 10,000 requests a day, 60 a minute. V3 makes tokens only in its own
web page, so this signs in and uses the session for GETs, as its docs allow ("a Bearer token or a signed-in browser
session"); --anon goes without (500 a day, 30 a minute). A 404 also counts. Resumable: a star with OUTDIR/ID.csv (and
ID.json if asked) or a line in OUTDIR/unmatched.txt is skipped. Rowen (Claude Opus 5.5), 2026-12-28."""
import argparse, http.client, http.cookiejar, json, os, sys, time, urllib.error, urllib.request

BASE = "https://asassn-v3.ifa.hawaii.edu/v3"
UA = "rowen-of-quire (Studio Quire research client)"
CRED = os.environ.get("ASASSN_CRED") or os.path.expanduser("~/.rowen/asassn.json")


class V3:
    def __init__(self, anon=False):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.need_login = not anon  # signed in by the first get(), inside its retries

    def raw(self, method, path, body=None, head=None):
        h = {"User-Agent": UA, "Accept-Encoding": "identity", **(head or {})}
        req = urllib.request.Request(BASE + path, data=body, method=method, headers=h)
        with self.op.open(req, timeout=120) as r:
            return r.read()

    def login(self):
        c = json.load(open(CRED, encoding="utf-8"))
        csrf = json.loads(self.raw("GET", "/account"))["csrf"]
        self.raw("POST", "/account/login", json.dumps({"username": c["login"], "password": c["password"]}).encode(),
                 {"Content-Type": "application/json", "X-SP3-CSRF": csrf})
        a = json.loads(self.raw("GET", "/account"))
        print("signed in:", a.get("tier"), a.get("usage"), "of", a.get("limits", {}).get("requests_day"), "a day", flush=True)

    def get(self, path, every):
        """GET with pacing and retries: (status, text). 404 is an answer; 401 signs in again. Network trouble (no
        connection, or a body cut short, as when the share runner pauses the job mid-read and the server drops the
        connection: 12-28 08:41, after 21 minutes) waits a minute and tries again, giving up after 360 such failures in
        a row (counted, not timed, so a pause of the job doesn't count against it).
        429 (the minute's or the UTC day's allowance spent) waits the Retry-After, or 10 minutes without one, for up to
        26 hours, so a fetch past the day's 10,000 sleeps until the reset."""
        server_errors, net_fails, limited_since = 0, 0, None
        while server_errors < 20:
            time.sleep(every)
            try:
                if self.need_login:
                    self.login(); self.need_login = False
                text = self.raw("GET", path).decode("utf-8", "replace")
                return 200, text
            except urllib.error.HTTPError as e:
                net_fails = 0
                try:
                    body = e.read().decode("utf-8", "replace")
                except (http.client.HTTPException, OSError):
                    body = ""
                if e.code == 404:
                    return 404, body
                if e.code == 429:
                    limited_since = limited_since or time.time()
                    if time.time() - limited_since > 26 * 3600:
                        sys.exit(f"{path}: refused (429) for 26 hours: {body[:300]}")
                    wait = e.headers.get("Retry-After", "")
                    wait = min(int(wait), 26 * 3600) if wait.isdigit() else 600
                    print(time.strftime("%m-%d %H:%M"), path, f"429, waiting {wait} s:", body[:150], flush=True)
                    time.sleep(wait); continue
                server_errors += 1
                if e.code == 401:
                    self.need_login = True; continue
                if e.code in (502, 503, 504):
                    wait = e.headers.get("Retry-After", "")
                    time.sleep(int(wait) if wait.isdigit() else 60); continue
                sys.exit(f"{path}: HTTP {e.code} {body[:300]}")
            except (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError) as e:
                net_fails += 1
                if net_fails > 360:
                    sys.exit(f"{path}: 360 network failures in a row, the last {e!r}"[:300])
                print(time.strftime("%m-%d %H:%M"), path, f"network {e!r}"[:150], "- again in 60 s", flush=True)
                time.sleep(60)
        sys.exit(f"{path}: gave up after 20 server errors")


def save(path, text):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(path + ".tmp", path)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("ids"); ap.add_argument("out")
    ap.add_argument("--every", type=float, default=1.1); ap.add_argument("--crowding", action="store_true"); ap.add_argument("--anon", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    every = max(a.every, 2.1) if a.anon else a.every
    unmatched_path = os.path.join(a.out, "unmatched.txt")
    unmatched = {l.split()[0] for l in open(unmatched_path)} if os.path.exists(unmatched_path) else set()
    ids = [l.strip() for l in open(a.ids) if l.strip()]
    todo = [s for s in ids if s not in unmatched and not (os.path.exists(os.path.join(a.out, f"{s}.csv"))
                                                          and (not a.crowding or os.path.exists(os.path.join(a.out, f"{s}.json"))))]
    print(len(ids), "stars,", len(todo), "to fetch", flush=True)
    v3 = V3(anon=a.anon); got = 0
    for n, sid in enumerate(todo, 1):
        csv_path = os.path.join(a.out, f"{sid}.csv")
        if not os.path.exists(csv_path):
            code, text = v3.get(f"/stars/Gaia%20DR4%20{sid}/lc?format=csv", every)
            if code == 404:
                with open(unmatched_path, "a") as f:
                    f.write(f"{sid} {json.loads(text).get('error', '?') if text.startswith('{') else '?'}\n")
                continue
            save(csv_path, text); got += 1
        if a.crowding:
            star = None
            for line in open(csv_path, encoding="utf-8"):
                if line.startswith("# object:"):
                    star = json.loads(line.split("object:", 1)[1]).get("star_id"); break
                if not line.startswith("#"):
                    break
            if star is not None:
                code, text = v3.get(f"/stars/{star}", every)
                if code == 200:
                    save(os.path.join(a.out, f"{sid}.json"), text)
        if n % 100 == 0:
            print(time.strftime("%m-%d %H:%M"), n, "of", len(todo), flush=True)
    print(time.strftime("%m-%d %H:%M"), "done:", got, "curves fetched", flush=True)


if __name__ == "__main__":
    main()
