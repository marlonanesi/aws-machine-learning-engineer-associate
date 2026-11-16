#!/usr/bin/env python3
"""Passo de avaliação do pipeline (lab 10.2). Roda no container do XGBoost, como um Processing job.

Entradas:  /opt/ml/processing/model/model.tar.gz  (artefato do treino)
           /opt/ml/processing/test/test.csv       (alvo na 1ª coluna, sem cabeçalho)
Saída:     /opt/ml/processing/evaluation/evaluation.json  com AUC, recall e precisão (usado pelo passo Condition)

Usa só numpy, para não depender de bibliotecas extras na imagem.
"""
import json
import os
import pickle
import tarfile

import numpy as np
import pandas as pd
import xgboost

BASE = os.environ.get("MLA_PROCESSING_DIR", "/opt/ml/processing")


def auc(y, p):
    """AUC pela fórmula dos ranks (Mann-Whitney)."""
    y, p = np.asarray(y), np.asarray(p)
    ordem = p.argsort()
    ranks = np.empty(len(p))
    ranks[ordem] = np.arange(1, len(p) + 1)
    n_pos = y.sum()
    n_neg = len(y) - n_pos
    return float((ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))


def main():
    with tarfile.open(os.path.join(BASE, "model", "model.tar.gz")) as t:
        t.extractall(os.path.join(BASE, "model"))
    caminho = os.path.join(BASE, "model", "xgboost-model")
    try:
        modelo = pickle.load(open(caminho, "rb"))
    except Exception:
        modelo = xgboost.Booster()
        modelo.load_model(caminho)

    teste = pd.read_csv(os.path.join(BASE, "test", "test.csv"), header=None)
    y, X = teste.iloc[:, 0].values, teste.iloc[:, 1:].values
    prob = modelo.predict(xgboost.DMatrix(X))
    pred = (prob >= 0.5).astype(int)
    vp = int(((pred == 1) & (y == 1)).sum())
    recall = vp / max(int((y == 1).sum()), 1)
    precisao = vp / max(int((pred == 1).sum()), 1)

    relatorio = {"metricas": {"auc": {"valor": auc(y, prob)}, "recall": {"valor": recall}, "precisao": {"valor": precisao}}}
    saida = os.path.join(BASE, "evaluation")
    os.makedirs(saida, exist_ok=True)
    with open(os.path.join(saida, "evaluation.json"), "w", encoding="utf-8") as f:
        json.dump(relatorio, f)
    print(json.dumps(relatorio))


if __name__ == "__main__":
    main()
