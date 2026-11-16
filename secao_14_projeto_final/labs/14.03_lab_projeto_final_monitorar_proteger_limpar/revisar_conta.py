#!/usr/bin/env python3
"""Lab 14.3: revisão da conta (somente leitura, exceto o orçamento opcional).

Rode no AWS CloudShell (usuário administrador):
    python revisar_conta.py                         # CloudTrail das últimas 24 h e permissões da role do Studio
    python revisar_conta.py --orcamento 5 voce@exemplo.com   # cria o orçamento mensal mla-orcamento-curso (US$ 5) com aviso por e-mail

1. CloudTrail: quem criou endpoints, guardrails, knowledge bases e chaves nas últimas 24 horas (Event history, sem custo).
2. IAM: políticas da role de execução do Studio e serviços que ela PODE usar mas NUNCA usou (candidatos a corte, menor privilégio).
3. Orçamento (opcional): AWS Budgets com alerta em 80% do valor real e em 100% do previsto.
"""
import argparse
import datetime as dt
import time

import boto3
from botocore.exceptions import ClientError

EVENTOS = ["CreateEndpoint", "CreateGuardrail", "CreateKnowledgeBase", "CreateTrainingJob", "CreateKey", "PutRolePolicy", "AttachRolePolicy"]


def cloudtrail(regiao):
    print("=== CloudTrail (Event history, últimas 24 h) ===")
    ct = boto3.client("cloudtrail", region_name=regiao)
    inicio = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24)
    for ev in EVENTOS:
        try:
            achados = ct.lookup_events(LookupAttributes=[{"AttributeKey": "EventName", "AttributeValue": ev}], StartTime=inicio, MaxResults=5)["Events"]
        except ClientError as e:
            print(f"  {ev}: não consegui consultar ({e.response['Error']['Code']})")
            continue
        for a in achados:
            print(f"  {a['EventTime']:%d/%m %H:%M}  {ev:20} por {a.get('Username', '?')}")
        if not achados:
            print(f"  {ev}: nenhum evento")
    print("  (InvokeEndpoint e as chamadas de inferência do Bedrock são eventos de dados: só aparecem se você criar uma trilha com eles.)\n")


def role_do_studio(regiao):
    sm = boto3.client("sagemaker", region_name=regiao)
    dominios = sm.list_domains()["Domains"]
    if not dominios:
        return None
    d = sm.describe_domain(DomainId=dominios[0]["DomainId"])
    return d["DefaultUserSettings"]["ExecutionRole"]


def permissoes(regiao):
    print("=== IAM: role de execução do Studio ===")
    arn = role_do_studio(regiao)
    if not arn:
        print("  nenhum domínio do Studio encontrado.\n")
        return
    nome = arn.split("/")[-1]
    iam = boto3.client("iam")
    print("  role:", nome)
    for p in iam.list_attached_role_policies(RoleName=nome)["AttachedPolicies"]:
        print("  gerenciada:", p["PolicyName"])
    for n in iam.list_role_policies(RoleName=nome)["PolicyNames"]:
        print("  em linha:  ", n)
    job = iam.generate_service_last_accessed_details(Arn=arn)["JobId"]
    for _ in range(20):
        r = iam.get_service_last_accessed_details(JobId=job)
        if r["JobStatus"] != "IN_PROGRESS":
            break
        time.sleep(3)
    usados = [s["ServiceName"] for s in r.get("ServicesLastAccessed", []) if s.get("LastAuthenticated")]
    nunca = [s["ServiceName"] for s in r.get("ServicesLastAccessed", []) if not s.get("LastAuthenticated")]
    print(f"  serviços usados pela role ({len(usados)}):", ", ".join(sorted(usados)[:20]) or "-")
    print(f"  serviços permitidos e NUNCA usados ({len(nunca)}):", ", ".join(sorted(nunca)[:20]) or "-")
    print("  Num ambiente real, você cortaria o que sobra. É o princípio do MENOR PRIVILÉGIO (a lista pode levar horas para refletir uso recente).\n")


def orcamento(valor, email):
    conta = boto3.client("sts").get_caller_identity()["Account"]
    b = boto3.client("budgets", region_name="us-east-1")
    inscrito = [{"SubscriptionType": "EMAIL", "Address": email}]
    try:
        b.create_budget(AccountId=conta, Budget={
            "BudgetName": "mla-orcamento-curso", "BudgetType": "COST", "TimeUnit": "MONTHLY",
            "BudgetLimit": {"Amount": str(valor), "Unit": "USD"}},
            NotificationsWithSubscribers=[
                {"Notification": {"NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN", "Threshold": 80, "ThresholdType": "PERCENTAGE"}, "Subscribers": inscrito},
                {"Notification": {"NotificationType": "FORECASTED", "ComparisonOperator": "GREATER_THAN", "Threshold": 100, "ThresholdType": "PERCENTAGE"}, "Subscribers": inscrito}])
        print(f"orçamento mla-orcamento-curso criado: US$ {valor}/mês, avisos para {email}")
    except ClientError as e:
        print("orçamento:", e.response["Error"]["Code"], "-", e.response["Error"]["Message"][:100])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orcamento", nargs=2, metavar=("VALOR_USD", "EMAIL"), help="cria o orçamento mensal do curso")
    a = ap.parse_args()
    regiao = boto3.session.Session().region_name or "us-east-2"
    print("Região:", regiao, "\n")
    cloudtrail(regiao)
    permissoes(regiao)
    if a.orcamento:
        orcamento(float(a.orcamento[0]), a.orcamento[1])


if __name__ == "__main__":
    main()
