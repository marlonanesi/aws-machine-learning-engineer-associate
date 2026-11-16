#!/usr/bin/env python3
"""Script de treino para o SageMaker AI em script mode (lab 6.2).

O SageMaker injeta os caminhos por variáveis de ambiente (SM_CHANNEL_TRAIN, SM_CHANNEL_VALIDATION, SM_MODEL_DIR) e os
hiperparâmetros como argumentos de linha de comando (--n-estimators 200). O que for impresso aparece no CloudWatch Logs.
Os dados vêm do laboratório de features: CSV com o alvo na 1ª coluna e sem cabeçalho.
"""
import argparse
import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score, recall_score, roc_auc_score


def ler(pasta, nome):
    df = pd.read_csv(os.path.join(pasta, f"{nome}.csv"), header=None)
    return df.iloc[:, 1:], df.iloc[:, 0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-estimators", type=int, default=200)
    ap.add_argument("--max-depth", type=int, default=8)
    ap.add_argument("--min-samples-leaf", type=int, default=5)
    ap.add_argument("--train", default=os.environ.get("SM_CHANNEL_TRAIN", "/opt/ml/input/data/train"))
    ap.add_argument("--validation", default=os.environ.get("SM_CHANNEL_VALIDATION", "/opt/ml/input/data/validation"))
    ap.add_argument("--model-dir", default=os.environ.get("SM_MODEL_DIR", "/opt/ml/model"))
    a = ap.parse_args()

    X, y = ler(a.train, "train")
    Xv, yv = ler(a.validation, "validation")
    print(f"treino: {X.shape} | validação: {Xv.shape} | churn no treino: {y.mean():.3f}")

    modelo = RandomForestClassifier(
        n_estimators=a.n_estimators, max_depth=a.max_depth, min_samples_leaf=a.min_samples_leaf,
        class_weight="balanced_subsample", n_jobs=-1, random_state=42)
    modelo.fit(X, y)

    prob = modelo.predict_proba(Xv)[:, 1]
    pred = (prob >= 0.5).astype(int)
    # estas linhas são lidas pelo SageMaker como métricas (metric_definitions do estimator)
    print(f"validation_auc={roc_auc_score(yv, prob):.4f}")
    print(f"validation_recall={recall_score(yv, pred):.4f}")
    print(f"validation_precision={precision_score(yv, pred, zero_division=0):.4f}")

    os.makedirs(a.model_dir, exist_ok=True)
    joblib.dump(modelo, os.path.join(a.model_dir, "model.joblib"))
    print("modelo salvo em", a.model_dir)


if __name__ == "__main__":
    main()
