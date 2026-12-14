"""video.json is written in English; the engine (linha_do_tempo.py, montar.jsx) uses Portuguese field names. This file translates one into the other."""
KEYS = dict(version="versao", project_dir="projeto_pasta", screens="telas", build_dir="saida", words="palavras", duration="duracao", end_card="cartao_final", tablet_trigger="pulseira",
            title="titulo", module="modulo", lines="linhas", panels="paineis", name="nome", broll_behind="broll_fundo", file="arquivo", transition="transicao",
            triggers="gatilhos", pulses="pulsos", group="grupo", swaps="trocas", slide="desliza", legal_lines="aviso_linhas", start_at="de")
KEYS["in"] = "entra"; KEYS["out"] = "sai"
VALUES = dict(transition=dict(cut="corte", glass="vidro"), swaps=dict(clean="limpas"))
SAME = {"video", "vo", "brolls", "up_next", "push", "t", "previous", "gradient"}
def to_engine(x, path="video.json"):
    if isinstance(x, list): return [to_engine(v, "%s[%d]" % (path, i)) for i, v in enumerate(x)]
    if not isinstance(x, dict): return x
    out = {}
    for k, v in x.items():
        if k not in KEYS and k not in SAME: raise SystemExit("%s: unknown field '%s'. Known: %s" % (path, k, ", ".join(sorted(list(KEYS) + list(SAME)))))
        if k in VALUES:
            if v not in VALUES[k]: raise SystemExit("%s.%s must be one of %s" % (path, k, list(VALUES[k])))
            v = VALUES[k][v]
        out[KEYS.get(k, k)] = v if k == "triggers" else to_engine(v, path + "." + k)
    return out
