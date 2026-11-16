#!/usr/bin/env python3
"""Lab 14.3: limpeza total do curso MLA-C02.

Rode no AWS CloudShell (usuário administrador), com a pasta do curso enviada ao CloudShell:
    python limpeza_total.py                       # mostra o plano e pede confirmação
    python limpeza_total.py --sim                 # executa sem perguntar
    python limpeza_total.py --sim --apagar-studio --apagar-bucket   # também apaga o domínio do Studio e o bucket do curso

O que faz, nesta ordem (tudo em melhor esforço: um erro não interrompe os demais):
  1. Recursos do projeto final: endpoint mla-churn-final, guardrail, alarmes, tópico SNS e orçamento.
  2. Roda os scripts de limpeza de cada lab (os que não têm script, como o MLflow, são tratados aqui mesmo).
  3. Opcional: domínio do Studio (espaços, apps, perfis) e o bucket s3://mla-c02-<conta>-<região>.
  4. Roda o inventário de recursos para você conferir que nada ficou cobrando.
O Cost Explorer e o Free Tier (console de Billing) são conferidos à mão: veja o roteiro.
"""
import argparse
import pathlib
import subprocess
import sys
import time

import boto3
from botocore.exceptions import ClientError

RAIZ = pathlib.Path(__file__).resolve().parents[3]
SCRIPTS = [  # (padrão da pasta do lab, script): dos mais caros para os mais baratos
    ("secao_10_*/labs/10.05_*", "limpar_cicd.py"),
    ("secao_11_*/labs/11.03_*", "limpeza.py"),
    ("secao_09_*/labs/09.02_*", "limpeza.py"),
    ("secao_12_*/labs/12.02_*", "limpeza.py"),
    ("secao_12_*/labs/12.04_*", "limpeza.py"),
    ("secao_13_*/labs/13.04_*", "limpeza.py"),
    ("secao_13_*/labs/13.02_*", "limpar_seguranca.py"),
    ("secao_08_*/labs/08.06_*", "limpeza.py"),
    ("secao_04_*/labs/04.03_*", "limpeza.py"),
    ("secao_03_*/labs/03.05_*", "limpeza.py"),
]

regiao = boto3.session.Session().region_name or "us-east-2"
conta = boto3.client("sts").get_caller_identity()["Account"]
BUCKET = f"mla-c02-{conta}-{regiao}"
sm = boto3.client("sagemaker", region_name=regiao)


def tenta(descricao, fn):
    try:
        fn()
        print("  ok:", descricao)
    except ClientError as e:
        print(f"  aviso: {descricao}: {e.response['Error']['Code']}")
    except Exception as e:  # noqa: BLE001
        print(f"  aviso: {descricao}: {str(e)[:90]}")


def projeto_final():
    print("\n[1] Recursos do projeto final")
    for e in sm.list_endpoints(NameContains="mla-churn-final")["Endpoints"]:
        tenta(f"endpoint {e['EndpointName']}", lambda e=e: sm.delete_endpoint(EndpointName=e["EndpointName"]))
    for c in sm.list_endpoint_configs(NameContains="mla-churn-final")["EndpointConfigs"]:
        tenta(f"endpoint config {c['EndpointConfigName']}", lambda c=c: sm.delete_endpoint_config(EndpointConfigName=c["EndpointConfigName"]))
    for m in sm.list_models(NameContains="mla-churn-final")["Models"]:
        tenta(f"modelo {m['ModelName']}", lambda m=m: sm.delete_model(ModelName=m["ModelName"]))

    br = boto3.client("bedrock", region_name=regiao)
    for g in br.list_guardrails()["guardrails"]:
        if g["name"] in ("mla-guardrail-final", "mla-guardrail-atendimento"):
            tenta(f"guardrail {g['name']}", lambda g=g: br.delete_guardrail(guardrailIdentifier=g["id"]))

    cw = boto3.client("cloudwatch", region_name=regiao)
    alarmes = [a["AlarmName"] for a in cw.describe_alarms(AlarmNamePrefix="mla-")["MetricAlarms"]]
    if alarmes:
        tenta(f"{len(alarmes)} alarmes mla-*", lambda: cw.delete_alarms(AlarmNames=alarmes))
    for d in cw.list_dashboards(DashboardNamePrefix="mla-")["DashboardEntries"]:
        tenta(f"dashboard {d['DashboardName']}", lambda d=d: cw.delete_dashboards(DashboardNames=[d["DashboardName"]]))

    sns = boto3.client("sns", region_name=regiao)
    for t in sns.list_topics()["Topics"]:
        if t["TopicArn"].split(":")[-1].startswith("mla-"):
            tenta(f"tópico {t['TopicArn'].split(':')[-1]}", lambda t=t: sns.delete_topic(TopicArn=t["TopicArn"]))

    tenta("orçamento mla-orcamento-curso", lambda: boto3.client("budgets", region_name="us-east-1").delete_budget(AccountId=conta, BudgetName="mla-orcamento-curso"))


