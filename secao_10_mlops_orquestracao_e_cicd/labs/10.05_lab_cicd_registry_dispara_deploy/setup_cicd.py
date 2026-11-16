#!/usr/bin/env python3
"""Lab 10.5: cria toda a automação de CI/CD (roles, alarme, repositório, build, pipeline e regra do EventBridge).

Rode no AWS CloudShell (com o seu usuário administrador), na pasta do lab:  python setup_cicd.py
Opcional: --role-arn <role de execução do SageMaker>  (se omitido, é descoberta pelo domínio do Studio)

Cadeia criada:
  Model Registry (versão Approved) -> EventBridge -> CodePipeline -> CodeBuild (deploy_endpoint.py) -> endpoint com blue/green
"""
import argparse
import json
import time
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

N = {"repo": "mla-churn-deploy", "build": "mla-churn-deploy-build", "pipeline": "mla-churn-deploy-pipeline",
     "regra": "mla-churn-aprovado", "role_build": "mla-cicd-codebuild", "role_pipe": "mla-cicd-codepipeline",
     "role_events": "mla-cicd-events", "alarme": "mla-churn-5xx", "endpoint": "mla-churn-prod"}
AQUI = Path(__file__).resolve().parent

regiao = boto3.session.Session().region_name or "us-east-2"
conta = boto3.client("sts").get_caller_identity()["Account"]
bucket = f"mla-c02-{conta}-{regiao}"
iam = boto3.client("iam")
sm = boto3.client("sagemaker", region_name=regiao)


def role_do_studio(arg):
    if arg:
        return arg
    d = sm.list_domains()["Domains"][0]["DomainId"]
    return sm.describe_domain(DomainId=d)["DefaultUserSettings"]["ExecutionRole"]


