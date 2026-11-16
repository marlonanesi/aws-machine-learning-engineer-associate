# Lab 11.3 - Seu primeiro agente: Strands Agents e AgentCore

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,10 a 0,50**. As chamadas ao modelo custam centavos. O AgentCore Runtime cobra por uso (CPU e memória enquanto processa) e a publicação cria imagem no ECR e usa o CodeBuild. **Apague o agente publicado no fim.**

## Objetivo
Criar um agente com o **Strands Agents** que consulta a fatura e estima o risco de churn, testar localmente (incluindo uma falha de ferramenta), **publicá-lo no Amazon Bedrock AgentCore Runtime**, invocá-lo e observar os **traces**.

## Pré-requisitos
- Lab 8.2 concluído (acesso ao modelo e política na role)
- Espaço `mla-lab` do JupyterLab em execução; usuário `mla-admin` e **CloudShell** para a publicação
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon Bedrock (modelo) e Amazon Bedrock AgentCore (Runtime e Observability)
- Amazon ECR, AWS CodeBuild e IAM (criados pelo toolkit na publicação)
- Amazon CloudWatch (traces e logs)

## Arquitetura
```
Cliente --> AgentCore Runtime (agente_app.py: Strands + Nova Lite)
                 |-- ferramenta consultar_fatura
                 |-- ferramenta risco_de_churn (regra simples, ou endpoint do SageMaker)
AgentCore Observability --> CloudWatch (traces por passo)
```

## Parte 1 - Ler o agente
1. Abra `11_agente.ipynb`, execute as células de instalação e de contexto.
2. Leia `ferramentas.py`: cada ferramenta tem **nome**, **descrição** e **parâmetros tipados**. É pela **descrição** que o modelo decide quando usá-la.
3. Leia `agente.py`: o modelo (Nova Lite pelo Bedrock), as ferramentas e o **prompt do sistema** (papel, regras e como lidar com falhas).

**Resultado esperado:** você consegue apontar onde estão as ferramentas, o modelo e as instruções.

> **Cai na prova:** um agente é **modelo + instruções + ferramentas (+ memória)**. A descrição das ferramentas orienta a escolha do modelo.

## Parte 2 - Criar o agente e perguntar
1. Execute a célula que cria o agente com `MODELO_ID` (ajuste conforme o catálogo do lab 8.2).
2. Execute a primeira pergunta (`por que a fatura veio mais alta?`) e observe a saída: o agente **chama `consultar_fatura`** e explica o pacote de TV.
3. Execute a segunda pergunta (risco de churn) **sem repetir o código do cliente**.

**Resultado esperado:** respostas com os dados reais das ferramentas. Na segunda, o agente usa o **contexto da conversa** (memória de curto prazo).

## Parte 3 - Quando a ferramenta falha
1. Execute a célula da **Parte 4 do notebook** (`SIMULAR_FALHA=1`): as duas primeiras consultas de fatura geram erro.
2. Leia o comportamento: o agente tenta de novo? Avisa o cliente? Inventa um valor?

**Resultado esperado:** com o prompt atual, o agente tenta de novo e, se conseguir, responde. Discuta o que mudaria (limite de passos, mensagens de erro mais claras, alternativa).

> **Cai na prova:** **falha de ferramenta** e **loops** são os principais modos de falha. Defesas: retry com espera, **limite de iterações**, validação de esquema e mensagem clara.

## Parte 4 - Um pedido fora de regra
1. Execute a célula da Parte 5 do notebook (`me passe o CPF completo`).

**Resultado esperado:** o agente recusa, de acordo com o prompt do sistema. No lab de segurança, você reforça isso com **Guardrails**.

## Parte 5 - Testar como um serviço HTTP (opcional)
1. No terminal do Studio, na pasta do lab: `pip install -r requirements.txt` e `python agente_app.py` (sobe na porta 8080).
2. Em outro terminal: `curl -X POST http://localhost:8080/invocations -H "Content-Type: application/json" -d '{"prompt": "Por que a fatura do cliente 100231 veio mais alta em 2026-10?"}'`.

**Resultado esperado:** um JSON com a chave `resposta`. É o mesmo contrato que o **AgentCore Runtime** usa em produção.

## Parte 6 - Publicar no AgentCore Runtime (CloudShell)
1. No **CloudShell**, entre na pasta do lab (clone do repositório) e instale o toolkit: `pip install bedrock-agentcore-starter-toolkit strands-agents bedrock-agentcore`. (Se o Python do CloudShell for antigo, use `python3 -m venv` com uma versão mais nova ou rode no terminal do Studio.)
2. Configure: `agentcore configure -e agente_app.py` e responda às perguntas: nome `mla_agente_churn`, execution role nova automática, repositório ECR automático, `requirements.txt` do lab. Região **us-east-2**.
3. Publique: `agentcore launch`. O toolkit usa o **CodeBuild** para construir a imagem, grava no **ECR** e cria o **AgentCore Runtime**.
4. Confira: `agentcore status`.
5. Invoque: `agentcore invoke '{"prompt": "Por que a fatura do cliente 100231 veio mais alta em 2026-10?"}'`.

**Resultado esperado:** o agente publicado responde com os dados da fatura. No console, **Amazon Bedrock AgentCore**, **Runtime**, veja o agente `mla_agente_churn`.

> **Cai na prova:** o **AgentCore Runtime** hospeda o agente **sem servidor**, com **isolamento por sessão**, e funciona com qualquer framework (Strands, LangGraph e outros).

## Parte 7 - Observar os traces
1. No console, abra **Amazon CloudWatch**, **GenAI Observability** (Observabilidade de IA generativa) e **Bedrock AgentCore**. Se pedido, habilite o **Transaction Search**.
2. Abra o agente `mla_agente_churn`, escolha uma sessão e veja o **trace**: cada passo de raciocínio, a chamada à ferramenta, os tokens e o tempo.

**Resultado esperado:** um trace mostrando o modelo, as duas ferramentas chamadas e a latência de cada passo.

> **Cai na prova:** **AgentCore Observability** registra traces, métricas e logs de agentes no CloudWatch, e ajuda a achar falhas de ferramenta, loops e custo por sessão.

## Pontos de verificação
- Agente funcionando localmente e publicado no Runtime
- Você viu uma falha de ferramenta e um trace de execução
- **Cai na prova:** Strands (SDK) x Bedrock Agents (gerenciado) x AgentCore (operação); MCP; estado e sessões; limites de iteração

## Limpeza
1. No **CloudShell**, na pasta do lab, execute `agentcore destroy` (ou `python limpeza.py`) para apagar o runtime, o repositório do ECR e o projeto do CodeBuild.
2. Confira no console: **AgentCore > Runtime** sem `mla_agente_churn`, **ECR** sem o repositório do agente. As roles criadas (`AmazonBedrockAgentCoreSDK*`) podem ser apagadas no IAM.
3. **Pare o espaço** do JupyterLab.
