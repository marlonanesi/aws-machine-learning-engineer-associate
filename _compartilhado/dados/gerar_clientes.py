#!/usr/bin/env python3
"""Gera a base de clientes da Conecta Fibra (provedor de internet fictício) para os laboratórios do curso.

Dados 100% sintéticos, com semente fixa: todo aluno recebe os mesmos números.

Uso:
    python gerar_clientes.py                       # base "suja" de 20.000 clientes (labs de limpeza e features)
    python gerar_clientes.py --limpo               # sem nulos, duplicados, outliers e categorias inconsistentes
    python gerar_clientes.py --drift --n 2000 --saida clientes_drift.csv   # tráfego com mudança de distribuição

Colunas: cliente_id, tempo_contrato_meses, plano, valor_mensal, chamados_suporte_90d, atrasos_pagamento_12m,
uso_dados_gb_mes, nps, canal_aquisicao, uf, faixa_etaria, tem_pacote_tv, churn (alvo, 1 = cancelou).
"""
import argparse

import numpy as np
import pandas as pd

PLANOS = {"100MB": 79.9, "300MB": 99.9, "500MB": 119.9, "1GB": 179.9}
CANAIS = ["loja", "online", "telemarketing", "indicacao"]
UFS = ["SP", "RJ", "MG", "PR", "RS", "BA", "PE", "CE", "DF", "GO"]
FAIXAS = ["18-24", "25-34", "35-44", "45-59", "60+"]


def gerar(n, seed, drift):
    rng = np.random.default_rng(seed)
    tempo = np.clip(rng.gamma(2.2, 14, n), 1, 72).astype(int)
    plano = rng.choice(list(PLANOS), n, p=[0.25, 0.40, 0.25, 0.10])
    valor = np.array([PLANOS[p] for p in plano]) + rng.normal(0, 4, n) + rng.choice([0, 0, 0, 39.9], n)
    tem_tv = (valor > np.array([PLANOS[p] for p in plano]) + 20).astype(int)
    chamados = rng.poisson(1.1 * (1.8 if drift else 1.0), n)
    atrasos = rng.poisson(0.5, n)
    uso = rng.lognormal(5.0 + (0.6 if drift else 0.0), 0.7, n).round(1)
    nps = np.clip(np.round(rng.normal(7.2 - 0.6 * chamados - 0.5 * atrasos, 2.0)), 0, 10)
    canal = rng.choice(CANAIS, n, p=[0.15, 0.50, 0.20, 0.15] if drift else [0.35, 0.25, 0.25, 0.15])
    uf = rng.choice(UFS, n, p=[0.30, 0.14, 0.12, 0.08, 0.08, 0.08, 0.06, 0.06, 0.04, 0.04])
    faixa = rng.choice(FAIXAS, n, p=[0.12, 0.28, 0.26, 0.22, 0.12])

    # probabilidade de churn: mais chamados, atrasos e NPS baixo aumentam; contrato longo e pacote TV protegem
    z = (-2.0 + 0.38 * chamados + 0.45 * atrasos - 0.045 * tempo - 0.22 * (nps - 7) - 0.5 * tem_tv
         + 0.35 * (canal == "telemarketing") + 0.4 * (faixa == "60+") + 0.15 * (uso < 80))
    prob = 1 / (1 + np.exp(-z))
    churn = (rng.random(n) < prob).astype(int)

    return pd.DataFrame({
        "cliente_id": np.arange(100001, 100001 + n), "tempo_contrato_meses": tempo, "plano": plano,
        "valor_mensal": valor.round(2), "chamados_suporte_90d": chamados, "atrasos_pagamento_12m": atrasos,
        "uso_dados_gb_mes": uso, "nps": nps, "canal_aquisicao": canal, "uf": uf, "faixa_etaria": faixa,
        "tem_pacote_tv": tem_tv, "churn": churn,
    })


def sujar(df, seed):
    """Injeta os problemas de qualidade que os labs de limpeza vão encontrar."""
    rng = np.random.default_rng(seed + 1)
    df = df.copy()
    n = len(df)
    df["nps"] = df["nps"].astype("float")
    # NPS ausente com mais frequência em quem cancelou (ausência informativa)
    falta_nps = rng.random(n) < np.where(df["churn"] == 1, 0.10, 0.04)
    df.loc[falta_nps, "nps"] = np.nan
    df.loc[rng.random(n) < 0.015, "valor_mensal"] = np.nan
    df.loc[rng.random(n) < 0.002, "valor_mensal"] = -df["valor_mensal"].abs() * 1.0          # valores negativos
    df.loc[rng.random(n) < 0.003, "uso_dados_gb_mes"] = df["uso_dados_gb_mes"] * 100          # outliers de uso
    var = rng.random(n) < 0.012
    df.loc[var, "plano"] = df.loc[var, "plano"].map(lambda p: rng.choice([f" {p.lower()} ", p.lower(), p.replace("MB", " MB")]))
    df.loc[rng.random(n) < 0.01, "uf"] = df["uf"].str.lower()
    dup = df.sample(frac=0.03, random_state=seed)                                           # duplicados
    return pd.concat([df, dup], ignore_index=True).sample(frac=1, random_state=seed).reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=20000, help="número de clientes (padrão 20000)")
    ap.add_argument("--seed", type=int, default=42, help="semente (padrão 42)")
    ap.add_argument("--drift", action="store_true", help="gera dados com mudança de distribuição (uso e chamados maiores, outro mix de canais)")
    ap.add_argument("--limpo", action="store_true", help="sem problemas de qualidade injetados")
    ap.add_argument("--saida", default=None, help="arquivo de saída (padrão clientes_conecta.csv)")
    a = ap.parse_args()
    df = gerar(a.n, a.seed + (7 if a.drift else 0), a.drift)
    if not a.limpo:
        df = sujar(df, a.seed)
    saida = a.saida or ("clientes_conecta_drift.csv" if a.drift else "clientes_conecta.csv")
    df.to_csv(saida, index=False)
    print(f"{saida}: {len(df)} linhas, churn médio {df['churn'].mean():.1%}")


if __name__ == "__main__":
    main()
