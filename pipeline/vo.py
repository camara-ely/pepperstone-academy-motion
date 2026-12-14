#!/usr/bin/env python3
"""VO com falas novas, fora do After.
  python3 vo.py analisar VO_atual.wav [fala_nova.wav ...]   -> palavras com tempo, silêncios reais e começo/fim da fala de cada take
  python3 vo.py montar vo.json                              -> WAV novo, mapa.json (tempo antigo -> novo) e palavras.json (para a linha do tempo)
vo.json = {"base":"VO_atual.wav","saida":"M2V3_VO_v1.wav",
 "pecas":[ ["base",0,3.40], ["take","fala1.wav",0.03,7.73], ["pausa",0.35], ["base",11.46,133.5], ... ]}
 ["base",ini,fim] = trecho da VO atual (corte DENTRO do silêncio); ["take",arq,fala_ini,fala_fim] = só a fala (o script põe 20 ms antes, 40 ms depois e fade);
 ["pausa",s] = silêncio entre o fim da fala e o começo da próxima, igual ao respiro da VO aprovada."""
import sys, os, json, subprocess, tempfile, numpy as np
FF = os.environ.get("FFMPEG", "ffmpeg"); R = 48000; MOD = os.environ.get("WHISPER_MODEL", os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "ggml-large-v3-turbo-q5_0.bin"))
def load(p):
    o = subprocess.run([FF, "-v", "error", "-i", p, "-ac", "1", "-ar", str(R), "-f", "f32le", "-"], capture_output=True)
    if not o.stdout: sys.exit("não li %s: %s" % (p, o.stderr.decode()[:200]))
    return np.frombuffer(o.stdout, np.float32).astype(np.float64)
def lufs(x):
    e = subprocess.run([FF, "-hide_banner", "-nostats", "-f", "f64le", "-ar", str(R), "-ac", "1", "-i", "-", "-af", "ebur128=framelog=quiet", "-f", "null", "-"], input=x.tobytes(), capture_output=True).stderr.decode()
    return float([l for l in e.splitlines() if l.strip().startswith("I:")][-1].split()[1])
def env(x): n = len(x) // 480; return 20 * np.log10(np.sqrt((x[:n * 480].reshape(n, 480) ** 2).mean(1)) + 1e-9)
def palavras(p):
    """[[seconds, word], ...]. Uses whisper's DTW alignment; whisper's own times run up to 1 s early after a pause."""
    try: return palavras_dtw(p)
    except Exception as ex: print("WARNING: no DTW alignment (%s). Word times can be up to 1 s early after a pause: check them." % ex); return palavras_simples(p)
def palavras_dtw(p):
    d = tempfile.mkdtemp()
    for pad in (1, 3, 7):                              # whisper's DTW aborts when the last 30 s window is tiny: pad the end and retry
        subprocess.run([FF, "-v", "error", "-y", "-i", p, "-af", "apad=pad_dur=%d" % pad, "-ar", "16000", "-ac", "1", d + "/a.wav"], check=True)
        if subprocess.run(["whisper-cli", "-m", MOD, "-f", d + "/a.wav", "-l", "en", "-dtw", "large.v3.turbo", "-nfa", "-ojf", "-of", d + "/w"], capture_output=True).returncode == 0: break
    else: raise RuntimeError("whisper-cli failed")
    tk = [(t["text"], t["t_dtw"] / 100) for g in json.load(open(d + "/w.json", encoding="utf-8", errors="replace"))["transcription"] for t in g["tokens"] if t.get("t_dtw", -1) >= 0]; ws = []
    if not tk: raise ValueError("empty result")
    for x, t in tk:                                    # DTW gives the END of each token: a word starts where the previous one ended, or where the silence ends
        if x.startswith(" ") or not ws: ws.append([x.strip(), t])
        else: ws[-1][0] += x; ws[-1][1] = t if x.strip(".,?!") else ws[-1][1]
    e = env(load(p)); out, prev = [], 0.0
    for x, fim in ws:
        if prev * 100 >= len(e) or (e[int(prev * 100):] < -45).all(): break      # the padding: anything "heard" there is invented
        a, b = int(prev * 100), min(len(e), int((fim - .05) * 100)); q = [k for k in range(a, b) if k + 8 <= b and max(e[k:k + 8]) < -45]
        out.append([round((q[-1] + 8) / 100 if q else prev, 2), x]); prev = fim
    return [w for w in out if w[0] < len(e) / 100 - .05]
