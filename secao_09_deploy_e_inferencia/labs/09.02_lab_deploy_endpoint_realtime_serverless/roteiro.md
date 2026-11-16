# Lab 9.2 - Deploy de endpoint real-time e serverless, com auto scaling

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Este é o lab com **maior risco de custo** do curso: leia o aviso e execute a limpeza.

> **Custos e Free Tier.** Custo estimado: **US$ 0,10 a 0,40, se você apagar tudo no fim da aula.** O endpoint de **tempo real cobra por hora enquanto existir** (uma instância `ml.m5.large`; durante a escala, duas). Esquecido por um dia, ele consome uma parte relevante do crédito, e **perto do limite de gasto a AWS passa a bloquear a criação de endpoints**. Faça o lab inteiro de uma vez e **execute a limpeza**.

## Objetivo
Implantar o modelo de churn em um endpoint de **tempo real** e em um **serverless**, invocar e medir a latência, configurar **auto scaling** por target tracking e gerar carga para ver a escala.

## Pré-requisitos
- Lab 6.2 concluído (`dados/modelos/modelos_lab_06_02.json`) e dados do lab 3.5 (`dados/processado/test`)
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon SageMaker AI (Endpoints, serverless)
- Application Auto Scaling e Amazon CloudWatch

## Arquitetura
```
Model (imagem XGBoost + model.tar.gz) --> Endpoint config --> Endpoint tempo real (ml.m5.large, 1 a 2 instâncias)
                                      \-> Endpoint serverless (2 GB, concorrência 5)
Application Auto Scaling (target tracking: InvocationsPerInstance = 100) <-- CloudWatch
```

## Parte 1 - Implantar o endpoint de tempo real
1. Abra `09_endpoints.ipynb`, execute as células de instalação e de contexto.
2. Execute a célula da **Parte 1**: cria o **Model** e faz o `deploy` em uma instância `ml.m5.large`. Leva alguns minutos.
3. No console, acompanhe em **SageMaker AI**, **Inference**, **Endpoints**: `Creating` e depois `InService`.

**Resultado esperado:** o endpoint `mla-churn-rt` em `InService`.

> **Cai na prova:** o deploy envolve **Model** (container mais artefato), **Endpoint config** (variantes e instâncias) e **Endpoint**. Tempo real **cobra por hora de instância**.

## Parte 2 - Invocar e medir a latência
1. Execute as células da **Parte 2**: o notebook envia uma linha do conjunto de teste (sem o alvo) e mostra a **probabilidade de churn**.
2. Veja a **mediana** e o **p95** da latência de 30 chamadas.

**Resultado esperado:** uma probabilidade entre 0 e 1 e latência de dezenas de milissegundos.

## Parte 3 - Endpoint serverless
1. Execute as células da **Parte 3**: o `ServerlessInferenceConfig` define **memória** (2 GB) e **concorrência máxima** (5). Não há tipo de instância.
2. Anote a latência da **primeira chamada** (cold start) e a das seguintes.

**Resultado esperado:** a primeira chamada é mais lenta; as seguintes, parecidas com as do tempo real.

> **Cai na prova:** **serverless** escala a zero e **paga por uso**, com **cold start**. É bom para tráfego irregular. **Tempo real** tem baixa latência constante e mínimo de uma instância.

## Parte 4 - Configurar o auto scaling
1. Execute a célula da **Parte 4**. Ela registra o endpoint como alvo escalável (mínimo 1 e máximo 2 instâncias) e cria a política **target tracking** em `SageMakerVariantInvocationsPerInstance`, com alvo de 100.
2. Confira no console, no endpoint, a aba **Endpoint runtime settings** (ou **Settings**), a configuração de escala.

**Resultado esperado:** `instâncias (atual, desejada): (1, 1)`.

> **Cai na prova:** **target tracking** mantém a métrica perto do alvo; `InvocationsPerInstance` é a métrica padrão; o **cooldown** evita oscilação. Escalar a zero **não** vale para endpoints de tempo real.

## Parte 5 - Gerar carga e ver a escala
1. Execute a célula da **Parte 5**: ela dispara 8 threads por cerca de 7 minutos. O notebook imprime a taxa de requisições por minuto.
2. Em seguida, a célula seguinte acompanha o número de instâncias. O alarme do CloudWatch precisa de alguns minutos de dados antes de agir.
3. Veja as **atividades de escala** (`describe_scaling_activities`).

**Resultado esperado:** a contagem desejada vai para 2 e, depois de alguns minutos, a atual também. A escala **não é instantânea**: o alarme, a criação da instância e o cooldown levam minutos.

## Pontos de verificação
- Dois endpoints funcionando e a diferença de latência e de custo entre eles
- Política de auto scaling criada e atividade de escala registrada
- **Cai na prova:** tempo real x serverless x assíncrona x batch; escala por `InvocationsPerInstance`; mínimo de 1 instância no tempo real

## Limpeza (obrigatória)
1. Execute a célula de limpeza do notebook: remove a política e o alvo de escala, apaga os **dois endpoints**, as **configs** e o **modelo**.
2. Confira em **SageMaker AI**, **Endpoints**, que não sobrou nenhum endpoint `mla-churn-*`. Se o notebook foi interrompido, rode `python limpeza.py` nesta pasta.
3. **Pare o espaço** do JupyterLab.
