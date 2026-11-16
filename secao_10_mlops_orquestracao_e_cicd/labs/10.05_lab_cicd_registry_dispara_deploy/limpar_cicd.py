#!/usr/bin/env python3
"""Lab 10.5: apaga tudo o que o lab criou (endpoint de produção, pipeline, build, repositório, regra, roles e alarme).

Rode no AWS CloudShell (usuário administrador):  python limpar_cicd.py
O endpoint mla-churn-prod COBRA POR HORA: confira no fim que ele sumiu.
"""
import boto3
from botocore.exceptions import ClientError

regiao = boto3.session.Session().region_name or "us-east-2"
conta = boto3.client("sts").get_caller_identity()["Account"]
bucket = f"mla-c02-{conta}-{regiao}"
N = {"repo": "mla-churn-deploy", "build": "mla-churn-deploy-build", "pipeline": "mla-churn-deploy-pipeline", "regra": "mla-churn-aprovado",
     "roles": ["mla-cicd-codebuild", "mla-cicd-codepipeline", "mla-cicd-events"], "alarme": "mla-churn-5xx", "endpoint": "mla-churn-prod"}


def tenta(descricao, fn):
    try:
        fn()
        print("ok:", descricao)
    except ClientError as e:
        print(f"aviso: {descricao}: {e.response['Error']['Code']}")


ev = boto3.client("events", region_name=regiao)
tenta("alvos da regra", lambda: ev.remove_targets(Rule=N["regra"], Ids=["pipeline"]))
tenta("regra do EventBridge", lambda: ev.delete_rule(Name=N["regra"]))
tenta("pipeline", lambda: boto3.client("codepipeline", region_name=regiao).delete_pipeline(name=N["pipeline"]))
tenta("projeto do CodeBuild", lambda: boto3.client("codebuild", region_name=regiao).delete_project(name=N["build"]))
tenta("repositório do CodeCommit", lambda: boto3.client("codecommit", region_name=regiao).delete_repository(repositoryName=N["repo"]))
tenta("alarme", lambda: boto3.client("cloudwatch", region_name=regiao).delete_alarms(AlarmNames=[N["alarme"]]))

sm = boto3.client("sagemaker", region_name=regiao)
try:
    cfg = sm.describe_endpoint(EndpointName=N["endpoint"])["EndpointConfigName"]
    tenta("endpoint de produção", lambda: sm.delete_endpoint(EndpointName=N["endpoint"]))
except ClientError:
    print("endpoint de produção: já não existe")
for c in sm.list_endpoint_configs(NameContains=N["endpoint"])["EndpointConfigs"]:
    tenta(f"config {c['EndpointConfigName']}", lambda c=c: sm.delete_endpoint_config(EndpointConfigName=c["EndpointConfigName"]))
for m in sm.list_models(NameContains=N["endpoint"])["Models"]:
    tenta(f"modelo {m['ModelName']}", lambda m=m: sm.delete_model(ModelName=m["ModelName"]))

iam = boto3.client("iam")
for r in N["roles"]:
    try:
        for p in iam.list_role_policies(RoleName=r)["PolicyNames"]:
            iam.delete_role_policy(RoleName=r, PolicyName=p)
        iam.delete_role(RoleName=r)
        print("ok: role", r)
    except ClientError as e:
        print(f"aviso: role {r}: {e.response['Error']['Code']}")

s3 = boto3.resource("s3")
n = sum(1 for _ in s3.Bucket(bucket).objects.filter(Prefix=f"{N['pipeline']}/"))
s3.Bucket(bucket).objects.filter(Prefix=f"{N['pipeline']}/").delete()
print(f"{n} artefatos do pipeline apagados do S3")
print("\nConfira em SageMaker AI > Endpoints que não restou nenhum endpoint.")