def palavras_simples(p):
    d = tempfile.mkdtemp(); subprocess.run([FF, "-v", "error", "-y", "-i", p, "-ar", "16000", "-ac", "1", d + "/a.wav"], check=True)
    subprocess.run(["whisper-cli", "-m", MOD, "-f", d + "/a.wav", "-l", "en", "-ml", "1", "-sow", "-oj", "-of", d + "/w"], capture_output=True)
    js = json.load(open(d + "/w.json", encoding="utf-8", errors="replace")); e = env(load(p)); out = []
    for s in js["transcription"]:
        w = s["text"].strip()
        if not w: continue
        t = s["offsets"]["from"] / 1000; i = int(t * 100)                         # o whisper adianta a palavra para dentro da pausa: empurra até haver voz
        while i < len(e) - 1 and i < t * 100 + 60 and e[i] < -45: i += 1
        out.append([round(max(t, i / 100), 2), w])
    return out
if __name__ == "__main__":
    if sys.argv[1] == "analisar":
        for k, p in enumerate(sys.argv[2:]):
            x = load(p); e = env(x); on = np.where(e > -45)[0]; print("\n== %s  %.2f s  fala %.2f–%.2f  %.1f LUFS" % (os.path.basename(p), len(x) / R, on[0] / 100, (on[-1] + 1) / 100, lufs(x)))
            print(" ".join("%s@%.2f" % (w, t) for t, w in palavras(p)))
            lo = np.append(e < -45, False); s = None; r = []
            for i, v in enumerate(lo):
                if v and s is None: s = i
                if not v and s is not None:
                    if i - s >= 8: r.append("%.2f–%.2f" % (s / 100, i / 100))
                    s = None
            print("silêncios:", " ".join(r))
    else:
        cf = sys.argv[2]; J = json.load(open(cf)); D = os.path.dirname(os.path.abspath(cf)); ab = lambda p: os.path.join(D, os.path.expanduser(p))
        base = load(ab(J["base"])); alvo = lufs(base); S = lambda t: int(round(t * R)); parts, mapa, pos = [], [], 0.0; ult = None
        for q in J["pecas"]:
            if q[0] == "base":
                a, b = q[1], q[2] if q[2] is not None else len(base) / R; seg = base[S(a):S(b)]; mapa.append([round(a, 3), round(b, 3), round(pos, 3)])
                for nm, i in (("começo", 0), ("fim", -240)):
                    if 0 < (a if nm == "começo" else len(base) / R - b) and 20 * np.log10(np.abs(seg[i:] if i else seg[:240]).max() + 1e-9) > -40: print("AVISO: o corte no %s de base %.2f–%.2f cai em cima da voz" % (nm, a, b))
                ult = "base"
            elif q[0] == "take":
                x = load(ab(q[1])); g = alvo - lufs(x[S(q[2]):S(q[3])]); seg = x[S(max(0, q[2] - .02)):S(q[3] + .04)] * 10 ** (g / 20); seg[:240] *= np.linspace(0, 1, 240); seg[-960:] *= np.linspace(1, 0, 960); ult = "take"
                print("take %s: %.2f–%.2f s, ganho %+.1f dB" % (os.path.basename(q[1]), pos, pos + len(seg) / R, g))
            else: seg = np.zeros(S(max(0, q[1] - (.04 if ult == "take" else 0) - .02)))
            parts.append(seg); pos += len(seg) / R
        y = np.concatenate(parts); out = ab(J["saida"])
        subprocess.run([FF, "-v", "error", "-y", "-f", "f64le", "-ar", str(R), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", out], input=y.tobytes(), check=True)
        pw = palavras(out); json.dump(pw, open(out[:-4] + "_palavras.json", "w"), ensure_ascii=False); json.dump(mapa, open(out[:-4] + "_mapa.json", "w"))
        print("VO %.2f s (era %.2f), alvo %.1f LUFS -> %s" % (len(y) / R, len(base) / R, alvo, out)); print("CONFIRA contra o roteiro:", " ".join(w for t, w in pw))
