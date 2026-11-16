# Lab 12.2 - Detectando drift com SageMaker Model Monitor

> **Status: RASCUNHO.** Código escrito e a transformação dos dados com drift testada localmente (consumo e chamados maiores). Falta executar no SageMaker AI numa conta nova.

> **Custos e Free Tier.** Custo estimado: **US$ 0,30 a 0,80**. O endpoint (`ml.m5.large`) cobra **por hora enquanto existir** e cada execução do monitor usa um job em `ml.m5.xlarge` por alguns minutos. **Faça o lab inteiro de uma vez e execute a limpeza.**

## Objetivo
Ligar a **captura de dados** num endpoint, gerar o **baseline** com os dados de treino, enviar tráfego normal e tráfego com **drift**, e ler o **relatório de violações** do **SageMaker Model Monitor** (data quality).

## Pré-requisitos
- Labs 3.5 e 6.2 concluídos (features, parâmetros de pré-processamento e modelo) e os arquivos `clientes_conecta_drift.csv` e `processado/features/` em `dados/`
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon SageMaker AI (Endpoints, Model Monitor)
- Amazon S3, Amazon CloudWatch

## Arquitetura
```
Requisições --> Endpoint (Data Capture 100%) --> S3 captura/
Baseline (treino): estatísticas + restrições --> S3
Monitor (NOW): captura x baseline --> relatório de violações (S3) + métricas (CloudWatch)
```

## Parte 1 - Endpoint com captura de dados
1. Abra `12_model_monitor.ipynb` e execute as células de instalação, de contexto e a que traz o `preprocess.py` do lab 3.5.
2. Execute a célula da **Parte 1**: faz o deploy do modelo com `DataCaptureConfig` (captura requisições e respostas a 100%). Leva alguns minutos.

**Resultado esperado:** endpoint `mla-churn-monitorado` em `InService`.

> **Cai na prova:** o Model Monitor começa com a **captura de dados** do endpoint (requisição e resposta) no S3.

## Parte 2 - Gerar o baseline
1. Execute as células da **Parte 2**: preparam um CSV de features **com cabeçalho** e rodam `suggest_baseline`, que cria um **job de processamento** e produz **estatísticas** e **restrições**.
2. Leia a tabela de estatísticas (média, desvio por feature) e o exemplo de restrição (tipo, valores completos, faixa).

**Resultado esperado:** estatísticas por feature e restrições sugeridas, como `completeness` e o tipo inferido. É a "régua" do que é normal.

> **Cai na prova:** o **baseline** é gerado a partir dos **dados de treino** e serve de referência para detectar violações.

## Parte 3 - Tráfego normal
1. Execute a célula que envia 100 clientes do conjunto de teste ao endpoint.

**Resultado esperado:** `100 requisições normais enviadas`. Os dados capturados levam alguns minutos para aparecer no S3.

## Parte 4 - Monitoramento 1 (sem drift)
1. Execute as células da **Parte 4**: o notebook espera 2 minutos, cria um monitor com a expressão `NOW` (execução imediata) e acompanha o status até concluir (alguns minutos).
2. Leia o número de **violações**.

**Resultado esperado:** `Completed` com nenhuma violação, ou com poucas e pouco relevantes.

## Parte 5 - Tráfego com drift
1. Execute as células da **Parte 5**: transformam os clientes de `clientes_conecta_drift.csv` com o **mesmo pré-processamento** do treino e enviam 800 requisições.
2. Confira a diferença de `log_uso` (e de chamados) entre os dados normais e os com drift.

**Resultado esperado:** o consumo médio (em log) sobe de cerca de 5,0 para cerca de 5,6 e os chamados dobram, aproximadamente.

## Parte 6 - Monitoramento 2 (com drift)
1. Execute as células da **Parte 6**: um segundo monitor `NOW` roda sobre a janela que agora tem 100 requisições normais e 800 com drift.
2. Leia as **violações** (`baseline_drift_check`) e as features afetadas.
3. No console, abra o endpoint, aba **Monitoring**, e veja os mesmos resultados.

**Resultado esperado:** status `CompletedWithViolations` e violações em features como `log_uso` e `chamados_suporte_90d`.

> **Cai na prova:** o **data quality monitor** detecta **data drift** comparando os dados atuais com o baseline. As violações geram **métricas no CloudWatch**, que podem acionar um **alarme** e o **retreino**.

## Pontos de verificação
- Captura ligada, baseline criado, monitor executado duas vezes
- Você identificou quais features violaram o baseline
- **Cai na prova:** quatro monitores (data quality, model quality, bias drift, feature attribution drift); model quality precisa do ground truth; schedule periódico

## Limpeza (obrigatória)
1. Execute a última célula do notebook: apaga os **schedules**, o **endpoint**, a **config** e o **modelo**. Se o notebook foi interrompido, rode `python limpeza.py` nesta pasta.
2. Confira em **SageMaker AI**, **Endpoints**, que não sobrou nenhum endpoint.
3. **Pare o espaço** do JupyterLab.
