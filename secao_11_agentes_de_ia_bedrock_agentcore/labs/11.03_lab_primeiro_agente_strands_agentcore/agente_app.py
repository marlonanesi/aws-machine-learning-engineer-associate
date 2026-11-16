"""Ponto de entrada do agente para o Amazon Bedrock AgentCore Runtime (lab 11.3).

O AgentCore chama a função marcada com @app.entrypoint a cada invocação. O agente é criado uma vez por processo.
Teste local:  python agente_app.py  e, em outro terminal:
    curl -X POST http://localhost:8080/invocations -H "Content-Type: application/json" -d '{"prompt": "Por que a fatura do cliente 100231 veio mais alta em 2026-10?"}'
"""
from bedrock_agentcore.runtime import BedrockAgentCoreApp

from agente import criar_agente

app = BedrockAgentCoreApp()
agente = criar_agente()


@app.entrypoint
def invocar(payload):
    pergunta = payload.get("prompt", "")
    if not pergunta:
        return {"resposta": "Envie um JSON com a chave 'prompt'."}
    resposta = agente(pergunta)
    return {"resposta": str(resposta)}


if __name__ == "__main__":
    app.run()
