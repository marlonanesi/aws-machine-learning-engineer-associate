# Lab 6.2 - Treinando o modelo de churn: XGBoost built-in (Spot) e script mode

> **Status: RASCUNHO.** Script de treino testado localmente (AUC de validação por volta de 0,77 nos dados sintéticos). Falta executar no SageMaker AI numa conta nova (versões das imagens, cota de Spot).

> **Custos e Free Tier.** Custo estimado: **US$ 0,10 a 0,40**. Dois training jobs curtos em `ml.m5.large`, com Spot. Os jobs terminam sozinhos e **nada fica cobrando** depois. Só o espaço do JupyterLab continua ligado até você pará-lo.

## Objetivo
Treinar o modelo de churn de duas formas no **SageMaker AI**: com o **algoritmo built-in XGBoost** usando **Managed Spot Training**, e com o **seu próprio script scikit-learn** em **script mode**, e comparar os dois no conjunto de teste.

## Pré-requisitos
- Lab 3.5 concluído (arquivos em `dados/processado/`)
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon SageMaker AI (Training, Managed Spot Training)
- Amazon S3 e Amazon CloudWatch (logs e métricas)

## Arquitetura
```
S3 dados/processado/{train,validation}
        |-- Estimator built-in XGBoost (Spot) --> model.tar.gz no S3
        |-- Estimator SKLearn + treino_sklearn.py (script mode) --> model.tar.gz no S3
Notebook: baixa os dois modelos e avalia no teste (sem criar endpoint)
```

## Parte 1 - Conferir os dados
1. Abra `06_treino.ipynb`, execute as células de instalação e de contexto.
2. Execute a célula que lê o tamanho dos três conjuntos.

**Resultado esperado:** treino com 14.000 linhas e 21 colunas de features mais o alvo, validação e teste com 3.000 linhas, e churn em torno de 12% nos três.

## Parte 2 - Treinar o XGBoost built-in com Spot
1. Leia a célula do `Estimator`: imagem do **algoritmo built-in**, `ml.m5.large`, `use_spot_instances=True`, `max_run`, `max_wait` e `checkpoint_s3_uri`.
2. Execute a célula e acompanhe os logs. Em paralelo, abra no console **SageMaker AI**, **Training jobs**, e veja o job em andamento.

**Resultado esperado:** o job passa por `Starting`, `Downloading`, `Training`, `Uploading` e termina em `Completed`. As métricas de `validation-auc` aparecem nos logs a cada rodada.

> **Cai na prova:** Managed Spot Training usa capacidade ociosa com **até 90% de desconto**. Para tolerar interrupções, o job grava **checkpoints no S3** (`checkpoint_s3_uri`). `max_wait` precisa ser **maior ou igual** a `max_run`.

## Parte 3 - Quanto o Spot economizou?
1. Execute a célula que compara `TrainingTimeInSeconds` e `BillableTimeInSeconds`.

**Resultado esperado:** o tempo cobrado é menor que o tempo de treino (por exemplo 60% a 70% menor). Em jobs curtos, a economia pode ser pequena: o ganho cresce em treinos longos.

## Parte 4 - Treinar com script mode
1. Abra o arquivo `treino_sklearn.py` e leia: ele recebe os hiperparâmetros por argumentos, lê os dados em `SM_CHANNEL_TRAIN` e `SM_CHANNEL_VALIDATION`, treina uma Random Forest e salva `model.joblib` em `SM_MODEL_DIR`. As linhas `validation_auc=...` impressas viram **métricas** pelo `metric_definitions`.
2. Execute a célula do estimator `SKLearn` e acompanhe o job.

**Resultado esperado:** `Completed`, com as métricas `validation:auc` e `validation:recall` listadas ao final.

> **Cai na prova:** **script mode** = seu código num container do framework gerenciado pelo SageMaker, com dados em `SM_CHANNEL_*`, modelo em `SM_MODEL_DIR` e hiperparâmetros como argumentos. É o meio-termo entre o built-in e um container próprio.

## Parte 5 - Comparar no conjunto de teste
1. Execute as células que baixam os dois `model.tar.gz`, carregam os modelos e calculam AUC, recall, precisão e F1 **no conjunto de teste**, sem criar endpoint.
2. Leia a matriz de confusão do XGBoost.

**Resultado esperado:** uma linha de métricas por modelo, com AUC em torno de 0,75 a 0,80. Escolha o modelo com base na métrica de negócio: para a Conecta Fibra, **recall** pesa mais (o falso negativo custa caro).

## Pontos de verificação
- Dois training jobs concluídos e dois artefatos `model.tar.gz` no S3
- Você viu a economia do Spot e sabe o papel dos checkpoints
- A referência dos modelos foi salva em `dados/modelos/modelos_lab_06_02.json` (os próximos labs usam)
- **Cai na prova:** built-in x script mode x container próprio; Spot e checkpoints; entrada de dados em canais; métricas por `metric_definitions`

## Limpeza
1. Os training jobs terminam sozinhos. A última célula apaga só os **checkpoints**. **Mantenha** os artefatos de modelo para os próximos labs.
2. **Pare o espaço** do JupyterLab no Studio.
