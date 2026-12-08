"""Uso de assistente de IA x tempo de conclusao (Fase 1 de Borg et al., 2026).

Executar da raiz do repositorio:  python analise.py
Vai dos dados brutos (baixados num commit fixo) aos numeros e a figura do artigo.
Plano de analise: PROTOCOLO.md (registrado antes de rodar os testes).
"""
import hashlib
import json
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

RAIZ = Path(__file__).resolve().parent
COMMIT = "472ebca6d20af5d6de4264897ba98220ce521fd0"  # versao fixa da base
URL = f"https://raw.githubusercontent.com/codescene-research/echoes-of-ai-emse-2025/{COMMIT}/data/task1_preprocessed.csv"
BRUTO = RAIZ / "dados" / "brutos" / "task1_preprocessed.csv"
LIMPO = RAIZ / "dados" / "limpos" / "fase1_limpo.csv"
SAIDA = RAIZ / "resultados"
ALFA = 0.05
B = 10_000  # reamostras bootstrap
rng = np.random.default_rng(2026)


# ---------------------------------------------------------------- 1. dados brutos
if not BRUTO.exists():
    BRUTO.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(URL, BRUTO)  # dado bruto, nunca editado a mao
sha = hashlib.sha256(BRUTO.read_bytes()).hexdigest()
assert sha == "28549b49fef44dce839ced07ed9955861fef5d51191a574a484190d9c921f1c9", "arquivo bruto diferente do analisado"
bruto = pd.read_csv(BRUTO)
assert len(bruto) == 76, "a Fase 1 deveria ter 76 solucoes validas"
assert {"ai", "clean_time", "entry-demo-5", "exit-uninterrupted"} <= set(bruto.columns)

# ---------------------------------------------------------------- 2. limpeza (diario)
d = pd.DataFrame({
    "participante": bruto["github"],
    "grupo": np.where(bruto["ai"].astype(str) == "True", "Com IA", "Sem IA"),
    "tempo_min": bruto["clean_time"] / 60,          # Decisao 1: segundos -> minutos
    "proficiencia": bruto["entry-demo-5"],
    "papel": bruto["entry-demo-4"],
    "sem_interrupcao": bruto["exit-uninterrupted"] == "Yes",
    "ferramenta": bruto["exit-ai-text"],
})
# Decisao 2: regra dos autores -- tempos > 16 h ja vem como vazios em clean_time
excluidos = d[d["tempo_min"].isna()].groupby("grupo").size().to_dict()
d = d.dropna(subset=["tempo_min"])
assert excluidos == {"Com IA": 3, "Sem IA": 5}, excluidos  # numeros do artigo (Secao 3.3.2)
assert d["tempo_min"].max() <= 16 * 60
# Decisao 3: moderadora binaria (Beginner + Intermediate = nao avancado)
d["experiencia"] = np.where(d["proficiencia"] == "Advanced", "Avancado", "Nao avancado")
LIMPO.parent.mkdir(parents=True, exist_ok=True)
d.to_csv(LIMPO, index=False)

ia = d.loc[d["grupo"] == "Com IA", "tempo_min"].to_numpy()
sem = d.loc[d["grupo"] == "Sem IA", "tempo_min"].to_numpy()


# ---------------------------------------------------------------- funcoes
def efeito_A(x, y):  # Vargha-Delaney: P(x > y) + 0,5 P(x = y) (funcao da aula Inferencia III)
    return stats.mannwhitneyu(x, y).statistic / (len(x) * len(y))


def boot(f, x, y):  # IC 95% percentil, reamostrando cada grupo separadamente
    v = [f(rng.choice(x, len(x)), rng.choice(y, len(y))) for _ in range(B)]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def reducao_mediana(x, y):  # % de reducao da mediana de x em relacao a y
    return 100 * (1 - np.median(x) / np.median(y))


# conferencia da funcao A contra a definicao por pares
pares = (ia[:, None] > sem[None, :]).mean() + 0.5 * (ia[:, None] == sem[None, :]).mean()
assert abs(efeito_A(ia, sem) - pares) < 1e-12