def scripts_dos_labs():
    print("\n[2] Scripts de limpeza dos labs")
    for padrao, script in SCRIPTS:
        pastas = sorted(RAIZ.glob(padrao))
        if not pastas or not (pastas[0] / script).exists():
            print(f"  (sem {padrao}/{script}: pulando)")
            continue
        print(f"  >> {pastas[0].name}/{script}")
        try:
            r = subprocess.run([sys.executable, script], cwd=pastas[0], capture_output=True, text=True, timeout=1200, input="")
            for linha in (r.stdout + r.stderr).strip().splitlines()[-6:]:
                print("     ", linha[:140])
        except subprocess.TimeoutExpired:
            print("     aviso: tempo esgotado, rode este script à mão")

    print("  >> recursos sem script próprio (MLflow, Model Registry)")
    for s in sm.list_mlflow_tracking_servers()["TrackingServerSummaries"]:
        if s["TrackingServerName"].startswith("mla"):
            tenta(f"MLflow tracking server {s['TrackingServerName']}", lambda s=s: sm.delete_mlflow_tracking_server(TrackingServerName=s["TrackingServerName"]))
    for g in sm.list_model_package_groups(NameContains="mla-")["ModelPackageGroupSummaryList"]:
        nome = g["ModelPackageGroupName"]
        for p in sm.list_model_packages(ModelPackageGroupName=nome)["ModelPackageSummaryList"]:
            tenta(f"versão {p['ModelPackageVersion']} de {nome}", lambda p=p: sm.delete_model_package(ModelPackageName=p["ModelPackageArn"]))
        tenta(f"grupo {nome}", lambda: sm.delete_model_package_group(ModelPackageGroupName=nome))


def apagar_studio():
    print("\n[3a] Domínio do Studio")
    for d in sm.list_domains()["Domains"]:
        dom = d["DomainId"]
        for a in sm.list_apps(DomainIdEquals=dom)["Apps"]:
            if a["Status"] in ("Deleted", "Deleting"):
                continue
            args = {"DomainId": dom, "AppType": a["AppType"], "AppName": a["AppName"]}
            args["SpaceName" if "SpaceName" in a else "UserProfileName"] = a.get("SpaceName") or a["UserProfileName"]
            tenta(f"app {a['AppType']}/{a['AppName']}", lambda args=args: sm.delete_app(**args))
        for _ in range(40):                                        # espera os apps terminarem
            if not [a for a in sm.list_apps(DomainIdEquals=dom)["Apps"] if a["Status"] not in ("Deleted",)]:
                break
            time.sleep(15)
        for s in sm.list_spaces(DomainIdEquals=dom)["Spaces"]:
            tenta(f"espaço {s['SpaceName']}", lambda s=s: sm.delete_space(DomainId=dom, SpaceName=s["SpaceName"]))
        for u in sm.list_user_profiles(DomainIdEquals=dom)["UserProfiles"]:
            tenta(f"perfil {u['UserProfileName']}", lambda u=u: sm.delete_user_profile(DomainId=dom, UserProfileName=u["UserProfileName"]))
        time.sleep(10)
        tenta(f"domínio {dom} (e o EFS)", lambda: sm.delete_domain(DomainId=dom, RetentionPolicy={"HomeEfsFileSystem": "Delete"}))


def apagar_bucket():
    print("\n[3b] Bucket do curso", BUCKET)
    try:
        b = boto3.resource("s3").Bucket(BUCKET)
        b.objects.all().delete()
        b.object_versions.all().delete()
        b.delete()
        print("  ok: bucket apagado")
    except ClientError as e:
        print("  aviso:", e.response["Error"]["Code"])
    print("  Se usou o plano gratuito, apague também as políticas IAM e roles do curso (mla-*) pelo console, se quiser.")


def inventario():
    print("\n[4] Inventário final")
    ini = next(RAIZ.glob("_compartilhado/inventario_recursos.py"), None)
    if ini:
        subprocess.run([sys.executable, str(ini)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sim", action="store_true", help="não pede confirmação")
    ap.add_argument("--apagar-studio", action="store_true", help="apaga também o domínio do Studio")
    ap.add_argument("--apagar-bucket", action="store_true", help="apaga também o bucket do curso (perde dados e modelos)")
    a = ap.parse_args()
    print(f"Conta {conta} | região {regiao} | bucket {BUCKET}")
    print("Vai apagar: endpoint, guardrails, alarmes, tópicos SNS, orçamento, e rodar a limpeza dos labs.")
    if a.apagar_studio:
        print("Vai apagar também: o domínio do Studio e o seu EFS.")
    if a.apagar_bucket:
        print("Vai apagar também: TODO o conteúdo do bucket e o próprio bucket.")
    if not a.sim and input("Digite APAGAR para continuar: ").strip() != "APAGAR":
        sys.exit("cancelado.")
    projeto_final()
    scripts_dos_labs()
    if a.apagar_studio:
        apagar_studio()
    if a.apagar_bucket:
        apagar_bucket()
    inventario()
    print("\nConfira no console: Billing and Cost Management > Cost Explorer e Free Tier.")


if __name__ == "__main__":
    main()
