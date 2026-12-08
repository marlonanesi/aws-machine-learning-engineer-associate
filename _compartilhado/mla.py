"""Funções comuns dos notebooks do curso MLA-C02 (cenário Conecta Fibra).

Uso na primeira célula de cada notebook (a partir da pasta do lab):

    import sys; sys.path.append("../../../_compartilhado")
    import mla
    ctx = mla.contexto("03-04")
"""
from types import SimpleNamespace

import boto3
from botocore.exceptions import ClientError

REGIAO_CURSO = "us-east-2"


def contexto(lab, criar_bucket=True):
    """Devolve sessão, role, região, conta e o bucket único do curso, com o prefixo do lab (ex.: "03-04")."""
    import sagemaker

    sessao = sagemaker.Session()
    regiao = sessao.boto_region_name
    if regiao != REGIAO_CURSO:
        print(f"ATENÇÃO: região {regiao}. O curso usa {REGIAO_CURSO} (Ohio, a região do plano gratuito para o Brasil).")
    conta = boto3.client("sts").get_caller_identity()["Account"]
    bucket = f"mla-c02-{conta}-{regiao}"
    if criar_bucket:
        _garante_bucket(bucket, regiao, lab)
    ctx = SimpleNamespace(
        sessao=sessao, regiao=regiao, conta=conta, bucket=bucket, lab=lab,
        prefixo=f"lab-{lab}", role=sagemaker.get_execution_role(),
        tags=[{"Key": "curso", "Value": "mla-c02"}, {"Key": "lab", "Value": lab}],
    )
    ctx.uri = lambda caminho="": f"s3://{bucket}/{ctx.prefixo}/{caminho}".rstrip("/")   # pasta do lab
    ctx.dados = lambda caminho="": f"s3://{bucket}/dados/{caminho}".rstrip("/")          # dados compartilhados entre labs
    print(f"conta {conta} | região {regiao} | bucket {bucket} | prefixo {ctx.prefixo}/")
    return ctx


def ler_csv(uri, **kwargs):
    """Lê um CSV do S3 (s3://bucket/chave) com pandas, sem precisar do s3fs."""
    import io

    import pandas as pd

    bucket, chave = uri.replace("s3://", "").split("/", 1)
    corpo = boto3.client("s3").get_object(Bucket=bucket, Key=chave)["Body"].read()
    return pd.read_csv(io.BytesIO(corpo), **kwargs)


def _garante_bucket(bucket, regiao, lab):
    """Cria o bucket do curso se não existir e (re)aplica a tag e o bloqueio de acesso público.

    A configuração roda também quando o bucket já existe: assim, uma execução que parou no meio se corrige na próxima.
    """
    s3 = boto3.client("s3", region_name=regiao)
    try:
        s3.head_bucket(Bucket=bucket)
    except ClientError as e:
        codigo = e.response["Error"]["Code"]
        if codigo == "403":
            raise RuntimeError(f"O bucket {bucket} existe mas não é seu ou não há permissão.") from e
        if codigo not in ("404", "NoSuchBucket"):
            raise
        args = {"Bucket": bucket}
        if regiao != "us-east-1":
            args["CreateBucketConfiguration"] = {"LocationConstraint": regiao}
        s3.create_bucket(**args)
        print(f"bucket {bucket} criado")
    try:
        s3.put_bucket_tagging(Bucket=bucket, Tagging={"TagSet": [{"Key": "curso", "Value": "mla-c02"}]})
        s3.put_public_access_block(Bucket=bucket, PublicAccessBlockConfiguration={
            "BlockPublicAcls": True, "IgnorePublicAcls": True, "BlockPublicPolicy": True, "RestrictPublicBuckets": True})
    except ClientError as e:
        if e.response["Error"]["Code"] != "AccessDenied":
            raise
        raise RuntimeError(
            f"Sem permissão para configurar o bucket {bucket}. Confira se a role de execução tem a versão atual da "
            "política mla-ia-generativa (lab 1.5, Parte 3) e rode esta célula de novo."
        ) from e


def apagar_prefixo(bucket, prefixo):
    """Apaga todos os objetos de um prefixo (e versões, se o bucket tiver versionamento)."""
    s3 = boto3.resource("s3")
    b = s3.Bucket(bucket)
    n = 0
    for obj in b.objects.filter(Prefix=prefixo):
        obj.delete()
        n += 1
    print(f"{n} objetos apagados de s3://{bucket}/{prefixo}")
