#!/usr/bin/env python3
"""Lab 2.4: prepara o S3 e gera consultas_prontas.sql com o nome do seu bucket.

Roda no AWS CloudShell ou no terminal do SageMaker AI Studio, na pasta deste lab:  python setup_dados.py
"""
from pathlib import Path

import boto3

conta = boto3.client("sts").get_caller_identity()["Account"]
regiao = boto3.session.Session().region_name or "us-east-2"
bucket = f"mla-c02-{conta}-{regiao}"
s3 = boto3.client("s3", region_name=regiao)

origem = "dados/clientes_conecta.csv"
destino = "lake/raw/clientes/clientes_conecta.csv"
try:
    s3.head_object(Bucket=bucket, Key=origem)
except Exception:
    raise SystemExit(f"Não achei s3://{bucket}/{origem}. Execute antes o notebook do lab 1.5.")

s3.copy_object(CopySource={"Bucket": bucket, "Key": origem}, Bucket=bucket, Key=destino)
print(f"Copiado para s3://{bucket}/{destino}")

modelo = Path(__file__).with_name("consultas.sql").read_text(encoding="utf-8")
pronto = Path(__file__).with_name("consultas_prontas.sql")
pronto.write_text(modelo.replace("{{BUCKET}}", bucket), encoding="utf-8")
print(f"\nSeu bucket: {bucket}")
print(f"Consultas com o bucket preenchido: {pronto.name}")
print(f"Resultados do Athena em: s3://{bucket}/athena-resultados/")
