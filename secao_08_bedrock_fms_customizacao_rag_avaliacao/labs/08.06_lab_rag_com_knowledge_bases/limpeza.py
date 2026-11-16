#!/usr/bin/env python3
"""Lab 8.6: apaga a knowledge base mla-kb-conecta, a fonte de dados, o vector store (S3 Vectors), a role do serviço e os documentos.

Roda no terminal do Studio ou no CloudShell, na pasta do lab:  python limpeza.py
"""
import re
import time

import boto3
from botocore.exceptions import ClientError

NOME_KB = "mla-kb-conecta"
regiao = boto3.session.Session().region_name or "us-east-2"
conta = boto3.client("sts").get_caller_identity()["Account"]
bucket = f"mla-c02-{conta}-{regiao}"

agente = boto3.client("bedrock-agent", region_name=regiao)
s3v = boto3.client("s3vectors", region_name=regiao)
iam = boto3.client("iam")


def tenta(descricao, fn):
    try:
        fn()
        print("ok:", descricao)
    except ClientError as e:
        print(f"aviso: {descricao}: {e.response['Error']['Code']}")


kbs = [k for k in agente.list_knowledge_bases()["knowledgeBaseSummaries"] if k["name"] == NOME_KB]
if not kbs:
    print("knowledge base não encontrada (já apagada).")
for k in kbs:
    kb_id = k["knowledgeBaseId"]
    detalhe = agente.get_knowledge_base(knowledgeBaseId=kb_id)["knowledgeBase"]
    role_arn = detalhe.get("roleArn", "")
    armazenamento = detalhe.get("storageConfiguration", {})

    for ds in agente.list_data_sources(knowledgeBaseId=kb_id)["dataSourceSummaries"]:
        tenta(f"apagar fonte de dados {ds['dataSourceId']}", lambda d=ds: agente.delete_data_source(knowledgeBaseId=kb_id, dataSourceId=d["dataSourceId"]))
    for _ in range(30):                                   # espera a exclusão das fontes de dados
        if not agente.list_data_sources(knowledgeBaseId=kb_id)["dataSourceSummaries"]:
            break
        time.sleep(5)
    tenta("apagar a knowledge base", lambda: agente.delete_knowledge_base(knowledgeBaseId=kb_id))

    if armazenamento.get("type") == "S3_VECTORS":
        cfg = armazenamento.get("s3VectorsConfiguration", {})
        vb = idx = None
        if cfg.get("indexArn"):
            m = re.search(r"bucket/([^/]+)/index/(.+)$", cfg["indexArn"])
            vb, idx = (m.group(1), m.group(2)) if m else (None, None)
        elif cfg.get("vectorBucketArn"):
            vb, idx = cfg["vectorBucketArn"].split("/")[-1], cfg.get("indexName")
        if vb and idx:
            tenta(f"apagar o índice {idx}", lambda: s3v.delete_index(vectorBucketName=vb, indexName=idx))
        if vb and vb.startswith("bedrock-knowledge-base"):
            tenta(f"apagar o vector bucket {vb}", lambda: s3v.delete_vector_bucket(vectorBucketName=vb))
    else:
        print("vector store de outro tipo:", armazenamento.get("type"), "(apague manualmente)")

    if role_arn:
        nome_role = role_arn.split("/")[-1]
        for p in iam.list_attached_role_policies(RoleName=nome_role)["AttachedPolicies"]:
            tenta(f"desanexar {p['PolicyName']}", lambda p=p: iam.detach_role_policy(RoleName=nome_role, PolicyArn=p["PolicyArn"]))
            if conta in p["PolicyArn"] and p["PolicyName"].startswith("AmazonBedrock"):
                tenta(f"apagar a política {p['PolicyName']}", lambda p=p: iam.delete_policy(PolicyArn=p["PolicyArn"]))
        for nome in iam.list_role_policies(RoleName=nome_role)["PolicyNames"]:
            tenta(f"apagar política em linha {nome}", lambda n=nome: iam.delete_role_policy(RoleName=nome_role, PolicyName=n))
        tenta(f"apagar a role {nome_role}", lambda: iam.delete_role(RoleName=nome_role))

s3 = boto3.resource("s3")
n = sum(1 for _ in s3.Bucket(bucket).objects.filter(Prefix="lab-08-06/"))
s3.Bucket(bucket).objects.filter(Prefix="lab-08-06/").delete()
print(f"{n} objetos apagados de s3://{bucket}/lab-08-06/")
