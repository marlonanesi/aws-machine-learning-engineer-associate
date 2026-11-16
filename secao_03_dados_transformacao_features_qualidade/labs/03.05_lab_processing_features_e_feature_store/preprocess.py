#!/usr/bin/env python3
"""Pré-processamento do churn da Conecta Fibra (SageMaker Processing, imagem do scikit-learn).

Entrada:  /opt/ml/processing/input/clientes_conecta.csv
Saídas:   /opt/ml/processing/train, validation, test (CSV com o alvo na 1ª coluna e sem cabeçalho, formato do XGBoost built-in)
          /opt/ml/processing/features (features.csv com cabeçalho para o Feature Store, colunas.json, parametros.json, relatorio_limpeza.json)

Ordem segura: limpeza sem aprendizado -> divisão treino/validação/teste -> estatísticas aprendidas SÓ no treino -> mesmas regras nos três.
"""
import argparse
import json
import os

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

BASE = os.environ.get("MLA_PROCESSING_DIR", "/opt/ml/processing")   # só muda em testes locais
PLANOS = ["100MB", "300MB", "500MB", "1GB"]
CANAIS = ["loja", "online", "telemarketing", "indicacao"]
COLUNAS = (["tempo_contrato_meses", "valor_mensal_pad", "chamados_suporte_90d", "atrasos_pagamento_12m", "log_uso", "nps",
            "nps_ausente", "chamados_por_mes", "tem_pacote_tv", "idade_60_mais"]
           + [f"plano_{p}" for p in PLANOS] + [f"canal_{c}" for c in CANAIS]
           + ["faixa_contrato_ate_6", "faixa_contrato_7_24", "faixa_contrato_25_mais"])


def limpar(df, rel):
    """Limpezas que não aprendem nada dos dados (podem ser feitas antes da divisão)."""
    n0 = len(df)
    df = df.drop_duplicates(subset="cliente_id", keep="first").copy()
    rel["duplicados_removidos"] = int(n0 - len(df))
    df["plano"] = df["plano"].astype(str).str.strip().str.upper().str.replace(" ", "", regex=False)
    df["uf"] = df["uf"].astype(str).str.strip().str.upper()
    negativas = df["valor_mensal"] < 0
    rel["faturas_negativas_viraram_nulo"] = int(negativas.sum())
    df.loc[negativas, "valor_mensal"] = np.nan
    return df


def aprender(treino):
    """Estatísticas calculadas SOMENTE no conjunto de treino (evita vazamento de dados)."""
    valor = treino["valor_mensal"].fillna(treino["valor_mensal"].median())
    return {
        "mediana_valor": float(treino["valor_mensal"].median()),
        "media_valor": float(valor.mean()),
        "desvio_valor": float(valor.std()),
        "mediana_nps": float(treino["nps"].median()),
        "teto_uso": float(treino["uso_dados_gb_mes"].quantile(0.99)),
    }


def aplicar(df, p):
    """Aplica as mesmas regras (e os mesmos números do treino) a qualquer conjunto."""
    X = pd.DataFrame(index=df.index)
    valor = df["valor_mensal"].fillna(p["mediana_valor"])
    X["tempo_contrato_meses"] = df["tempo_contrato_meses"]
    X["valor_mensal_pad"] = (valor - p["media_valor"]) / p["desvio_valor"]        # padronização (z-score)
    X["chamados_suporte_90d"] = df["chamados_suporte_90d"]
    X["atrasos_pagamento_12m"] = df["atrasos_pagamento_12m"]
    X["log_uso"] = np.log1p(df["uso_dados_gb_mes"].clip(upper=p["teto_uso"]))     # outliers limitados e log
    X["nps"] = df["nps"].fillna(p["mediana_nps"])                                  # imputação pela mediana do treino
    X["nps_ausente"] = df["nps"].isna().astype(int)                                # flag: a ausência é informativa
    X["chamados_por_mes"] = df["chamados_suporte_90d"] / df["tempo_contrato_meses"].clip(lower=1)   # razão
    X["tem_pacote_tv"] = df["tem_pacote_tv"]
    X["idade_60_mais"] = (df["faixa_etaria"] == "60+").astype(int)
    for plano in PLANOS:                                                           # one-hot
        X[f"plano_{plano}"] = (df["plano"] == plano).astype(int)
    for canal in CANAIS:
        X[f"canal_{canal}"] = (df["canal_aquisicao"] == canal).astype(int)
    faixa = pd.cut(df["tempo_contrato_meses"], [0, 6, 24, np.inf], labels=["ate_6", "7_24", "25_mais"])   # binning
    for nome in ("ate_6", "7_24", "25_mais"):
        X[f"faixa_contrato_{nome}"] = (faixa == nome).astype(int)
    return X[COLUNAS]


def salvar_xgb(X, y, pasta, nome):
    os.makedirs(pasta, exist_ok=True)
    pd.concat([y.reset_index(drop=True), X.reset_index(drop=True)], axis=1).to_csv(
        os.path.join(pasta, f"{nome}.csv"), header=False, index=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()

    df = pd.read_csv(os.path.join(BASE, "input", "clientes_conecta.csv"))
    rel = {"linhas_entrada": int(len(df)), "nulos_valor_mensal": int(df["valor_mensal"].isna().sum()),
           "nulos_nps": int(df["nps"].isna().sum())}
    df = limpar(df, rel)

    treino, resto = train_test_split(df, test_size=0.30, stratify=df["churn"], random_state=a.seed)
    validacao, teste = train_test_split(resto, test_size=0.50, stratify=resto["churn"], random_state=a.seed)
    p = aprender(treino)
    rel["outliers_de_uso_limitados_no_treino"] = int((treino["uso_dados_gb_mes"] > p["teto_uso"]).sum())

    for nome, parte in (("train", treino), ("validation", validacao), ("test", teste)):
        salvar_xgb(aplicar(parte, p), parte["churn"], os.path.join(BASE, nome), nome)
        rel[f"{nome}_linhas"] = int(len(parte))
        rel[f"{nome}_taxa_churn"] = round(float(parte["churn"].mean()), 4)

    # features de todos os clientes, com identificador e event_time, para o Feature Store
    feats = aplicar(df, p)
    feats.insert(0, "cliente_id", df["cliente_id"].values)
    feats["event_time"] = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    saida = os.path.join(BASE, "features")
    os.makedirs(saida, exist_ok=True)
    feats.to_csv(os.path.join(saida, "features.csv"), index=False)
    for nome, conteudo in (("colunas.json", COLUNAS), ("parametros.json", p), ("relatorio_limpeza.json", rel)):
        with open(os.path.join(saida, nome), "w", encoding="utf-8") as f:
            json.dump(conteudo, f, ensure_ascii=False, indent=2)
    print(json.dumps(rel, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
