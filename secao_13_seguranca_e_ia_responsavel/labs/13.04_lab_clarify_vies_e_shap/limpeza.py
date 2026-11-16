#!/usr/bin/env python3
"""Lab 13.4: limpeza de emergência. Apaga modelos e endpoints temporários do Clarify (nomes mla-churn-clarify*).

Rode se o notebook foi interrompido:  python limpeza.py
"""
import boto3
from botocore.exceptions import ClientError

regiao = boto3.session.Session().region_name or "us-east-2"
sm = boto3.client("sagemaker", region_name=regiao)


def tenta(descricao, fn):
    try:
        fn()
        print("ok:", descricao)
    except ClientError as e:
        print(f"aviso: {descricao}: {e.response['Error']['Code']}")


for e in sm.list_endpoints(NameContains="clarify")["Endpoints"]:
    nome = e["EndpointName"]
    cfg = sm.describe_endpoint(EndpointName=nome)["EndpointConfigName"]
    tenta(f"endpoint {nome}", lambda: sm.delete_endpoint(EndpointName=nome))
    tenta(f"config {cfg}", lambda: sm.delete_endpoint_config(EndpointConfigName=cfg))
for m in sm.list_models(NameContains="mla-churn-clarify")["Models"]:
    tenta(f"modelo {m['ModelName']}", lambda m=m: sm.delete_model(ModelName=m["ModelName"]))
