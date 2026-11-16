# Lab 12.4 - Dashboards e alarmes para endpoints e Bedrock

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,05 a 0,30**. O endpoint é **serverless** (sem custo parado). O dashboard, os alarmes e o log de invocação cobram centavos, e o log group tem retenção de 7 dias. **Apague tudo no fim e desligue o log de invocação.**

## Objetivo
Montar um **dashboard do CloudWatch** com métricas de um endpoint do SageMaker e do uso de tokens do Bedrock, ligar os **logs de invocação** do Bedrock, criar **alarmes** com notificação por e-mail e consultar os logs com o **Logs Insights**.

## Pré-requisitos
- Labs 6.2 e 8.2 concluídos
- Espaço `mla-lab` do JupyterLab em execução; usuário `mla-admin` e **CloudShell**
- Um e-mail para receber os alertas
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon CloudWatch (métricas, dashboard, alarmes, Logs Insights), Amazon SNS
- Amazon SageMaker AI (endpoint serverless) e Amazon Bedrock

## Parte 1 - Endpoint serverless
1. Abra `12_dashboard_alarmes.ipynb`, execute as células de instalação e de contexto. **Troque** a variável `EMAIL` pelo seu e-mail.
2. Execute a célula do endpoint serverless `mla-churn-obs`.

**Resultado esperado:** endpoint `InService`, sem instância ligada (serverless).

## Parte 2 - Ligar o log de invocação do Bedrock (CloudShell)
1. No **CloudShell**, na pasta deste lab, execute `python habilitar_logs_bedrock.py`.
2. O script cria o log group `/mla/bedrock/invocacoes` (retenção de 7 dias) e uma role mínima para o Bedrock gravar nele, e liga o **model invocation logging**.

**Resultado esperado:** `log de invocação do Bedrock LIGADO`.

> **Cai na prova:** o **log de invocação** do Bedrock registra **prompts, respostas e tokens** no CloudWatch Logs ou no S3. Cuidado: prompts podem conter **dados pessoais**; use retenção curta e controle de acesso.

## Parte 3 - Gerar tráfego
1. Volte ao notebook e execute as células que enviam **60 requisições válidas** e **5 inválidas** ao endpoint (as inválidas geram erros **4XX**).
2. Execute as 18 chamadas ao Bedrock (os prompts do lab 8.2, 3 rodadas).

**Resultado esperado:** métricas de invocações, latência, erros e tokens sendo geradas. Podem levar alguns minutos para aparecer.

## Parte 4 - O dashboard
1. Execute a célula que cria o dashboard `mla-ml-ia` a partir de `dashboard.json` e abra o link impresso.
2. Veja os 6 widgets: invocações, **latência do modelo** (p95 e overhead), **erros 4XX e 5XX**, **tokens** do Bedrock, **latência** do Bedrock e invocações com **limitação de taxa**.

**Resultado esperado:** um painel único com as métricas de ML e de IA generativa. Ajuste o período para os últimos 15 minutos.

> **Cai na prova:** **ModelLatency** x **OverheadLatency**, erros **4XX** (cliente) x **5XX** (servidor), e os tokens de entrada e de saída do Bedrock são as métricas-chave.

## Parte 5 - Alarmes com notificação
1. Execute a célula do **SNS** e **confirme a assinatura** no e-mail recebido.
2. Execute a célula dos **três alarmes**: erros 4XX do endpoint, latência p95 do modelo e **tokens de saída por hora** (proteção de custo).
3. Execute a célula que envia mais requisições inválidas e aguarde. Veja o estado dos alarmes.

**Resultado esperado:** `mla-endpoint-erros-4xx` em `ALARM` e um e-mail de alerta.

> **Cai na prova:** **alarmes** do CloudWatch avaliam uma métrica contra um limite e acionam **ações** (SNS, auto scaling). Um alarme de **tokens** protege o custo de IA generativa.

## Parte 6 - Logs com o Logs Insights
1. Execute a célula da consulta. Ela lista as chamadas mais recentes do Bedrock com `modelId`, tokens de entrada e de saída.

**Resultado esperado:** uma tabela com as últimas chamadas e os tokens de cada uma.

## Pontos de verificação
- Dashboard com métricas de endpoint e de Bedrock
- Alarme disparado e e-mail recebido
- Consulta ao log de invocação funcionando
- **Cai na prova:** CloudWatch (métricas, logs, alarmes, dashboards), Logs Insights, SNS; log de invocação do Bedrock

## Limpeza
1. Execute a última célula do notebook: apaga alarmes, dashboard, tópico SNS, endpoint, config e modelo.
2. No **CloudShell**, execute `python habilitar_logs_bedrock.py --desligar`: desliga o log de invocação e apaga o log group e a role.
3. **Pare o espaço** do JupyterLab. Se o notebook foi interrompido, rode `python limpeza.py` nesta pasta.
