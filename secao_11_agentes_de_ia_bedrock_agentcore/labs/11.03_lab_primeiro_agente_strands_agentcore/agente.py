"""O agente de atendimento da Conecta Fibra, feito com Strands Agents (lab 11.3)."""
import os

from strands import Agent
from strands.models import BedrockModel

from ferramentas import consultar_fatura, risco_de_churn

SISTEMA = (
    "Você é o assistente de atendimento da Conecta Fibra, um provedor de internet. Responda em português do Brasil, "
    "com tom cordial e objetivo. Use as ferramentas para consultar dados reais antes de responder sobre fatura ou risco. "
    "Nunca invente valores. Se uma ferramenta falhar, tente de novo uma vez e, se continuar falhando, diga ao cliente que vai "
    "encaminhar para um atendente humano. Nunca peça nem repita CPF completo, senha ou dados de cartão."
)


def criar_agente(modelo_id=None, regiao=None):
    modelo = BedrockModel(
        model_id=modelo_id or os.environ.get("MODELO_ID", "us.amazon.nova-lite-v1:0"),
        region_name=regiao or os.environ.get("AWS_REGION", "us-east-2"),
        temperature=0.2,
        max_tokens=600,
    )
    return Agent(model=modelo, tools=[consultar_fatura, risco_de_churn], system_prompt=SISTEMA)
