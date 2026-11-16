# Lab 7.3 - Rastreando experimentos com MLflow e registrando o melhor modelo

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,20 a 1,00**. O **tracking server do MLflow cobra por hora enquanto existir** (e leva cerca de 20 minutos para criar). **Apague-o no fim do lab.** O notebook também tem um modo local, sem servidor e sem custo, para praticar o código.

## Objetivo
Registrar parâmetros, métricas e artefatos de três treinos no **MLflow do SageMaker AI**, comparar as execuções e promover o melhor modelo ao **SageMaker Model Registry**, aprovando a versão que será implantada nos próximos labs.

## Pré-requisitos
- Lab 6.2 concluído (modelo XGBoost e `dados/modelos/modelos_lab_06_02.json`)
- A política `mla-ia-generativa` na role de execução (lab 1.5), que inclui as permissões do MLflow
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon SageMaker AI (MLflow, Model Registry)
- Amazon S3 (artefatos do MLflow)

## Arquitetura
```
Notebook (3 treinos sklearn) --mlflow--> Tracking server (SageMaker MLflow) --> artefatos no S3
                                                  |
                       register_model --> SageMaker Model Registry (mla-churn-modelo)
XGBoost do lab 6.2 ---create_model_package---> Model Registry (mla-churn-xgb): Pendente -> Aprovado
```

## Parte 1 - Criar o tracking server (comece por aqui)
1. No console, abra **Amazon SageMaker AI** e **MLflow** no menu lateral (ou, no Studio, **MLflow**).
2. **Create MLflow Tracking Server** (Criar servidor de tracking). Nome: `mla-mlflow`. Tamanho: **Small**.
3. **Artifact storage location:** `s3://mla-c02-<conta>-us-east-2/lab-07-03/mlflow`. **IAM role:** a role de execução do Studio. Ative o **registro automático de modelos** (automatic model registration), se a tela oferecer.
4. Crie e **siga para a Parte 2**: a criação leva cerca de 20 minutos. Volte quando o status for `Created`.

**Resultado esperado:** o servidor aparece como `Creating` e depois `Created`.

> **Cai na prova:** o **MLflow no SageMaker AI** é a forma gerenciada de rastrear experimentos (parâmetros, métricas, artefatos) e se integra ao **Model Registry**.

## Parte 2 - Conectar o notebook
1. Abra `07_mlflow_registry.ipynb` e execute as células de instalação e de contexto.
2. Execute a célula de conexão. Ela confere que o servidor está `Created` e aponta o MLflow para o ARN dele.
   - Sem servidor disponível? Troque `USAR_SAGEMAKER_MLFLOW = False` na célula inicial e use o MLflow local (as Partes 5 e 6 que dependem do SageMaker ficam de fora).

**Resultado esperado:** `tracking: arn:aws:sagemaker:...:mlflow-tracking-server/mla-mlflow`.

## Parte 3 - Carregar os dados
1. Execute a célula que lê treino, validação e teste (os arquivos do lab 3.5).

**Resultado esperado:** os três conjuntos com as mesmas formas do lab anterior.

## Parte 4 - Rodar três experimentos
1. Leia a célula dos candidatos: regressão logística, Random Forest e Gradient Boosting, cada um com os seus parâmetros.
2. Execute a célula. Para cada modelo, o notebook abre um **run** e registra **parâmetros**, **tags**, **métricas** (AUC, recall, precisão e F1) e o **modelo** como artefato.

**Resultado esperado:** três linhas com AUC e recall de validação, e um `run` por modelo no MLflow.

## Parte 5 - Comparar as execuções
1. Execute a célula da tabela (`mlflow.search_runs`), ordenada por AUC.
2. Execute a célula que gera o **link da interface do MLflow**, abra-o, selecione os três runs e clique em **Compare**.

**Resultado esperado:** a tabela com os runs e a tela de comparação lado a lado.

## Parte 6 - Registrar o melhor modelo
1. Execute as células da Parte 6: o melhor run é registrado no MLflow como `mla-churn-modelo` e, pelo registro automático, aparece no **SageMaker Model Registry**, onde o notebook muda o status para **Approved**.

**Resultado esperado:** `aprovado no Model Registry: arn:aws:sagemaker:...:model-package/mla-churn-modelo/1`.

## Parte 7 - Registrar o XGBoost que vamos implantar
1. Execute as células da Parte 7: cria o grupo `mla-churn-xgb` e uma **versão** apontando para o artefato do lab 6.2, com status `PendingManualApproval`, e depois aprova.
2. No console, **SageMaker AI**, **Models**, **Model registry**, veja o grupo, a versão e o status de aprovação.

**Resultado esperado:** a versão do `mla-churn-xgb` com status **Approved**.

> **Cai na prova:** o **Model Registry** guarda **versões** de modelos em **grupos**, com **estados de aprovação** (pendente, aprovado, rejeitado). A mudança de estado pode disparar o deploy automático (EventBridge).

## Pontos de verificação
- Três runs comparados no MLflow e o melhor identificado
- Duas versões no Model Registry (`mla-churn-modelo` e `mla-churn-xgb`)
- Você entende a diferença entre rastrear um experimento (MLflow) e versionar um modelo para produção (Model Registry)
- **Cai na prova:** reprodutibilidade (código, dados, parâmetros, métricas e artefatos), baseline e aprovação de modelos

## Limpeza
1. Execute a última célula: `delete_mlflow_tracking_server`. Confirme no console que o servidor `mla-mlflow` está em exclusão ou foi apagado.
2. **Não apague** o grupo `mla-churn-xgb`: o lab de CI/CD usa a aprovação.
3. **Pare o espaço** do JupyterLab e rode o inventário do notebook para conferir que o tracking server sumiu.
