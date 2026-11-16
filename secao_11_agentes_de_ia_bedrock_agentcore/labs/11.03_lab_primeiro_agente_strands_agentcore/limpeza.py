#!/usr/bin/env python3
"""Lab 11.3: apaga o agente publicado no AgentCore Runtime e os recursos que o toolkit criou (melhor esforço).

Rode no AWS CloudShell (usuário administrador):  python limpeza.py
Se preferir, use o comando do toolkit na pasta do lab:  agentcore destroy
"""
import boto3
from botocore.exceptions import ClientError

regiao = boto3.session.Session().region_name or "us-east-2"
PREFIXO = "mla_agente"


def tenta(descricao, fn):
    try:
        fn()
        print("ok:", descricao)
    except ClientError as e:
        print(f"aviso: {descricao}: {e.response['Error']['Code']}")


ctl = boto3.client("bedrock-agentcore-control", region_name=regiao)
try:
    runtimes = ctl.list_agent_runtimes()["agentRuntimes"]
except ClientError as e:
    raise SystemExit(f"Não consegui listar os runtimes: {e.response['Error']['Code']}")

for r in runtimes:
    if r["agentRuntimeName"].startswith(PREFIXO):
        tenta(f"runtime {r['agentRuntimeName']}", lambda r=r: ctl.delete_agent_runtime(agentRuntimeId=r["agentRuntimeId"]))

ecr = boto3.client("ecr", region_name=regiao)
for repo in ecr.describe_repositories().get("repositories", []):
    if PREFIXO in repo["repositoryName"]:
        tenta(f"repositório ECR {repo['repositoryName']}", lambda repo=repo: ecr.delete_repository(repositoryName=repo["repositoryName"], force=True))

cb = boto3.client("codebuild", region_name=regiao)
for p in cb.list_projects()["projects"]:
    if PREFIXO in p:
        tenta(f"projeto CodeBuild {p}", lambda p=p: cb.delete_project(name=p))

print("\nConfira também IAM > Roles (roles AmazonBedrockAgentCoreSDK*) e CloudWatch > Log groups (/aws/bedrock-agentcore/*).")
