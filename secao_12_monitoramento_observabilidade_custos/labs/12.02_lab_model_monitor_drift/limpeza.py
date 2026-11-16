#!/usr/bin/env python3
"""Lab 12.2: limpeza de emergência. Apaga os schedules do Model Monitor e o endpoint mla-churn-monitorado.

Rode se o notebook foi interrompido:  python limpeza.py
"""
import time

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


for s in sm.list_monitoring_schedules(NameContains="mla-monitor")["MonitoringScheduleSummaries"]:
    tenta(f"schedule {s['MonitoringScheduleName']}", lambda s=s: sm.delete_monitoring_schedule(MonitoringScheduleName=s["MonitoringScheduleName"]))
time.sleep(20)
try:
    cfg = sm.describe_endpoint(EndpointName="mla-churn-monitorado")["EndpointConfigName"]
    tenta("endpoint", lambda: sm.delete_endpoint(EndpointName="mla-churn-monitorado"))
    tenta("config", lambda: sm.delete_endpoint_config(EndpointConfigName=cfg))
except ClientError:
    print("endpoint: já não existe")
for m in sm.list_models(NameContains="mla-churn-monitorado")["Models"]:
    tenta(f"modelo {m['ModelName']}", lambda m=m: sm.delete_model(ModelName=m["ModelName"]))
