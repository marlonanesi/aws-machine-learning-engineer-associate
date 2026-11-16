#!/usr/bin/env python3
"""Lab 12.4: limpeza de emergência. Apaga alarmes, dashboard, tópico SNS e o endpoint mla-churn-obs.

O log de invocação do Bedrock é desligado à parte, no CloudShell:  python habilitar_logs_bedrock.py --desligar
"""
import boto3
from botocore.exceptions import ClientError

regiao = boto3.session.Session().region_name or "us-east-2"
cw = boto3.client("cloudwatch", region_name=regiao)
sns = boto3.client("sns", region_name=regiao)
sm = boto3.client("sagemaker", region_name=regiao)


def tenta(descricao, fn):
    try:
        fn()
        print("ok:", descricao)
    except ClientError as e:
        print(f"aviso: {descricao}: {e.response['Error']['Code']}")


tenta("alarmes", lambda: cw.delete_alarms(AlarmNames=["mla-endpoint-erros-4xx", "mla-endpoint-latencia", "mla-bedrock-tokens-saida"]))
tenta("dashboard", lambda: cw.delete_dashboards(DashboardNames=["mla-ml-ia"]))
for t in sns.list_topics()["Topics"]:
    if t["TopicArn"].endswith(":mla-alertas"):
        tenta("tópico SNS", lambda t=t: sns.delete_topic(TopicArn=t["TopicArn"]))
try:
    cfg = sm.describe_endpoint(EndpointName="mla-churn-obs")["EndpointConfigName"]
    tenta("endpoint", lambda: sm.delete_endpoint(EndpointName="mla-churn-obs"))
    tenta("config", lambda: sm.delete_endpoint_config(EndpointConfigName=cfg))
except ClientError:
    print("endpoint: já não existe")
for m in sm.list_models(NameContains="mla-churn-obs")["Models"]:
    tenta(f"modelo {m['ModelName']}", lambda m=m: sm.delete_model(ModelName=m["ModelName"]))
