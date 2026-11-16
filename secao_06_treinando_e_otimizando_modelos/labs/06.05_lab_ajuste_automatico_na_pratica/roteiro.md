# Lab 6.5 - Ajuste automático de hiperparâmetros na prática

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,15 a 0,50**. São 8 training jobs curtos em `ml.m5.large` com Spot (2 em paralelo). Os jobs terminam sozinhos e não cobram depois. **O AMT multiplica o custo de um treino pelo número de jobs.**

## Objetivo
Configurar um **tuning job** do **SageMaker Automatic Model Tuning (AMT)** para o XGBoost de churn, acompanhar os trials, escolher o melhor modelo e comparar com o baseline do lab 6.2.

## Pré-requisitos
- Lab 6.2 concluído (arquivo `dados/modelos/modelos_lab_06_02.json` e dados processados)
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon SageMaker AI (Automatic Model Tuning, Training)
- Amazon S3 e Amazon CloudWatch

## Parte 1 - O baseline
1. Abra `06_amt.ipynb`, execute as células de instalação, contexto e a leitura das referências do lab 6.2.
2. Execute a célula do **baseline**: ela lê o AUC de validação do job anterior.

**Resultado esperado:** o notebook imprime o nome do job base e o `validation:auc` dele (por volta de 0,77).

## Parte 2 - Configurar o tuning
1. Leia a célula de configuração e identifique as quatro decisões do AMT:
   - **faixas** dos hiperparâmetros (`eta`, `max_depth`, `subsample`, `min_child_weight`, `colsample_bytree`);
   - **métrica objetivo** (`validation:auc`, que o próprio job escreve no log) e se é para **maximizar**;
   - **orçamento**: `max_jobs=8` e `max_parallel_jobs=2`;
   - **estratégia**: `Bayesian`, e `early_stopping_type="Auto"` para interromper os trials fracos.

**Resultado esperado:** você consegue justificar por que 2 jobs em paralelo combinam com a busca bayesiana (cada rodada aprende com a anterior).

> **Cai na prova:** a métrica do AMT precisa ser **emitida pelo job**. Estratégias: **Bayesian** (padrão), **Random**, **Grid** e **Hyperband**. Mais paralelismo termina antes, mas aprende menos entre as rodadas.

## Parte 3 - Lançar e acompanhar
1. Execute `tuner.fit`. O tuning leva em torno de 15 a 20 minutos.
2. No console, abra **SageMaker AI**, **Hyperparameter tuning jobs**, e acompanhe os trials, as métricas e os que foram interrompidos.

**Resultado esperado:** o tuning job termina em `Completed` com 8 trials (alguns podem aparecer como `Stopped`, por early stopping).

## Parte 4 - Os trials e o melhor modelo
1. Execute as células que mostram a **tabela de trials**, o **gráfico do AUC** por trial com a linha do baseline e o resumo do melhor job.

**Resultado esperado:** uma tabela ordenada por AUC, um gráfico em que alguns trials superam a linha do baseline e os hiperparâmetros do melhor trial. O ganho costuma ser modesto: AMT melhora o modelo, mas não faz milagre com dados limitados.

## Parte 5 - Avaliar no teste
1. Execute a célula que baixa o melhor modelo e calcula AUC, recall, precisão e F1 no conjunto de teste.

**Resultado esperado:** métricas parecidas ou um pouco melhores que as do XGBoost do lab 6.2. Discuta se o ganho justifica o custo de 8 treinos.

## Pontos de verificação
- Tuning job concluído e melhor modelo identificado
- Você sabe configurar faixas, métrica, orçamento e estratégia
- **Cai na prova:** custo do AMT = custo de um treino x número de jobs; warm start reaproveita um tuning anterior; Hyperband e early stopping economizam nos trials fracos

## Limpeza
1. O tuning termina sozinho. A última célula apaga os **checkpoints** do Spot.
2. **Pare o espaço** do JupyterLab. Mantenha os artefatos de modelo (os próximos labs usam).
