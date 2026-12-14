#!/usr/bin/env python3
"""Run one .jsx inside an After Effects that is ALREADY open.   python3 ae_run.py script.jsx [args.json]
args.json is copied to pipeline/_run/_args.json (the script reads it with RV.args()); the script's log comes back on stdout.
The script runs inside try/catch, so an error comes back as text (exit 4) instead of a dialog that blocks After Effects.
macOS: tested (osascript). Windows: uses AfterFX.exe -r and waits for the status file. NOT TESTED."""
import sys, os, subprocess, time, json, glob, shutil, tempfile
H = os.path.dirname(os.path.abspath(__file__)); RUN = os.path.join(H, "_run"); MAC = sys.platform == "darwin"

def ae_app():
    if os.environ.get("AE_APP"): return os.environ["AE_APP"]
    pat = "/Applications/Adobe After Effects 20*/Adobe After Effects 20*.app" if MAC else r"C:\Program Files\Adobe\Adobe After Effects 20*\Support Files\AfterFX.exe"
    f = sorted(glob.glob(pat))
    if not f: sys.exit("After Effects not found. Set the AE_APP environment variable to its full path.")
    return f[-1]

def is_open():
    if MAC: return subprocess.run(["pgrep", "-xq", "After Effects"]).returncode == 0
    return b"AfterFX.exe" in subprocess.run(["tasklist"], capture_output=True).stdout

def run(script, args=None, timeout=3600):
    os.makedirs(RUN, exist_ok=True); script = os.path.abspath(script); log, st = os.path.join(RUN, "_log.txt"), os.path.join(RUN, "_status.txt")
    if not is_open(): return 1, "After Effects is not open"
    if shutil.which("node"):                                    # syntax check before touching After Effects
        src = "\n".join(l for p in (os.path.join(H, "lib.jsx"), script) for l in open(p, encoding="utf-8").read().splitlines() if not l.startswith("#include"))
        t = os.path.join(tempfile.mkdtemp(), "check.js"); open(t, "w", encoding="utf-8").write(src); r = subprocess.run(["node", "--check", t], capture_output=True, text=True)
        if r.returncode: return 2, "SYNTAX ERROR\n" + r.stderr[-800:]
    lock = os.path.join(RUN, "_lock")
    try: os.mkdir(lock)
    except FileExistsError: return 3, "another script is running in After Effects (if it crashed, delete %s)" % lock
    try:
        open(log, "w").close(); open(st, "w").close(); json.dump(args or {}, open(os.path.join(RUN, "_args.json"), "w", encoding="utf-8"), ensure_ascii=False)
        g = os.path.join(RUN, "_guard.jsx"); q = lambda p: json.dumps(p.replace("\\", "/"), ensure_ascii=False)
        open(g, "w", encoding="utf-8").write("""(function () { var __s = %s, __w = function (t) { var f = new File(__s); f.encoding = "UTF-8"; f.open("w"); f.write(t); f.close(); };
  $.global.__RV_RUN = %s;
  try { $.evalFile(File(%s)); try { __w("OK"); } catch (e3) {} } catch (e) { var m = "error", l = "?"; try { m = e.toString(); } catch (e1) {} try { if (e.line) l = e.line; } catch (e2) {} __w("SCRIPT_ERROR line=" + l + " " + m); } })();""" % (q(st), q(RUN), q(script)))
        if MAC:
            app = os.path.basename(ae_app())[:-4]
            r = subprocess.run(["osascript", "-", g], input='on run argv\nset f to POSIX file (item 1 of argv)\nwith timeout of %d seconds\ntell application "%s" to DoScriptFile f\nend timeout\nend run' % (timeout, app), capture_output=True, text=True)
            if r.returncode: return 5, "osascript: " + r.stderr[-400:] + "\nIf macOS asked for permission, allow your terminal to control After Effects."
        else:
            subprocess.Popen([ae_app(), "-r", g]); t0 = time.time()
            while not os.path.getsize(st) and time.time() - t0 < timeout: time.sleep(1)
        out, s = open(log, encoding="utf-8").read(), open(st, encoding="utf-8").read()
        if not s: return 5, out + "\nEMPTY STATUS: After Effects is busy or a dialog is open. Check the app."
        if s != "OK": return 4, out + "\n" + s
        return (4 if any(l.startswith("ERRO") for l in out.splitlines()) else 0), out
    finally: shutil.rmtree(lock, ignore_errors=True)

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    code, out = run(sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 else None); print(out); sys.exit(code)
