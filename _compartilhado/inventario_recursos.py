#!/usr/bin/env python3
"""Inventário somente leitura dos recursos do curso que costumam gerar custo (região do perfil, normalmente us-east-2).

Roda no terminal do SageMaker AI Studio ou no AWS CloudShell:  python inventario_recursos.py
Não apaga nada: mostra o que ainda está ligado para você apagar com a limpeza do lab.
"""
import sys

import boto3
from botocore.exceptions import BotoCoreError, ClientError

COBRA = []     # (serviço, tipo, nome): recursos que cobram enquanto existem ou estão ligados
CONFERE = []   # recursos que quase não cobram mas valem uma olhada


def tenta(servico, tipo, fn, cobra=True):
    """Executa fn() que devolve uma lista de nomes. Erros de API ou de serviço indisponível não interrompem."""
    try:
        for nome in fn():
            (COBRA if cobra else CONFERE).append((servico, tipo, nome))
    except (ClientError, BotoCoreError, AttributeError) as e:
        msg = str(e).split(":")[-1].strip()[:70]
        print(f"  (não consegui listar {servico}/{tipo}: {msg})")


def main():
    sess = boto3.session.Session()
    regiao = sess.region_name or "us-east-2"
    c = lambda s: sess.client(s, region_name=regiao)  # noqa: E731
    print(f"Região: {regiao}\n")
    sm = c("sagemaker")

    tenta("SageMaker", "endpoint", lambda: [e["EndpointName"] for e in sm.list_endpoints()["Endpoints"]])
    tenta("SageMaker", "notebook instance", lambda: [n["NotebookInstanceName"] for n in sm.list_notebook_instances()["NotebookInstances"]
                                                      if n["NotebookInstanceStatus"] in ("InService", "Pending")])
    tenta("SageMaker", "espaço do Studio ligado", lambda: [f"{s['DomainId']}/{s['SpaceName']}" for s in sm.list_spaces()["Spaces"]
                                                           if s.get("Status") == "InService"])
    tenta("SageMaker", "app do Studio rodando", lambda: [f"{a['SpaceName'] if 'SpaceName' in a else a.get('UserProfileName', '?')}:{a['AppType']}:{a['AppName']}"
                                                         for a in sm.list_apps()["Apps"] if a["Status"] in ("InService", "Pending")])
    for tipo, listar, chave in (("training job", sm.list_training_jobs, "TrainingJobSummaries"),
                                ("processing job", sm.list_processing_jobs, "ProcessingJobSummaries"),
                                ("transform job", sm.list_transform_jobs, "TransformJobSummaries"),
                                ("tuning job", sm.list_hyper_parameter_tuning_jobs, "HyperParameterTuningJobSummaries")):
        tenta("SageMaker", f"{tipo} em execução", lambda l=listar, k=chave: [list(j.values())[0] for j in l(StatusEquals="InProgress")[k]])
    tenta("SageMaker", "MLflow tracking server", lambda: [m["TrackingServerName"] for m in sm.list_mlflow_tracking_servers()["TrackingServerSummaries"]
                                                          if m.get("IsActive") != "Inactive"])
    tenta("SageMaker", "monitoring schedule", lambda: [m["MonitoringScheduleName"] for m in sm.list_monitoring_schedules()["MonitoringScheduleSummaries"]])
    tenta("SageMaker", "feature group", lambda: [f["FeatureGroupName"] for f in sm.list_feature_groups()["FeatureGroupSummaries"]])
    tenta("SageMaker", "domínio do Studio", lambda: [d["DomainId"] for d in sm.list_domains()["Domains"]], cobra=False)
    tenta("SageMaker", "pipeline", lambda: [p["PipelineName"] for p in sm.list_pipelines()["PipelineSummaries"]], cobra=False)

    br = c("bedrock")
    tenta("Bedrock", "throughput provisionado", lambda: [p["provisionedModelName"] for p in br.list_provisioned_model_throughputs()["provisionedModelSummaries"]])
    tenta("Bedrock", "modelo customizado", lambda: [m["modelName"] for m in br.list_custom_models()["modelSummaries"]])
    tenta("Bedrock", "guardrail", lambda: [g["name"] for g in br.list_guardrails()["guardrails"]], cobra=False)
    tenta("Bedrock", "knowledge base", lambda: [k["name"] for k in c("bedrock-agent").list_knowledge_bases()["knowledgeBaseSummaries"]])
    tenta("Bedrock", "agente", lambda: [a["agentName"] for a in c("bedrock-agent").list_agents()["agentSummaries"]], cobra=False)
    tenta("AgentCore", "runtime", lambda: [r["agentRuntimeName"] for r in c("bedrock-agentcore-control").list_agent_runtimes()["agentRuntimes"]])
    tenta("S3 Vectors", "vector bucket", lambda: [v["vectorBucketName"] for v in c("s3vectors").list_vector_buckets()["vectorBuckets"]])

    ec2 = c("ec2")
    tenta("VPC", "endpoint (interface cobra por hora)", lambda: [e["VpcEndpointId"] for e in ec2.describe_vpc_endpoints()["VpcEndpoints"] if e["VpcEndpointType"] == "Interface"])
    tenta("VPC", "NAT gateway", lambda: [n["NatGatewayId"] for n in ec2.describe_nat_gateways()["NatGateways"] if n["State"] == "available"])
    tenta("EC2", "instância rodando", lambda: [i["InstanceId"] for r in ec2.describe_instances(Filters=[{"Name": "instance-state-name", "Values": ["running"]}])["Reservations"] for i in r["Instances"]])
    tenta("OpenSearch", "domínio", lambda: [d["DomainName"] for d in c("opensearch").list_domain_names()["DomainNames"]])
    tenta("OpenSearch Serverless", "coleção", lambda: [x["name"] for x in c("opensearchserverless").list_collections()["collectionSummaries"]])
    tenta("CloudWatch", "dashboard", lambda: [d["DashboardName"] for d in c("cloudwatch").list_dashboards()["DashboardEntries"]], cobra=False)
    tenta("CloudWatch", "alarme", lambda: [a["AlarmName"] for a in c("cloudwatch").describe_alarms()["MetricAlarms"]], cobra=False)
    tenta("Lambda", "função", lambda: [f["FunctionName"] for f in c("lambda").list_functions()["Functions"] if f["FunctionName"].startswith("mla-")], cobra=False)
    tenta("CodePipeline", "pipeline", lambda: [p["name"] for p in c("codepipeline").list_pipelines()["pipelines"]], cobra=False)
    tenta("Glue", "crawler", lambda: [x["Name"] for x in c("glue").get_crawlers()["Crawlers"]], cobra=False)

    print("\n=== Pode estar COBRANDO (apague pela limpeza do lab) ===")
    for s, t, n in COBRA:
        print(f"  {s:22} {t:36} {n}")
    if not COBRA:
        print("  nada encontrado")
    print("\n=== Vale conferir (custo baixo ou nenhum) ===")
    for s, t, n in CONFERE:
        print(f"  {s:22} {t:36} {n}")
    if not CONFERE:
        print("  nada encontrado")
    print("\nConfira também Billing and Cost Management > Free Tier para ver o crédito restante.")
    return 1 if COBRA else 0


if __name__ == "__main__":
    sys.exit(main())
