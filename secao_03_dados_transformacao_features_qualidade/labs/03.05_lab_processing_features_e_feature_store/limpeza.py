#!/usr/bin/env python3
"""Lab 3.5: limpeza. Apaga o feature group (se ainda existir), os dados do offline store e a tabela do Glue.

Roda no terminal do Studio ou no CloudShell, na pasta do lab:  python limpeza.py [nome_da_tabela_do_glue]
O notebook passa o nome da tabela (ele a descobre antes de apagar o grupo). Sem argumento, o script tenta descobri-la.
Mantém s3://BUCKET/dados/processado/ (usado pelos labs de treino).
"""
import sys

import boto3
from botocore.exceptions import ClientError

NOME_FG = "mla-fg-clientes-conecta"

regiao = boto3.session.Session().region_name or "us-east-2"
conta = boto3.client("sts").get_caller_identity()["Account"]
bucket = f"mla-c02-{conta}-{regiao}"
sm = boto3.client("sagemaker", region_name=regiao)
glue = boto3.client("glue", region_name=regiao)
s3 = boto3.resource("s3")

tabela = sys.argv[1] if len(sys.argv) > 1 else None
try:
    d = sm.describe_feature_group(FeatureGroupName=NOME_FG)
    tabela = tabela or d.get("OfflineStoreConfig", {}).get("DataCatalogConfig", {}).get("TableName")
    sm.delete_feature_group(FeatureGroupName=NOME_FG)
    print(f"feature group {NOME_FG} apagado")
except ClientError as e:
    print(f"feature group: {e.response['Error']['Code']} (já apagado, tudo bem)")

if tabela:
    try:
        glue.delete_table(DatabaseName="sagemaker_featurestore", Name=tabela)
        print(f"tabela do Glue {tabela} apagada")
    except ClientError as e:
        print(f"tabela do Glue: {e.response['Error']['Code']}")

for prefixo in ("lab-03-05/feature-store/", "lab-03-05/athena-resultados/"):
    n = sum(1 for _ in s3.Bucket(bucket).objects.filter(Prefix=prefixo))
    s3.Bucket(bucket).objects.filter(Prefix=prefixo).delete()
    print(f"{n} objetos apagados de s3://{bucket}/{prefixo}")
