#!/usr/bin/env python3
"""Automatic QA gate for Pepperstone M2 renders (zero tokens).

Usage:
  python3 qa_gate.py NEW.mp4 [--prev OLD.mp4] [--out DIR] [--endcard 7.5]

Runs only measurable checks from MANUAL_M2.md section 10(a). It writes the
report to DIR (default: <video folder>/qa/<video name>/):
  relatorio.md, relatorio.json, folha_1fps.jpg, mudancas_*.jpg (with --prev)
Exit code 0 = PASSOU, 1 = REPROVOU, 2 = error.
Things that need After (Repeat Edge Pixels, music layer, md5 of the kit,
fixed-time expressions) are reported by the video chat, not here.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np
from PIL import Image

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def probe(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", path])
    d = json.loads(r.stdout)
    s = d["streams"][0]; num, den = s["r_frame_rate"].split("/")
    fps = float(num) / float(den); dur = float(d["format"]["duration"])
    return {"w": s["width"], "h": s["height"], "fps": round(fps, 3), "dur": round(dur, 3),
            "frames": int(s.get("nb_frames") or round(dur * fps))}

def ff_filter_log(path, vf=None, af=None):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", path]
    if vf: cmd += ["-an", "-vf", vf]
    if af: cmd += ["-vn", "-af", af]
    cmd += ["-f", "null", "-"]
    return run(cmd).stderr

def blacks(path):
    log = ff_filter_log(path, vf="blackdetect=d=0.04:pix_th=0.10:pic_th=0.98")
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]

def freezes(path, min_dur):
    log = ff_filter_log(path, vf=f"freezedetect=n=0.002:d={min_dur}")
    st = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", log)]
    return list(zip(st, en + [None] * (len(st) - len(en))))

def loudness(path):
    log = ff_filter_log(path, af="ebur128=peak=true")
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", log); tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)
    return (float(i[-1]) if i else None, float(tp[-1]) if tp else None)

def silences(path, db=-50, d=0.25):
    log = ff_filter_log(path, af=f"silencedetect=n={db}dB:d={d}")
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))

def frames_at(path, times, w=480):
    out = []
    for t in times:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                            "-vf", f"scale={w}:-2", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                           capture_output=True)
        h = len(r.stdout) // w
        if h: out.append((t, np.frombuffer(r.stdout, np.uint8).reshape(h, w).astype(np.float32)))
    return out

def edge_check(path, dur, step=2.0, tol=10.0):
    """Mean luma of a 2 px strip at each frame edge vs. a strip 6-12 px inward.
    A darker or transparent edge (blur pulling in black) shows as edge << inner."""
    bad = []
    for t, g in frames_at(path, list(np.arange(0.5, dur - 0.5, step))):
        h, w = g.shape
        # e = outermost 2 px, m = 3-5 px in, i = 8-14 px in. A blur pulling in transparency
        # makes a sharp drop right at the border (e << m); a natural gradient (sky) is smooth.
        strips = {
            "topo": (g[0:2, :].mean(), g[3:5, :].mean(), g[8:14, :].mean()),
            "base": (g[h-2:h, :].mean(), g[h-5:h-3, :].mean(), g[h-14:h-8, :].mean()),
            "esquerda": (g[:, 0:2].mean(), g[:, 3:5].mean(), g[:, 8:14].mean()),
            "direita": (g[:, w-2:w].mean(), g[:, w-5:w-3].mean(), g[:, w-14:w-8].mean()),
        }
        for side, (e, m, i) in strips.items():
            if (m - e) > tol * 0.6 and (m - e) > 1.5 * max(0.5, i - m) and i > 25:
                bad.append({"t": round(float(t), 1), "borda": side, "borda_luma": round(float(e), 1), "dentro_luma": round(float(i), 1)})
    return bad

def changed_ranges(new, prev, fps=4):
    """Per-sample mean absolute difference between both videos (same timing). Ranges that differ."""
    def raw(path):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale=160:90",
                            "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
        a = np.frombuffer(r.stdout, np.uint8)
        return a[: a.size // (160 * 90) * 160 * 90].reshape(-1, 90, 160).astype(np.float32)
    a, b = raw(new), raw(prev); n = min(len(a), len(b))
    diff = np.abs(a[:n] - b[:n])
    # localized change: share of pixels that moved more than 20 levels (catches small elements)
    d = (diff > 20).mean(axis=(1, 2))
    on = d > 0.004; ranges = []; i = 0
    while i < n:
        if on[i]:
            j = i
            while j + 1 < n and on[j + 1]: j += 1
            ranges.append((round(i / fps, 2), round((j + 1) / fps, 2)))
            i = j + 1
        else:
            i += 1
    merged = []
    for s, e in ranges:
        if merged and s - merged[-1][1] <= 1.0: merged[-1] = (merged[-1][0], e)
        else: merged.append((s, e))
    return merged

def contact_sheet(path, out, start=0.0, dur=None, fps=1.0, cols=10, w=240):
    args = ["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.2f}"]
    if dur: args += ["-t", f"{dur:.2f}"]
    n = int((dur or 9999) * fps)
    rows = max(1, min(40, -(-n // cols)))
    args += ["-i", path, "-vf", f"fps={fps},scale={w}:-2,tile={cols}x{rows}:padding=4:color=0x111111", "-frames:v", "1", out]
    run(args)
    return out if os.path.exists(out) else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--prev"); ap.add_argument("--out")
    ap.add_argument("--endcard", type=float, default=7.5, help="seconds of endcard at the end (black allowed)")
    a = ap.parse_args()
    v = os.path.abspath(a.video)
    name = os.path.splitext(os.path.basename(v))[0]
    out = a.out or os.path.join(os.path.dirname(v), "qa", name)
    os.makedirs(out, exist_ok=True)
    rep = {"video": v, "anterior": a.prev, "falhas": [], "avisos": [], "medidas": {}}
    fail, warn = rep["falhas"].append, rep["avisos"].append

    p = probe(v); rep["medidas"]["video"] = p
    if p["h"] not in (480, 1080): warn(f"Resolução {p['w']}x{p['h']}: esperado 480p (draft) ou 1080p (final).")
    if abs(p["fps"] - 24) > 0.01: fail(f"fps {p['fps']}: a comp do M2 é 24 fps.")
    if a.prev:
        q = probe(a.prev); rep["medidas"]["anterior"] = q
        if abs(q["dur"] - p["dur"]) > 0.05:
            warn(f"Duração mudou: {q['dur']} s → {p['dur']} s. Confira se foi pedido e se as expressões com tempo fixo foram corrigidas.")

    endc = p["dur"] - a.endcard
    bl = [(s, e) for s, e in blacks(v) if e < endc - 0.05]
    rep["medidas"]["pretos"] = bl
    for s, e in bl: fail(f"Quadro preto de {s:.2f} a {e:.2f} s.")

    fr = [(s, e) for s, e in freezes(v, 2.5) if s < endc]
    rep["medidas"]["parados_2_5s"] = fr
    for s, e in fr: warn(f"Imagem parada de {s:.1f} a {e if e is None else round(e,1)} s (>2,5 s). Revisor: é pausa de leitura ou motion travado / b-roll congelado?")

    I, TP = loudness(v); rep["medidas"]["loudness"] = {"I_LUFS": I, "pico_dBFS": TP}
    if I is None or not (-17.5 <= I <= -14.5): fail(f"Loudness {I} LUFS fora de −17,5 a −14,5.")
    if TP is not None and TP > -1.0: fail(f"Pico {TP} dBFS acima de −1.")

    sil = [(s, e) for s, e in silences(v) if s < endc]
    per_min = len(sil) / max(1.0, endc / 60.0)
    rep["medidas"]["silencios_por_min"] = round(per_min, 2)
    if per_min < 1.0:
        fail(f"Quase nenhuma pausa chega a −50 dB ({len(sil)} em {endc:.0f} s): provável música ou trilha tocando por baixo. Música é proibida.")

    ed = edge_check(v, p["dur"]); rep["medidas"]["bordas"] = ed
    if ed:
        ts = sorted({x["t"] for x in ed})
        fail(f"Borda escura/transparente em {len(ts)} momentos (ex.: {', '.join(str(t) for t in ts[:6])} s). Repeat Edge Pixels / blur de quadro inteiro.")

    sheet = contact_sheet(v, os.path.join(out, "folha_1fps.jpg"), fps=1.0)
    rep["folhas"] = [sheet] if sheet else []
    if a.prev:
        ch = changed_ranges(v, a.prev); rep["medidas"]["trechos_mudados"] = ch
        for k, (s, e) in enumerate(ch[:12]):
            s0 = max(0.0, s - 0.5); d0 = min(e - s + 1.0, 20.0)
            f1 = contact_sheet(v, os.path.join(out, f"mudancas_{k+1:02d}_novo_{s:.0f}s.jpg"), s0, d0, fps=4, cols=8, w=200)
            f2 = contact_sheet(a.prev, os.path.join(out, f"mudancas_{k+1:02d}_anterior_{s:.0f}s.jpg"), s0, d0, fps=4, cols=8, w=200)
            rep["folhas"] += [x for x in (f1, f2) if x]

    rep["resultado"] = "REPROVOU" if rep["falhas"] else "PASSOU"
    with open(os.path.join(out, "relatorio.json"), "w") as f: json.dump(rep, f, ensure_ascii=False, indent=1)
    L = [f"# Portão de QA · {name}", "", f"**Resultado: {rep['resultado']}**", "",
         f"Vídeo: `{v}`" + (f"  \nAnterior: `{a.prev}`" if a.prev else ""), "",
         f"{p['w']}x{p['h']}, {p['fps']} fps, {p['dur']} s ({p['frames']} quadros). Loudness {I} LUFS, pico {TP} dBFS. Pausas a −50 dB: {rep['medidas']['silencios_por_min']}/min.", ""]
    L += ["## Falhas (voltam pro chat do vídeo)"] + ([f"- {x}" for x in rep["falhas"]] or ["- nenhuma"]) + [""]
    L += ["## Avisos (pro bot revisor julgar)"] + ([f"- {x}" for x in rep["avisos"]] or ["- nenhum"]) + [""]
    if a.prev: L += ["## Trechos que mudaram em relação à anterior"] + [f"- {s}–{e} s" for s, e in rep["medidas"]["trechos_mudados"]] + [""]
    L += ["## Folhas"] + [f"- `{x}`" for x in rep["folhas"]] + ["",
          "Não medido aqui (o chat do vídeo informa): Repeat Edge Pixels, camada de música desligada, md5 do kit, expressões de tempo fixo, render pela fila do After."]
    with open(os.path.join(out, "relatorio.md"), "w") as f: f.write("\n".join(L) + "\n")
    print(rep["resultado"], os.path.join(out, "relatorio.md"))
    sys.exit(1 if rep["falhas"] else 0)

if __name__ == "__main__":
    try: main()
    except Exception as e:
        print("ERRO", e); sys.exit(2)
