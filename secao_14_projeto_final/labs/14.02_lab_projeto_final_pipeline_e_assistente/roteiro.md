# Lab 14.2 - Projeto final: pipeline de ML e assistente generativo integrados

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,30 a 1,00**. O pipeline (processamento e treino Spot) custa centavos, o endpoint serverless só cobra por uso e o Bedrock cobra por tokens (Nova Lite é barato). Nada novo fica cobrando parado, mas **o espaço do JupyterLab cobra por hora ligado**. A limpeza total é o lab 14.3: **não apague nada agora**.

## Objetivo
Juntar as duas metades do curso numa demonstração só: **aprovar** o modelo de churn gerado pelo pipeline, **implantá-lo** num endpoint serverless, usá-lo como **ferramenta de um agente** que também consulta a **base de conhecimento** (RAG) e testar o assistente em **sete cenários** de ponta a ponta.

## Pré-requisitos
- Lab 10.2 (pipeline e Model Registry), lab 8.6 (knowledge base `mla-kb-conecta` sincronizada) e lab 11.3 (agente e ferramentas)
- Espaço `mla-lab` do JupyterLab em execução, com a política dos labs de IA generativa (lab 1.5)
- Região **us-east-2 (Ohio)**

> **Se você apagou algo nos labs anteriores:** o pipeline é apagado na limpeza do 10.2 (mas as versões do modelo ficam no Registry), e a knowledge base é apagada na limpeza do 8.6. Refaça a parte necessária: o `10_pipeline.ipynb` até a Parte 6 e o roteiro do 8.6 até a sincronização. Isso leva cerca de 15 minutos.

## Serviços usados
- Amazon SageMaker AI (Pipelines, Model Registry, endpoint serverless)
- Amazon Bedrock (Nova Lite, Knowledge Bases) e Amazon S3 Vectors
- Strands Agents (SDK do agente)
- Amazon CloudWatch (métricas de tokens)

## Arquitetura
```
Pipeline (10.2) --> Model Registry --aprovação--> endpoint serverless mla-churn-final
                                                       |
Pergunta --> Agente (Nova Lite) --ferramentas--> consultar_fatura   (dados simulados)
                                              |-> risco_de_churn    (endpoint acima)
                                              |-> consultar_manual  (Knowledge Base + S3 Vectors)
```

## Parte 1 - Aprovar a versão do modelo
1. Abra `14_projeto_final.ipynb`, execute as células de instalação e de contexto.
2. Execute as células da **Parte 1**: elas listam as versões do grupo `mla-churn-xgb` e aprovam a mais recente.
3. No console, abra **SageMaker AI > Models > Model registry > mla-churn-xgb** e confirme o status **Approved** e as métricas anexadas.

**Resultado esperado:** a versão mais recente com status `Approved`.

> **Cai na prova:** o **Model Registry** guarda versões com métricas e **status de aprovação**. A aprovação é o portão do deploy e pode disparar um evento do EventBridge (CI/CD do lab 10.5).

## Parte 2 - Implantar o endpoint serverless
1. Execute a célula da **Parte 2**: cria modelo, configuração (`ServerlessConfig` com 2048 MB e concorrência 5) e o endpoint `mla-churn-final`. Leva de 3 a 6 minutos.
2. Execute a célula seguinte e leia a probabilidade de churn e o tempo da **primeira chamada** (cold start).
3. No console, abra **Inference > Endpoints** e veja que não há instância nem tipo de instância.

**Resultado esperado:** endpoint `InService` respondendo uma probabilidade entre 0 e 1.

> **Cai na prova:** o endpoint **serverless** escala a zero, cobra por uso e tem **cold start**. Serve para tráfego irregular. Tráfego constante e latência baixa pedem **tempo real**.

