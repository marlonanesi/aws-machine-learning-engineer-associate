# Lab 10.2 - Construindo um pipeline com SageMaker Pipelines

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,20 a 0,60**. Três jobs curtos em `ml.m5.large` (processamento, treino e avaliação) na primeira execução. A segunda execução usa o **cache** e custa quase nada. Nada fica ligado depois.

## Objetivo
Montar um pipeline do modelo de churn com **processamento, treino, avaliação, condição e registro**, executá-lo no **SageMaker Pipelines**, ver a ramificação do passo **Condition** (registrar ou falhar) e reexecutar com outro parâmetro.

## Pré-requisitos
- Labs 3.5 e 7.3 concluídos (o `preprocess.py` do lab 3.5 e o grupo `mla-churn-xgb` no Model Registry)
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon SageMaker AI (Pipelines, Processing, Training, Model Registry)
- Amazon S3

## Arquitetura
```
Processar (preprocess.py) --> Treinar (XGBoost, Spot) --> Avaliar (avaliar.py -> evaluation.json)
                                                              |
                                           Condition: AUC >= LimiarAuc ?
                                            sim: RegistrarModelo (PendingManualApproval)
                                            não: FalharAucBaixo
```

## Parte 1 - Parâmetros e sessão
1. Abra `10_pipeline.ipynb`, execute as células de instalação, de contexto e a que copia o `preprocess.py` do lab 3.5.
2. Execute a célula da **Parte 1**: define os parâmetros `DadosEntrada` e `LimiarAuc` e a `PipelineSession`.

**Resultado esperado:** parâmetros criados. A `PipelineSession` faz o SDK **descrever** os passos, e não executá-los.

> **Cai na prova:** **parâmetros** permitem reexecutar o pipeline com valores diferentes sem mudar o código.

## Parte 2 - Passo de processamento
1. Execute a célula do `ProcessingStep` e leia: entrada vinda do parâmetro, quatro saídas e **cache** de 2 horas.

**Resultado esperado:** o objeto `passo_processar` criado, sem executar nada ainda.

## Parte 3 - Passo de treino
1. Execute a célula do `TrainingStep`. As entradas de treino e de validação vêm de `passo_processar.properties...`: assim o pipeline sabe que o treino **depende** do processamento.

**Resultado esperado:** `passo_treinar` criado. O pipeline monta o grafo pelas dependências das propriedades.

## Parte 4 - Passo de avaliação
1. Leia o `avaliar.py`: abre o modelo, prediz no teste e grava `evaluation.json` com AUC, recall e precisão.
2. Execute a célula do passo de avaliação com o **PropertyFile**, que permite ler valores do JSON em outros passos.

**Resultado esperado:** `passo_avaliar` criado.

## Parte 5 - Condição, registro e falha
1. Execute a célula da Parte 5. A condição compara `metricas.auc.valor` do JSON com `LimiarAuc`. Se passar, o `ModelStep` **registra** a versão em `mla-churn-xgb` como `PendingManualApproval`. Senão, o `FailStep` interrompe com uma mensagem.

**Resultado esperado:** os passos `AucPassouNoLimiar`, `RegistrarModelo` e `FalharAucBaixo` criados.

> **Cai na prova:** **Condition** ramifica o fluxo por uma métrica; **RegisterModel/ModelStep** grava no Model Registry; **Fail** interrompe com erro claro.

## Parte 6 - Criar e executar o pipeline
1. Execute `pipeline.upsert` e `pipeline.start`. No console, abra **SageMaker AI**, **Pipelines**, `mla-churn-pipeline`, **Executions**, e veja o **grafo** ganhando cor passo a passo.
2. Execute a espera e a listagem dos passos.

**Resultado esperado:** todos os passos `Succeeded`, e uma nova versão de modelo em `PendingManualApproval` no grupo `mla-churn-xgb` (listada pelo notebook). A execução leva uns 10 a 15 minutos.

## Parte 7 - Reexecutar com outro limiar
1. Execute a célula da Parte 7: `LimiarAuc = 0.99`, que nenhum modelo alcança.
2. Observe: **Processar** e **Treinar** vêm do **cache** (rápidos), a condição é falsa e o pipeline termina em `FalharAucBaixo`.

**Resultado esperado:** execução em `Failed`, com a mensagem `AUC abaixo do limiar 0.99`. Nenhuma versão nova foi registrada.

> **Cai na prova:** **cache de passos** economiza tempo e custo em reexecuções com as mesmas entradas.

## Pontos de verificação
- Pipeline executado com sucesso e uma versão nova no Model Registry
- Uma execução falhando de propósito pela condição
- Você sabe explicar steps, dependências por propriedades, parâmetros, cache e condição
- **Cai na prova:** Pipelines (ecossistema SageMaker) x Step Functions (vários serviços) x MWAA (Airflow)

## Limpeza
1. Execute a célula final: apaga a **definição do pipeline** e os checkpoints do Spot.
2. **Não apague** os pacotes do Model Registry: o próximo lab usa a aprovação.
3. **Pare o espaço** do JupyterLab.
