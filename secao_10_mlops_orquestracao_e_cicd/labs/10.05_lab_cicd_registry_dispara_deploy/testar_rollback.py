#!/usr/bin/env python3
"""Lab 10.5: força o alarme em ALARM enquanto o endpoint está sendo atualizado, para ver o rollback automático.

Rode no CloudShell DURANTE uma atualização do endpoint (status Updating):  python testar_rollback.py
O alarme volta sozinho ao estado OK na próxima avaliação, por isso o script o força repetidamente.
"""
import time

import boto3

ENDPOINT, ALARME = "mla-churn-prod", "mla-churn-5xx"
regiao = boto3.session.Session().region_name or "us-east-2"
sm = boto3.client("sagemaker", region_name=regiao)
cw = boto3.client("cloudwatch", region_name=regiao)

limite = time.time() + 15 * 60
while time.time() < limite:
    status = sm.describe_endpoint(EndpointName=ENDPOINT)["EndpointStatus"]
    if status != "Updating":
        print("endpoint não está em atualização (status:", status + "). Dispare um novo deploy e rode de novo.")
        break
    cw.set_alarm_state(AlarmName=ALARME, StateValue="ALARM", StateReason="Teste de rollback do lab 10.5")
    print("alarme forçado para ALARM | endpoint:", status)
    time.sleep(15)