def criar_role(nome, servico, politica):
    confianca = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": servico}, "Action": "sts:AssumeRole"}]}
    try:
        arn = iam.create_role(RoleName=nome, AssumeRolePolicyDocument=json.dumps(confianca),
                              Tags=[{"Key": "curso", "Value": "mla-c02"}, {"Key": "lab", "Value": "10-05"}])["Role"]["Arn"]
        print("role criada:", nome)
    except ClientError as e:
        if e.response["Error"]["Code"] != "EntityAlreadyExists":
            raise
        arn = iam.get_role(RoleName=nome)["Role"]["Arn"]
        print("role já existe:", nome)
    iam.put_role_policy(RoleName=nome, PolicyName="mla-lab-10-05", PolicyDocument=json.dumps(politica))
    return arn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--role-arn", default=None)
    a = ap.parse_args()
    sm_role = role_do_studio(a.role_arn)
    pipeline_arn = f"arn:aws:codepipeline:{regiao}:{conta}:{N['pipeline']}"
    print(f"conta {conta} | região {regiao} | role do SageMaker: {sm_role}\n")

    # 1) alarme que vigia erros 5XX do endpoint (base do rollback automático)
    boto3.client("cloudwatch", region_name=regiao).put_metric_alarm(
        AlarmName=N["alarme"], Namespace="AWS/SageMaker", MetricName="Invocation5XXErrors", Statistic="Sum", Period=60,
        EvaluationPeriods=1, Threshold=1, ComparisonOperator="GreaterThanOrEqualToThreshold", TreatMissingData="notBreaching",
        Dimensions=[{"Name": "EndpointName", "Value": N["endpoint"]}, {"Name": "VariantName", "Value": "AllTraffic"}],
        AlarmDescription="Rollback do deploy do modelo de churn (lab 10.5)")
    print("alarme criado:", N["alarme"])

    # 2) roles com o mínimo necessário
    build_arn = criar_role(N["role_build"], "codebuild.amazonaws.com", {"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Action": ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"], "Resource": "*"},
        {"Effect": "Allow", "Action": ["sagemaker:ListModelPackages", "sagemaker:DescribeModelPackage", "sagemaker:CreateModel",
                                       "sagemaker:CreateEndpointConfig", "sagemaker:CreateEndpoint", "sagemaker:UpdateEndpoint",
                                       "sagemaker:DescribeEndpoint", "sagemaker:DescribeEndpointConfig", "sagemaker:InvokeEndpoint",
                                       "sagemaker:AddTags"], "Resource": "*"},
        {"Effect": "Allow", "Action": "cloudwatch:DescribeAlarms", "Resource": "*"},
        {"Effect": "Allow", "Action": "iam:PassRole", "Resource": sm_role},
        {"Effect": "Allow", "Action": ["s3:GetObject", "s3:GetObjectVersion", "s3:PutObject", "s3:GetBucketLocation"], "Resource": f"arn:aws:s3:::{bucket}/*"}]})
    pipe_arn = criar_role(N["role_pipe"], "codepipeline.amazonaws.com", {"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Action": ["s3:GetObject", "s3:GetObjectVersion", "s3:PutObject", "s3:GetBucketLocation"], "Resource": f"arn:aws:s3:::{bucket}/*"},
        {"Effect": "Allow", "Action": ["codecommit:GetBranch", "codecommit:GetCommit", "codecommit:UploadArchive",
                                       "codecommit:GetUploadArchiveStatus", "codecommit:CancelUploadArchive"], "Resource": "*"},
        {"Effect": "Allow", "Action": ["codebuild:StartBuild", "codebuild:BatchGetBuilds"], "Resource": "*"}]})
    eventos_arn = criar_role(N["role_events"], "events.amazonaws.com", {"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Action": "codepipeline:StartPipelineExecution", "Resource": pipeline_arn}]})
    print("aguardando a propagação das roles...")
    time.sleep(15)

    # 3) repositório com o código do deploy
    cc = boto3.client("codecommit", region_name=regiao)
    try:
        cc.create_repository(repositoryName=N["repo"], repositoryDescription="Deploy do modelo de churn (lab 10.5)",
                             tags={"curso": "mla-c02", "lab": "10-05"})
        pai = None
        for arquivo in ("buildspec.yml", "deploy_endpoint.py"):
            args = dict(repositoryName=N["repo"], branchName="main", fileContent=(AQUI / arquivo).read_bytes(), filePath=arquivo,
                        commitMessage=f"adiciona {arquivo}")
            if pai:
                args["parentCommitId"] = pai
            pai = cc.put_file(**args)["commitId"]
        print("repositório criado com buildspec.yml e deploy_endpoint.py")
    except ClientError as e:
        if e.response["Error"]["Code"] != "RepositoryNameExistsException":
            raise
        print("repositório já existe:", N["repo"])

    # 4) projeto do CodeBuild
    cb = boto3.client("codebuild", region_name=regiao)
    try:
        cb.create_project(
            name=N["build"], source={"type": "CODEPIPELINE"}, artifacts={"type": "CODEPIPELINE"}, serviceRole=build_arn, timeoutInMinutes=40,
            environment={"type": "LINUX_CONTAINER", "image": "aws/codebuild/standard:7.0", "computeType": "BUILD_GENERAL1_SMALL",
                         "environmentVariables": [{"name": "ROLE_ARN", "value": sm_role, "type": "PLAINTEXT"}]},
            tags=[{"key": "curso", "value": "mla-c02"}, {"key": "lab", "value": "10-05"}])
        print("projeto do CodeBuild criado")
    except ClientError as e:
        if e.response["Error"]["Code"] != "ResourceAlreadyExistsException":
            raise
        print("projeto do CodeBuild já existe")

    # 5) pipeline: fonte (CodeCommit) -> deploy (CodeBuild). Ao ser criado, ele já faz a primeira execução.
    cp = boto3.client("codepipeline", region_name=regiao)
    try:
        cp.create_pipeline(pipeline={
            "name": N["pipeline"], "roleArn": pipe_arn, "artifactStore": {"type": "S3", "location": bucket},
            "stages": [
                {"name": "Fonte", "actions": [{"name": "Codigo", "actionTypeId": {"category": "Source", "owner": "AWS", "provider": "CodeCommit", "version": "1"},
                                               "configuration": {"RepositoryName": N["repo"], "BranchName": "main", "PollForSourceChanges": "false"},
                                               "outputArtifacts": [{"name": "codigo"}]}]},
                {"name": "Deploy", "actions": [{"name": "AtualizarEndpoint", "actionTypeId": {"category": "Build", "owner": "AWS", "provider": "CodeBuild", "version": "1"},
                                                "configuration": {"ProjectName": N["build"]}, "inputArtifacts": [{"name": "codigo"}],
                                                "outputArtifacts": [{"name": "saida"}]}]}]},
            tags=[{"key": "curso", "value": "mla-c02"}, {"key": "lab", "value": "10-05"}])
        print("pipeline criado (a primeira execução já começou)")
    except ClientError as e:
        if e.response["Error"]["Code"] != "PipelineNameInUseException":
            raise
        print("pipeline já existe")

    # 6) regra do EventBridge: versão aprovada no Model Registry -> inicia o pipeline
    ev = boto3.client("events", region_name=regiao)
    padrao = (AQUI / "regra-eventbridge.json").read_text(encoding="utf-8")
    ev.put_rule(Name=N["regra"], EventPattern=padrao, State="ENABLED", Description="Aprovou o modelo de churn: dispara o deploy (lab 10.5)")
    ev.put_targets(Rule=N["regra"], Targets=[{"Id": "pipeline", "Arn": pipeline_arn, "RoleArn": eventos_arn}])
    print("regra do EventBridge criada:", N["regra"])

    print("\nPronto. Acompanhe em CodePipeline > mla-churn-deploy-pipeline.")
    print("Depois, aprove uma nova versão em SageMaker AI > Models > Model registry > mla-churn-xgb para disparar o deploy.")


if __name__ == "__main__":
    main()