# ---------------------------------------------------------------- 3. descritiva
descr = d.groupby("grupo")["tempo_min"].describe().round(1)
descr["cv"] = (descr["std"] / descr["mean"]).round(2)
print("\nDescritiva (minutos)\n", descr)

# ---------------------------------------------------------------- 4. teste confirmatorio
shapiro = {g: stats.shapiro(x).pvalue for g, x in (("Com IA", ia), ("Sem IA", sem))}
razao_dp = max(ia.std(ddof=1), sem.std(ddof=1)) / min(ia.std(ddof=1), sem.std(ddof=1))

welch = stats.ttest_ind(ia, sem, equal_var=False, alternative="less")
ic_welch = stats.ttest_ind(ia, sem, equal_var=False).confidence_interval(0.95)
dp_comb = np.sqrt(((len(ia) - 1) * ia.var(ddof=1) + (len(sem) - 1) * sem.var(ddof=1)) / (len(ia) + len(sem) - 2))
d_cohen = (ia.mean() - sem.mean()) / dp_comb

mw = stats.mannwhitneyu(ia, sem, alternative="less")
A = efeito_A(ia, sem)
decisivo = "Mann-Whitney" if min(shapiro.values()) < ALFA else "Welch"
p_decisivo = mw.pvalue if decisivo == "Mann-Whitney" else welch.pvalue

res = {
    "base": {"commit": COMMIT, "sha256_bruto": sha, "n_bruto": len(bruto), "excluidos_16h": excluidos},
    "n": {"Com IA": len(ia), "Sem IA": len(sem)},
    "descritiva": descr.reset_index().to_dict("records"),
    "shapiro_p": shapiro,
    "razao_dp": razao_dp,
    "welch": {"t": welch.statistic, "gl": welch.df, "p_unilateral": welch.pvalue,
              "dif_medias": ia.mean() - sem.mean(), "ic95": [ic_welch.low, ic_welch.high], "d_cohen": d_cohen},
    "mann_whitney": {"U": mw.statistic, "p_unilateral": mw.pvalue, "A": A, "A_ic95": boot(efeito_A, ia, sem)},
    "medianas": {"Com IA": float(np.median(ia)), "Sem IA": float(np.median(sem)),
                 "dif": float(np.median(ia) - np.median(sem)),
                 "dif_ic95": boot(lambda x, y: np.median(x) - np.median(y), ia, sem),
                 "reducao_pct": reducao_mediana(ia, sem), "reducao_pct_ic95": boot(reducao_mediana, ia, sem)},
    "decisao": {"teste_decisivo": decisivo, "p": p_decisivo, "rejeita_H0": bool(p_decisivo < ALFA)},
}

# ---------------------------------------------------------------- 5. exploratorias
estratos = {}
for nivel, g in d.groupby("experiencia"):
    x = g.loc[g["grupo"] == "Com IA", "tempo_min"].to_numpy()
    y = g.loc[g["grupo"] == "Sem IA", "tempo_min"].to_numpy()
    estratos[nivel] = {"n_ia": len(x), "n_sem": len(y), "med_ia": float(np.median(x)), "med_sem": float(np.median(y)),
                       "reducao_pct": reducao_mediana(x, y), "A": efeito_A(x, y), "A_ic95": boot(efeito_A, x, y)}
contagem = pd.crosstab(d["proficiencia"], d["grupo"]).to_dict()

s = d[d["sem_interrupcao"]]
x, y = (s.loc[s["grupo"] == g, "tempo_min"].to_numpy() for g in ("Com IA", "Sem IA"))
sens = {"n_ia": len(x), "n_sem": len(y), "p_mw_unilateral": stats.mannwhitneyu(x, y, alternative="less").pvalue,
        "A": efeito_A(x, y), "reducao_pct": reducao_mediana(x, y)}

reproducao = {"p_mw_bilateral": stats.mannwhitneyu(ia, sem).pvalue, "delta_cliff": 2 * A - 1,
              "publicado": {"p": 0.0029, "delta_cliff": -0.42, "reducao_mediana_pct": 30.7}}

