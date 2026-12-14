#!/usr/bin/env python3
"""One command per step:  python3 pipeline/build.py <step> path/to/video.json

 check    validate video.json and generate the timelines (no After Effects needed)
 cards    generate the "Up next" end card and, if asked, the replacement legal text (no After Effects needed)
 new      copy the template to <project_dir>/<video>_<version>.aep (never overwrites)
 open     open After Effects on that project
 build    build, or rebuild, the whole video inside After Effects
 jsx X    run your own script X.jsx on the open project (per-video polish)
 render   render at full resolution        pairs [P01]  approved screen on top, rendered frame below
 sheet [start end]   contact sheet of the render
 draft    480p file at -16 LUFS + automatic QA report        final   same audio treatment, 1080p
 close    close After Effects (only if the project is saved)
 all      check, cards, new, open, build, polish (polish.py / polish.jsx next to video.json), render, draft"""
import sys, os, json, subprocess, shutil, time
import ae_run
from fields import to_engine
if len(sys.argv) < 3: sys.exit(__doc__)
H = os.path.dirname(os.path.abspath(__file__)); FF = os.environ.get("FFMPEG", "ffmpeg"); PY = sys.executable
step, cfgp = sys.argv[1], os.path.abspath(sys.argv[2]); C = to_engine(json.load(open(cfgp, encoding="utf-8"))); D = os.path.dirname(cfgp)
ab = lambda p: os.path.normpath(os.path.join(D, os.path.expanduser(p)))
V, ver = C["video"], C["versao"]; OUT = ab(C["saida"]); W = os.path.join(OUT, "work"); os.makedirs(W, exist_ok=True)
PROJ = "%s_%s" % (V, ver); PDIR = ab(C.get("projeto_pasta", "project")); AEP = os.path.join(PDIR, PROJ + ".aep"); REND = os.path.join(W, PROJ + "_full.mp4"); DRAFT = os.path.join(D, "renders", PROJ + "_480p.mp4")
ENG = os.path.join(OUT, "_engine.json"); CARD = os.path.join(OUT, "upnext"); LEGAL = os.path.join(OUT, "legal")
for k in ("telas", "vo", "palavras"): C[k] = ab(C[k])
C["saida"] = OUT; C["brolls"] = [dict(b, arquivo=ab(b["arquivo"])) for b in C.get("brolls", [])]; json.dump(C, open(ENG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
A = dict(C, projeto=PROJ, render=REND, aep=AEP)
if C.get("aviso_linhas"): A["aviso_pasta"] = LEGAL
if C.get("up_next"): A["upnext_pasta"] = CARD
def ae(script, extra=None):
    code, out = ae_run.run(script if os.path.isabs(script) else os.path.join(H, script), dict(A, **(extra or {}))); print(out[-6000:])
    if code: sys.exit("stopped: code %d" % code)
def frame(t, p, vf): subprocess.run([FF, "-v", "error", "-y", "-ss", "%.3f" % t, "-i", REND, "-frames:v", "1", "-vf", vf, p], check=True)
def encode(dst, height, crf):                                        # loudnorm in two passes, -16 LUFS, true peak -1.5
    if os.path.exists(dst): sys.exit("already exists (never overwrite a version you sent; raise \"version\"): " + dst)
    os.makedirs(os.path.dirname(dst), exist_ok=True); e = subprocess.run([FF, "-hide_banner", "-i", REND, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(e[e.rindex("{"):e.rindex("}") + 1]); af = "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=%(input_i)s:measured_TP=%(input_tp)s:measured_LRA=%(input_lra)s:measured_thresh=%(input_thresh)s:offset=%(target_offset)s:linear=true,aresample=48000" % m
    subprocess.run([FF, "-v", "error", "-y", "-i", REND, "-vf", "scale=-2:%d,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv" % height, "-c:v", "libx264", "-crf", str(crf), "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-af", af, "-c:a", "aac", "-b:a", "192k", dst], check=True); print(dst)
def do(step):
    if step == "check":
        r = subprocess.run([PY, os.path.join(H, "linha_do_tempo.py"), ENG]).returncode
        if os.path.exists(os.path.join(D, "polish.py")): print("NOTE: this report is the timeline BEFORE polish.py. Run polish.py again now: check rewrote the timelines.")
        if r: sys.exit(r)
    elif step == "cards":
        if C.get("aviso_linhas"): subprocess.run([PY, os.path.join(H, "aviso.py"), LEGAL] + C["aviso_linhas"], check=True)
        if C.get("up_next"):
            png = os.path.join(OUT, "upnext_card.png"); subprocess.run([PY, os.path.join(H, "..", "endcard", "make_card.py"), png] + C["up_next"], check=True)
            subprocess.run([PY, os.path.join(H, "cartao_upnext.py"), png, LEGAL if C.get("aviso_linhas") else os.path.join(H, "template", "Footage", "endcard_legal"), CARD], check=True)
    elif step == "new":
        if os.path.exists(AEP): sys.exit("already exists: " + AEP)
        os.makedirs(PDIR, exist_ok=True); shutil.copy(os.path.join(H, "template", "TEMPLATE.aep"), AEP); print(AEP)
    elif step == "open":
        if not ae_run.is_open():
            subprocess.run(["open", "-g", "-a", ae_run.ae_app()]) if ae_run.MAC else subprocess.Popen([ae_run.ae_app()]); print("opening After Effects, about a minute..."); time.sleep(75)
        ae("abrir.jsx", {"template_dir": os.path.join(H, "template")})                                              # refuses if another project has unsaved changes
    elif step == "build": ae("montar.jsx")
    elif step == "jsx": ae(os.path.abspath(sys.argv[3]))
    elif step == "polish":
        if os.path.exists(os.path.join(D, "polish.jsx")): ae(os.path.join(D, "polish.jsx"))
    elif step == "render": ae("render.jsx")
    elif step == "draft":
        encode(DRAFT, 480, 18); subprocess.run([PY, os.path.join(H, "qa_gate.py"), DRAFT] + (["--prev", ab(C["previous"])] if C.get("previous") else []))
        rel = os.path.join(D, "renders", "qa", PROJ + "_480p", "relatorio.md"); print(open(rel, encoding="utf-8").read() if os.path.exists(rel) else "no report")
    elif step == "final": encode(os.path.join(D, "renders", PROJ + "_1080p.mp4"), 1080, 16)
    elif step == "sheet":
        a, b = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0, C["duracao"]); fps = max(0.1, min(24, 24 / (b - a))); p = os.path.join(W, "sheet_%.1f_%.1f.jpg" % (a, b))
        subprocess.run([FF, "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", REND, "-vf", "fps=%.4f,scale=480:-1,tile=4x6" % fps, "-frames:v", "1", p], check=True); print(p)
    elif step == "pairs":                                            # approved screen on top, video frame below (just before the state leaves)
        from PIL import Image, ImageDraw
        cel, only = [], sys.argv[3:]
        for P in C["paineis"]:
            if only and P["nome"] not in only: continue
            E = json.load(open("%s/timeline/%s.timeline.json" % (OUT, P["nome"]), encoding="utf-8"))["estados"]
            for i, e in enumerate(E):
                t = (E[i + 1]["t"] if i + 1 < len(E) else P["sai"]) - 0.25; q = os.path.join(W, "_q.png"); frame(t, q, "scale=480:270")
                c = Image.new("RGB", (480, 560), "white"); c.paste(Image.open(os.path.join(C["telas"], e["id"] + ".png")).convert("RGB").resize((480, 270)), (0, 18)); c.paste(Image.open(q).convert("RGB"), (0, 288)); ImageDraw.Draw(c).text((4, 3), "%s  %s  frame at %.2f s" % (P["nome"], e["id"], t), fill="black"); cel.append(c)
        for k in range(0, len(cel), 12):
            f = Image.new("RGB", (4 * 484, 3 * 564), "white"); [f.paste(c, ((i % 4) * 484, (i // 4) * 564)) for i, c in enumerate(cel[k:k + 12])]; p = os.path.join(W, "pairs_%02d.jpg" % (k // 12 + 1)); f.save(p, quality=88); print(p)
    elif step == "close": ae("fechar.jsx")
    elif step == "all":
        do("check")
        if os.path.exists(os.path.join(D, "polish.py")): subprocess.run([PY, os.path.join(D, "polish.py")], check=True)
        for s in ("cards",) + (() if os.path.exists(AEP) else ("new",)) + ("open", "build", "polish", "render", "draft"): print("\n=== " + s, flush=True); do(s)
    else: sys.exit(__doc__)
do(step)
