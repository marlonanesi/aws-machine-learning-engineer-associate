#!/usr/bin/env python3
"""Lab 12.4: liga (ou desliga) o log de invocação do Amazon Bedrock no CloudWatch Logs.

Rode no AWS CloudShell (usuário administrador), na pasta do lab:
    python habilitar_logs_bedrock.py            liga
    python habilitar_logs_bedrock.py --desligar desliga e apaga a role e o log group
Cria o log group /mla/bedrock/invocacoes e a role mla-bedrock-logs (confiança no serviço do Bedrock, só para gravar nesse log group).
"""
import json
import sys
import time

import boto3
from botocore.exceptions import ClientError

LOG_GROUP, ROLE = "/mla/bedrock/invocacoes", "mla-bedrock-logs"
regiao = boto3.session.Session().region_name or "us-east-2"
conta = boto3.client("sts").get_caller_identity()["Account"]
bedrock = boto3.client("bedrock", region_name=regiao)
logs = boto3.client("logs", region_name=regiao)
iam = boto3.client("iam")


def ligar():
    try:
        logs.create_log_group(logGroupName=LOG_GROUP, tags={"curso": "mla-c02", "lab": "12-04"})
    except ClientError as e:
        if e.response["Error"]["Code"] != "ResourceAlreadyExistsException":
            raise
    logs.put_retention_policy(logGroupName=LOG_GROUP, retentionInDays=7)     # retenção curta: logs de prompt podem ter dados pessoais
    confianca = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "bedrock.amazonaws.com"}, "Action": "sts:AssumeRole",
                 "Condition": {"StringEquals": {"aws:SourceAccount": conta}, "ArnLike": {"aws:SourceArn": f"arn:aws:bedrock:{regiao}:{conta}:*"}}}]}
    try:
        arn = iam.create_role(RoleName=ROLE, AssumeRolePolicyDocument=json.dumps(confianca))["Role"]["Arn"]
    except ClientError as e:
        if e.response["Error"]["Code"] != "EntityAlreadyExists":
            raise
        arn = iam.get_role(RoleName=ROLE)["Role"]["Arn"]
    iam.put_role_policy(RoleName=ROLE, PolicyName="gravar-logs", PolicyDocument=json.dumps({"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Action": ["logs:CreateLogStream", "logs:PutLogEvents"], "Resource": f"arn:aws:logs:{regiao}:{conta}:log-group:{LOG_GROUP}:*"}]}))
    time.sleep(12)
    bedrock.put_model_invocation_logging_configuration(loggingConfig={
        "cloudWatchConfig": {"logGroupName": LOG_GROUP, "roleArn": arn},
        "textDataDeliveryEnabled": True, "imageDataDeliveryEnabled": False, "embeddingDataDeliveryEnabled": False})
    print("log de invocação do Bedrock LIGADO em", LOG_GROUP)


def desligar():
    for fn, desc in ((lambda: bedrock.delete_model_invocation_logging_configuration(), "configuração de log"),
                     (lambda: logs.delete_log_group(logGroupName=LOG_GROUP), "log group")):
        try:
            fn()
            print("ok:", desc)
        except ClientError as e:
            print(f"aviso: {desc}: {e.response['Error']['Code']}")
    try:
        for p in iam.list_role_policies(RoleName=ROLE)["PolicyNames"]:
            iam.delete_role_policy(RoleName=ROLE, PolicyName=p)
        iam.delete_role(RoleName=ROLE)
        print("ok: role", ROLE)
    except ClientError as e:
        print(f"aviso: role: {e.response['Error']['Code']}")


if __name__ == "__main__":
    desligar() if "--desligar" in sys.argv else ligar()