res["exploratorias"] = {"E1_estratos": estratos, "proficiencia_por_grupo": contagem,
                        "E2_sem_interrupcao": sens, "E3_reproducao": reproducao}

# ---------------------------------------------------------------- 6. figura
cores = {"Com IA": "#2a6fb0", "Sem IA": "#c0504d"}
plt.rcParams.update({"font.size": 7})
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(3.4, 2.5), sharey=True, gridspec_kw={"width_ratios": [1, 1.9]})


def caixa(ax, pos, g, v):  # boxplot sem outliers + todos os pontos (dispersao visivel)
    ax.boxplot(v, positions=[pos], widths=0.55, showfliers=False, medianprops={"color": "black"})
    ax.scatter(pos + rng.uniform(-0.14, 0.14, len(v)), v, s=5, alpha=0.6, color=cores[g], zorder=3, lw=0)


for i, g in enumerate(["Sem IA", "Com IA"]):
    caixa(ax1, i, g, d.loc[d["grupo"] == g, "tempo_min"] / 60)
ax1.set_xticks([0, 1], [f"Sem IA\n(n={len(sem)})", f"Com IA\n(n={len(ia)})"])
ax1.set_ylabel("Tempo de conclusão (h)")
ax1.set_ylim(0, 16.5)  # eixo comeca em zero
ax1.set_title("(a) H1", fontsize=7.5)
rotulos = []
for pos, (nivel, g) in enumerate([(n, g) for n in ["Nao avancado", "Avancado"] for g in ["Sem IA", "Com IA"]]):
    v = d.loc[(d["experiencia"] == nivel) & (d["grupo"] == g), "tempo_min"] / 60
    caixa(ax2, pos, g, v)
    rotulos.append(f"{g}\n(n={len(v)})")
ax2.set_xticks(range(4), rotulos)
ax2.axvline(1.5, color="grey", lw=0.6, ls=":")
ax2.text(0.5, 15.3, "Não avançado", ha="center", fontsize=6.5)
ax2.text(2.5, 15.3, "Avançado", ha="center", fontsize=6.5)
ax2.set_title("(b) Exploratório: proficiência", fontsize=7.5)
for ax in (ax1, ax2):
    ax.tick_params(labelsize=6.5)
    ax.grid(axis="y", lw=0.3, alpha=0.6)
fig.tight_layout(pad=0.4)
SAIDA.mkdir(exist_ok=True)
fig.savefig(SAIDA / "figura1_tempo.png", dpi=300)

(SAIDA / "resultados.json").write_text(json.dumps(res, indent=2, ensure_ascii=False, default=float), encoding="utf-8")
descr.to_csv(SAIDA / "descritiva.csv")

print(f"\nShapiro p: {shapiro} | razao DP = {razao_dp:.2f}")
print(f"Welch: t={welch.statistic:.2f}, gl={welch.df:.1f}, p={welch.pvalue:.4f}, dif={ia.mean() - sem.mean():.1f} min "
      f"IC95 [{ic_welch.low:.1f}; {ic_welch.high:.1f}], d={d_cohen:.2f}")
print(f"Mann-Whitney: U={mw.statistic:.0f}, p={mw.pvalue:.4f}, A={A:.3f} IC95 {np.round(res['mann_whitney']['A_ic95'], 3)}")
m = res["medianas"]
print(f"Medianas: IA={m['Com IA']:.1f} | sem={m['Sem IA']:.1f} | dif={m['dif']:.1f} IC95 {np.round(m['dif_ic95'], 1)} | "
      f"reducao={m['reducao_pct']:.1f}% IC95 {np.round(m['reducao_pct_ic95'], 1)}")
print(f"Decisao ({decisivo}): p={p_decisivo:.4f} -> rejeita H0: {p_decisivo < ALFA}")
print("\nE1 estratos:", json.dumps(estratos, indent=1, default=float))
print("Proficiencia x grupo:", contagem)
print("E2 sem interrupcao:", sens)
print("E3 reproducao:", reproducao)
