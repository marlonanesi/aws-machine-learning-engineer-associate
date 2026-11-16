"""Ferramentas do agente de atendimento da Conecta Fibra (lab 11.3).

Os dados são fictícios. `consultar_fatura` simula um sistema de cobrança e `risco_de_churn` estima o risco do cliente
(chama o endpoint de churn se a variável ENDPOINT_CHURN existir; senão usa uma regra simples).
Defina SIMULAR_FALHA=1 para fazer a consulta de fatura falhar nas duas primeiras chamadas (teste de falha de ferramenta).
"""
import os

from strands import tool

CLIENTES = {
    "100231": {"nome": "João da Silva", "plano": "Fibra 300", "tempo_contrato_meses": 14, "chamados_90d": 3, "atrasos_12m": 1,
               "faturas": {"2026-09": [("Fibra 300", 99.90)],
                           "2026-10": [("Fibra 300", 99.90), ("Pacote de TV (desde 12/10)", 39.90)]}},
    "100307": {"nome": "Maria Souza", "plano": "Fibra 500", "tempo_contrato_meses": 40, "chamados_90d": 0, "atrasos_12m": 0,
               "faturas": {"2026-09": [("Fibra 500", 119.90)], "2026-10": [("Fibra 500", 119.90)]}},
}
_chamadas = {"fatura": 0}


@tool
def consultar_fatura(cliente_id: str, mes: str) -> dict:
    """Consulta os itens da fatura de um cliente da Conecta Fibra em um mês.

    Args:
        cliente_id: código do cliente, por exemplo 100231.
        mes: mês da fatura no formato AAAA-MM, por exemplo 2026-10.
    """
    _chamadas["fatura"] += 1
    if os.environ.get("SIMULAR_FALHA") == "1" and _chamadas["fatura"] <= 2:
        raise TimeoutError("sistema de cobrança indisponível (falha simulada)")
    cliente = CLIENTES.get(cliente_id)
    if not cliente:
        return {"erro": f"cliente {cliente_id} não encontrado"}
    itens = cliente["faturas"].get(mes)
    if itens is None:
        return {"erro": f"não há fatura de {mes} para o cliente {cliente_id}"}
    return {"cliente": cliente["nome"], "mes": mes, "itens": [{"descricao": d, "valor": v} for d, v in itens],
            "total": round(sum(v for _, v in itens), 2)}


@tool
def risco_de_churn(cliente_id: str) -> dict:
    """Estima o risco de cancelamento (churn) de um cliente, de 0 a 1.

    Args:
        cliente_id: código do cliente, por exemplo 100231.
    """
    cliente = CLIENTES.get(cliente_id)
    if not cliente:
        return {"erro": f"cliente {cliente_id} não encontrado"}
    endpoint = os.environ.get("ENDPOINT_CHURN")
    if endpoint:                                    # opcional: usa o modelo do SageMaker do lab 9.2 ou 10.5
        import boto3
        features = "24,0.1,{},{},5.0,7.0,0,0.05,0,0,0,1,0,0,1,0,0,0,0,1,0".format(cliente["chamados_90d"], cliente["atrasos_12m"])
        r = boto3.client("sagemaker-runtime").invoke_endpoint(EndpointName=endpoint, ContentType="text/csv", Body=features)
        risco = float(r["Body"].read().decode())
    else:                                           # regra simples e determinística, só para o laboratório
        risco = min(0.95, 0.05 + 0.12 * cliente["chamados_90d"] + 0.15 * cliente["atrasos_12m"] - 0.002 * cliente["tempo_contrato_meses"])
    nivel = "alto" if risco >= 0.4 else "medio" if risco >= 0.2 else "baixo"
    return {"cliente_id": cliente_id, "risco": round(max(risco, 0.01), 3), "nivel": nivel}