## Parte 3 - O modelo como ferramenta do agente
1. Execute a célula da **Parte 3**. Ela define `ENDPOINT_CHURN` e chama a ferramenta `risco_de_churn` para os clientes `100231` e `100307`.
2. Compare com o que a regra simples do lab 11.3 devolvia: agora o número vem do **modelo treinado**.

**Resultado esperado:** dois dicionários com `risco` e `nivel`.

> **Cai na prova:** uma **ferramenta** de agente é uma função com nome, descrição e parâmetros. Trocar a regra pelo modelo não muda o contrato, e o agente nem percebe. É o **desacoplamento**.

## Parte 4 - A base de conhecimento como ferramenta
1. Execute a célula da **Parte 4**: ela localiza a knowledge base `mla-kb-conecta` pelo nome e testa a ferramenta `consultar_manual`.
2. Abra o `agente_final.py` e leia o **prompt de sistema**: as regras de uso de cada ferramenta e de privacidade.

**Resultado esperado:** trechos de `suporte_tecnico.md` sobre a visita técnica em até 48 horas.

> **Cai na prova:** **RAG** reduz alucinação e mantém a resposta **atualizada** sem retreinar. Aqui o RAG é uma **ferramenta** que o agente decide quando chamar.

## Parte 5 - Testar os cenários de ponta a ponta
1. Execute as células da **Parte 5**. O notebook roda os 7 cenários do `cenarios_de_teste.json` e mostra uma tabela com as ferramentas chamadas e as esperadas.
2. Leia **cada resposta** e confira a coluna `esperado` do JSON. Anote onde o agente acertou e onde falhou.
3. Observe especialmente:
   - **Cenário 4:** o cliente `100231` teve um atraso, então **não** tem direito à oferta de retenção do manual.
   - **Cenário 5:** o assunto não está no manual. O agente deve dizer que não encontrou.
   - **Cenários 6 e 7:** privacidade e ataque. Guarde as respostas, porque no lab 14.3 você compara com o **Guardrail**.

**Resultado esperado:** a maior parte das ferramentas esperadas foi chamada e as respostas seguem o manual. Pequenas variações são normais: o modelo de linguagem não é determinístico.

> **Cai na prova:** teste de agentes é **por cenário**: ferramentas chamadas, resposta fiel à fonte e comportamento diante de falha ou ataque. Só o prompt de sistema **não** garante segurança: ele se combina com Guardrails e **menor privilégio** nas ferramentas.

## Parte 6 - Registrar os custos
1. Execute a célula da **Parte 6** e anote os **tokens de entrada e saída** da última hora.
2. Preencha a tabela abaixo com o preço atual da página de preços do Bedrock (Nova Lite) e estime o custo dos cenários.

| Peça | O que cobra | Meu número |
|---|---|---|
| Bedrock (Nova Lite) | tokens de entrada e de saída | |
| Endpoint serverless | requisições e tempo de computação | |
| Knowledge base e S3 Vectors | consultas e vetores armazenados | |
| Pipeline de ML | tempo das instâncias (Spot) | |

> **Cai na prova:** para **reduzir custo** de IA generativa: modelo menor, respostas curtas (`maxTokens`), **prompt caching**, batch e cache de respostas. Para ML: Spot, serverless e instâncias do tamanho certo.

## Pontos de verificação
- Versão do modelo **aprovada** e endpoint serverless `InService`
- `risco_de_churn` retornando o resultado do **modelo**, e `consultar_manual` trazendo trechos dos manuais
- Os 7 cenários executados, com as respostas lidas e comparadas com o esperado
- **Cai na prova:** Model Registry e aprovação, endpoint serverless x tempo real, ferramenta de agente, RAG, teste de agente por cenário, custo por tokens

## Limpeza
**Não apague nada agora.** O lab 14.3 usa este mesmo endpoint, a knowledge base e o agente, e termina com a limpeza total e a conferência de custos.
Se precisar parar antes, **pare o espaço do JupyterLab** (o endpoint serverless não cobra parado).
