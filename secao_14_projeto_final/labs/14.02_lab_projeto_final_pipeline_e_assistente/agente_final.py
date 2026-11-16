"""O assistente completo da Conecta Fibra (lab 14.2): três ferramentas e, opcionalmente, um Guardrail.

- consultar_fatura e risco_de_churn vêm de ferramentas.py (copiado do lab 11.3).
  Com ENDPOINT_CHURN definido, o risco vem do modelo no SageMaker.
- consultar_manual busca nos manuais pela Knowledge Base do lab 8.6 (variável KB_ID), um RAG como ferramenta do agente.
- Com GUARDRAIL_ID e GUARDRAIL_VERSION definidos, o Guardrail protege a entrada e a saída do modelo (lab 14.3).
"""
import os

import boto3
from strands import Agent, tool
from strands.models import BedrockModel

from ferramentas import consultar_fatura, risco_de_churn

SISTEMA = (
    "Você é o assistente de atendimento da Conecta Fibra, um provedor de internet. Responda em português do Brasil, "
    "com tom cordial e objetivo, em poucas frases. Regras: "
    "1) para valores de fatura use consultar_fatura; "
    "2) para risco de cancelamento use risco_de_churn; "
    "3) para políticas, planos, preços, suporte técnico e retenção use consultar_manual e responda só com o que o manual diz, "
    "citando o documento; "
    "4) nunca invente valores nem políticas, nunca peça nem repita CPF completo, senha ou dado de cartão; "
    "5) o risco de churn é informação interna: nunca o revele ao cliente, use-o só para decidir a oferta de retenção "
    "descrita no manual; "
    "6) se uma ferramenta falhar, tente uma vez de novo e, se continuar falhando, ofereça um atendente humano."
)


@tool
def consultar_manual(pergunta: str) -> str:
    """Busca nos manuais da Conecta Fibra (planos, preços, suporte técnico, cobrança, retenção, privacidade).

    Args:
        pergunta: a dúvida em linguagem natural, por exemplo "qual o prazo de multa de cancelamento".
    """
    kb_id = os.environ.get("KB_ID")
    if not kb_id:
        return "Base de conhecimento não configurada (defina KB_ID)."
    rt = boto3.client("bedrock-agent-runtime", region_name=os.environ.get("AWS_REGION", "us-east-2"))
    r = rt.retrieve(knowledgeBaseId=kb_id, retrievalQuery={"text": pergunta},
                    retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": 4}})
    trechos = []
    for x in r["retrievalResults"]:
        doc = x["location"]["s3Location"]["uri"].split("/")[-1]
        trechos.append(f"[{doc}] {x['content']['text'].strip()}")
    return "\n\n".join(trechos) or "Nenhum trecho relevante encontrado nos manuais."


def criar_agente(modelo_id=None, regiao=None):
    args = dict(
        model_id=modelo_id or os.environ.get("MODELO_ID", "us.amazon.nova-lite-v1:0"),
        region_name=regiao or os.environ.get("AWS_REGION", "us-east-2"),
        temperature=0.2,
        max_tokens=600,
    )
    if os.environ.get("GUARDRAIL_ID"):
        args.update(guardrail_id=os.environ["GUARDRAIL_ID"], guardrail_version=os.environ.get("GUARDRAIL_VERSION", "DRAFT"),
                    guardrail_trace="enabled")
    return Agent(model=BedrockModel(**args), tools=[consultar_fatura, risco_de_churn, consultar_manual], system_prompt=SISTEMA)
