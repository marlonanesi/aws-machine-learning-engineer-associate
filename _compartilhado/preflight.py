#!/usr/bin/env python3
"""Checagem antes de gravar ou fazer um laboratório: a conta está pronta para ESTE lab?

Uso (no terminal do Studio ou no CloudShell, na raiz do repositório):
    python _compartilhado/preflight.py 8.6        # confere o lab 8.6 (use o id da grade: 8.6, 14.2, 3.5...)
    python _compartilhado/preflight.py 8.6 --sem-inventario

O que confere (somente leitura, não cria nada):
  1. Conta, região (us-east-2) e bucket do curso.
  2. Os pré-requisitos do lab (campo `pre` do lab.json): para cada um que deixa algo na conta, se esse recurso existe.
  3. Acesso ao Bedrock, se o lab usa Bedrock.
  4. No fim, o inventário de recursos: a conta deve estar limpa antes de começar (ou só com o que o lab pede).
"""
import json
import subprocess
import sys
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError

RAIZ = Path(__file__).resolve().parent.parent
REGIAO = "us-east-2"
OK, FALTA, AVISO = "ok   ", "FALTA", "aviso"


def contrato(lab_id):
    for f in RAIZ.glob("secao_*/labs/*/lab.json"):
        c = json.loads(f.read_text(encoding="utf-8"))
        if c["id"] == lab_id:
            return c
    sys.exit(f"lab {lab_id} não encontrado (use o id da grade, por exemplo 8.6)")


class Conta:
    def __init__(self):
        sessao = boto3.session.Session()
        self.regiao = sessao.region_name or REGIAO
        self.sts = sessao.client("sts", region_name=self.regiao)
        self.c = lambda s: sessao.client(s, region_name=self.regiao)  # noqa: E731
        self.id = self.sts.get_caller_identity()["Account"]
        self.bucket = f"mla-c02-{self.id}-{self.regiao}"


def tenta(fn):
    try:
        return fn()
    except (ClientError, BotoCoreError, StopIteration, KeyError) as e:
        return str(e).split(":")[-1].strip()[:70]


# ---- o que cada lab deixa na conta para os seguintes: id do lab -> (descrição, função que devolve True/False)
def _s3_tem(conta, prefixo):
    r = conta.c("s3").list_objects_v2(Bucket=conta.bucket, Prefix=prefixo, MaxKeys=1)
    return r.get("KeyCount", 0) > 0


def _grupo_com_versoes(conta, grupo):
    return bool(conta.c("sagemaker").list_model_packages(ModelPackageGroupName=grupo)["ModelPackageSummaryList"])


def _kb_ativa(conta, nome):
    kbs = conta.c("bedrock-agent").list_knowledge_bases()["knowledgeBaseSummaries"]
    return any(k["name"] == nome and k["status"] == "ACTIVE" for k in kbs)


def _endpoint_no_ar(conta, nome):
    return conta.c("sagemaker").describe_endpoint(EndpointName=nome)["EndpointStatus"] == "InService"


def _dominio(conta):
    return bool(conta.c("sagemaker").list_domains()["Domains"])


DEIXA = {
    "1.5": ("domínio do SageMaker AI Studio criado", lambda c: _dominio(c)),
    "2.4": ("dados brutos em s3://BUCKET/dados/", lambda c: _s3_tem(c, "dados/")),
    "3.5": ("dados processados em s3://BUCKET/dados/processado/", lambda c: _s3_tem(c, "dados/processado/")),
    "7.3": ("grupo mla-churn-xgb no Model Registry com versões", lambda c: _grupo_com_versoes(c, "mla-churn-xgb")),
    "10.2": ("versão do modelo no Model Registry (mla-churn-xgb)", lambda c: _grupo_com_versoes(c, "mla-churn-xgb")),
    "8.6": ("knowledge base mla-kb-conecta ACTIVE", lambda c: _kb_ativa(c, "mla-kb-conecta")),
    "14.2": ("endpoint mla-churn-final InService", lambda c: _endpoint_no_ar(c, "mla-churn-final")),
}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    c = contrato(args[0])
    print(f"Lab {c['id']}: {c['titulo']}\nDuração alvo {c['duracao_min']} min | custo estimado {c['custo']}\n")
    try:
        conta = Conta()
    except (ClientError, BotoCoreError) as e:
        sys.exit(f"Sem acesso à AWS ({str(e)[:80]}). Rode no Studio ou no CloudShell, com as credenciais do curso.")
    faltas = 0

    def linha(estado, texto):
        nonlocal faltas
        faltas += estado == FALTA
        print(f"  [{estado}] {texto}")

    print("1. Conta")
    linha(OK if conta.regiao == REGIAO else FALTA, f"região {conta.regiao} (o curso usa {REGIAO})")
    bucket_ok = tenta(lambda: conta.c("s3").head_bucket(Bucket=conta.bucket) and True)
    if c["pre"] or c["id"] not in ("1.4", "1.5"):
        linha(OK if bucket_ok is True or isinstance(bucket_ok, dict) else AVISO,
              f"bucket {conta.bucket} (o primeiro notebook cria; aviso é normal antes do lab 1.5)")

    print("\n2. Pré-requisitos (labs anteriores)")
    if not c["pre"]:
        print("  nenhum lab anterior")
    for pre in c["pre"]:
        if pre in DEIXA:
            descricao, fn = DEIXA[pre]
            r = tenta(lambda fn=fn: fn(conta))
            linha(OK if r is True else FALTA, f"lab {pre}: {descricao}" + ("" if r in (True, False) else f" (não consegui conferir: {r})"))
        else:
            print(f"  lab {pre}: não deixa nada duradouro na conta (basta ter feito para conhecer o conceito)")

    if any("Bedrock" in s for s in c["servicos"]):
        print("\n3. Bedrock")
        modelos = tenta(lambda: [m["modelId"] for m in conta.c("bedrock").list_foundation_models(byOutputModality="TEXT")["modelSummaries"]])
        linha(OK if isinstance(modelos, list) and any("nova-lite" in m for m in modelos) else FALTA,
              "catálogo do Bedrock acessível e com o Nova Lite (a role precisa da política mla-ia-generativa do lab 1.5)")

    print()
    if "--sem-inventario" not in sys.argv:
        print("4. Inventário (a conta deve estar limpa, ou só com o que este lab pede)")
        subprocess.run([sys.executable, str(RAIZ / "_compartilhado" / "inventario_recursos.py")])
    print(f"\n{'Pronto para o lab.' if not faltas else f'{faltas} item(ns) faltando: refaça o lab anterior correspondente antes de gravar.'}")
    return 1 if faltas else 0


if __name__ == "__main__":
    sys.exit(main())
