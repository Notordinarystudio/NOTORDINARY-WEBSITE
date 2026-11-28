import json, subprocess, sys, tempfile, os
S = "https://staging.notordinarystudio.it/wp-json"
def call(method, path, data=None, raw=False, file=None, ctype=None, fname=None):
    cmd = ["curl", "-sS", "-m", "180", "-A", "Mozilla/5.0", "-X", method, S + path, "-w", "\n%{http_code}"]
    tmp = None
    if file:
        cmd += ["-H", "Content-Type: " + ctype, "-H", 'Content-Disposition: attachment; filename="%s"' % fname, "--data-binary", "@" + file]
    elif data is not None:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf8"); json.dump(data, tmp); tmp.close()
        cmd += ["-H", "Content-Type: application/json", "--data-binary", "@" + tmp.name]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    if tmp: os.unlink(tmp.name)
    body, _, code = out.rpartition("\n")
    try: j = json.loads(body)
    except Exception: j = {"_raw": body[:500]}
    if not code.startswith("2"): print("HTTP", code, method, path, str(j)[:400], file=sys.stderr)
    return j
