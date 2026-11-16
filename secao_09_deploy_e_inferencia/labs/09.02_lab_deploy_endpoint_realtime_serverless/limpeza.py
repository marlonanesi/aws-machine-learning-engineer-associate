#!/usr/bin/env python3
"""Lab 9.2: limpeza de emergência. Apaga os endpoints mla-churn-*, as configs, os modelos e as políticas de escala.

Rode se o notebook foi interrompido antes da limpeza:  python limpeza.py
"""
import boto3
from botocore.exceptions import ClientError

regiao = boto3.session.Session().region_name or "us-east-2"
sm = boto3.client("sagemaker", region_name=regiao)
aas = boto3.client("application-autoscaling", region_name=regiao)


def tenta(descricao, fn):
    try:
        fn()
        print("ok:", descricao)
    except ClientError as e:
        print(f"aviso: {descricao}: {e.response['Error']['Code']}")


for e in sm.list_endpoints(NameContains="mla-churn-")["Endpoints"]:
    nome = e["EndpointName"]
    recurso = f"endpoint/{nome}/variant/AllTraffic"
    tenta(f"política de escala de {nome}", lambda: aas.delete_scaling_policy(
        PolicyName="mla-churn-invocacoes", ServiceNamespace="sagemaker", ResourceId=recurso, ScalableDimension="sagemaker:variant:DesiredInstanceCount"))
    tenta(f"alvo de escala de {nome}", lambda: aas.deregister_scalable_target(
        ServiceNamespace="sagemaker", ResourceId=recurso, ScalableDimension="sagemaker:variant:DesiredInstanceCount"))
    cfg = sm.describe_endpoint(EndpointName=nome)["EndpointConfigName"]
    tenta(f"endpoint {nome}", lambda: sm.delete_endpoint(EndpointName=nome))
    tenta(f"config {cfg}", lambda: sm.delete_endpoint_config(EndpointConfigName=cfg))

for m in sm.list_models(NameContains="mla-churn-modelo")["Models"]:
    tenta(f"modelo {m['ModelName']}", lambda: sm.delete_model(ModelName=m["ModelName"]))
