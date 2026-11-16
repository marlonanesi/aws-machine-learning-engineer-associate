#!/usr/bin/env python3
"""Passo de deploy do CI/CD (lab 10.5). Roda dentro do CodeBuild.

1. Pega a versão APROVADA mais recente do grupo do Model Registry.
2. Cria o modelo e a endpoint config dessa versão.
3. Cria o endpoint (primeira vez) ou o atualiza com blue/green e rollback automático por alarme do CloudWatch.
4. Confere o resultado: se o SageMaker reverteu, o build falha. Depois faz um teste de fumaça.

Variáveis de ambiente: GRUPO, ENDPOINT, ROLE_ARN, ALARME, ESTRATEGIA (ALL_AT_ONCE, CANARY ou LINEAR).
"""
import os
import sys
import time

import boto3
from botocore.exceptions import ClientError

GRUPO = os.environ.get("GRUPO", "mla-churn-xgb")
ENDPOINT = os.environ.get("ENDPOINT", "mla-churn-prod")
ROLE_ARN = os.environ["ROLE_ARN"]
ALARME = os.environ.get("ALARME", "mla-churn-5xx")
ESTRATEGIA = os.environ.get("ESTRATEGIA", "ALL_AT_ONCE")
LINHA_TESTE = "24,0.1,1,0,5.0,7.0,0,0.05,0,0,0,1,0,0,1,0,0,0,0,1,0"   # 21 features de um cliente típico

sm = boto3.client("sagemaker")


def config_de_deploy():
    roteamento = {
        "ALL_AT_ONCE": {"Type": "ALL_AT_ONCE", "WaitIntervalInSeconds": 60},
        "CANARY": {"Type": "CANARY", "CanarySize": {"Type": "CAPACITY_PERCENT", "Value": 50}, "WaitIntervalInSeconds": 120},
        "LINEAR": {"Type": "LINEAR", "LinearStepSize": {"Type": "CAPACITY_PERCENT", "Value": 50}, "WaitIntervalInSeconds": 120},
    }[ESTRATEGIA]
    return {
        "BlueGreenUpdatePolicy": {"TrafficRoutingConfiguration": roteamento, "TerminationWaitInSeconds": 60, "MaximumExecutionTimeoutInSeconds": 1800},
        "AutoRollbackConfiguration": {"Alarms": [{"AlarmName": ALARME}]},
    }


def main():
    pacotes = sm.list_model_packages(ModelPackageGroupName=GRUPO, ModelApprovalStatus="Approved", SortBy="CreationTime",
                                     SortOrder="Descending")["ModelPackageSummaryList"]
    if not pacotes:
        sys.exit(f"Nenhuma versão aprovada em {GRUPO}. Aprove uma versão no Model Registry.")
    pacote = pacotes[0]["ModelPackageArn"]
    print("versão aprovada:", pacote)

    nome = f"{ENDPOINT}-{time.strftime('%Y%m%d%H%M%S')}"
    sm.create_model(ModelName=nome, ExecutionRoleArn=ROLE_ARN, Containers=[{"ModelPackageName": pacote}])
    sm.create_endpoint_config(EndpointConfigName=nome, ProductionVariants=[
        {"VariantName": "AllTraffic", "ModelName": nome, "InstanceType": "ml.m5.large", "InitialInstanceCount": 1}])

    try:
        atual = sm.describe_endpoint(EndpointName=ENDPOINT)
    except ClientError:
        atual = None

    if atual is None:
        print("endpoint novo:", ENDPOINT)
        sm.create_endpoint(EndpointName=ENDPOINT, EndpointConfigName=nome)
    else:
        print(f"atualizando {ENDPOINT} com blue/green ({ESTRATEGIA}) e rollback pelo alarme {ALARME}")
        sm.update_endpoint(EndpointName=ENDPOINT, EndpointConfigName=nome, DeploymentConfig=config_de_deploy())

    time.sleep(20)
    while True:
        d = sm.describe_endpoint(EndpointName=ENDPOINT)
        print("status:", d["EndpointStatus"], "| config:", d["EndpointConfigName"])
        if d["EndpointStatus"] in ("InService", "Failed"):
            break
        time.sleep(30)

    if d["EndpointStatus"] == "Failed" or d["EndpointConfigName"] != nome:
        sys.exit(f"Deploy NÃO concluído: o endpoint voltou para {d['EndpointConfigName']} (rollback) ou falhou.")

    runtime = boto3.client("sagemaker-runtime")
    r = runtime.invoke_endpoint(EndpointName=ENDPOINT, ContentType="text/csv", Body=LINHA_TESTE)
    print("teste de fumaça, probabilidade de churn:", r["Body"].read().decode())
    print("deploy concluído:", nome)


if __name__ == "__main__":
    main()
