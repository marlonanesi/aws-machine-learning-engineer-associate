# Lab 3.5 - Preparando dados e features com SageMaker Processing e Feature Store

> **Status: RASCUNHO.** Código escrito e o script de pré-processamento testado localmente. Falta executar no SageMaker AI numa conta nova (versão da imagem do scikit-learn e API do Feature Store no SDK 2.x).

> **Custos e Free Tier.** Custo estimado: **US$ 0,20 a 0,60**. O Processing job em `ml.m5.large` roda poucos minutos. O Feature Store cobra pelo online store enquanto o grupo existir. **Execute a limpeza.** Lembre de ter o espaço do JupyterLab ligado (e de parar depois).

## Objetivo
Transformar os dados sujos da Conecta Fibra em conjuntos de treino, validação e teste com um **Processing job**, e guardar as features no **SageMaker Feature Store**, consultando o online store (milissegundos) e o offline store (Athena).

## Pré-requisitos
- Labs 1.5 e 2.4 concluídos (o arquivo `dados/clientes_conecta.csv` no seu bucket)
- Espaço `mla-lab` do JupyterLab em execução (**Run space**) e a pasta do curso aberta
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon SageMaker AI (Processing, Feature Store)
- Amazon S3 e Amazon Athena (consulta do offline store)

## Arquitetura
```
S3 dados/clientes_conecta.csv --Processing job (preprocess.py)--> S3 dados/processado/{train,validation,test,features}
                                                                      |
                                            features.csv --ingest--> Feature Store (online + offline) --> Athena
```

## Parte 1 - Olhar os dados sujos
1. Abra o notebook `03_preprocessamento_features.ipynb` e execute as células de instalação e de contexto.
2. Execute a célula da **Parte 1**: ela mostra linhas duplicadas, faturas negativas, nulos e as variações de escrita em `plano`.

**Resultado esperado:** cerca de 600 duplicados, 35 faturas negativas, centenas de nulos e valores como `300mb` e ` 300 MB` na coluna `plano`.

## Parte 2 - Ler o script de pré-processamento
1. Execute a célula que imprime o `preprocess.py` e leia com calma. A ordem importa:
   1. **limpeza sem aprendizado** (duplicados, texto do `plano` e `uf`, fatura negativa vira nulo);
   2. **divisão** estratificada em 70% treino, 15% validação e 15% teste;
   3. **estatísticas aprendidas só no treino** (mediana, média, desvio, teto de outliers);
   4. **as mesmas regras aplicadas aos três conjuntos** (imputação, flag `nps_ausente`, log do uso, razão `chamados_por_mes`, one-hot e faixas do contrato).

**Resultado esperado:** você consegue explicar por que a mediana é calculada só no treino (evitar **vazamento de dados**).

> **Cai na prova:** vazamento acontece quando informação do teste influencia o treino, por exemplo ao calcular média com o dataset inteiro antes da divisão.

## Parte 3 - Executar o Processing job
1. Execute a célula da **Parte 3**. O SageMaker sobe um container do scikit-learn em `ml.m5.large`, executa o script e grava as saídas no S3.
2. Acompanhe os logs na saída da célula e, em paralelo, no console: **SageMaker AI**, **Processing jobs**.

**Resultado esperado:** status `Completed`. O job leva alguns minutos.

## Parte 4 - Conferir as saídas
1. Execute a célula de conferência. Ela mostra o **relatório de limpeza** (quantos duplicados e negativos foram tratados) e o tamanho de cada conjunto.
2. No **S3**, abra `dados/processado/` e veja as pastas `train`, `validation`, `test` e `features`.

**Resultado esperado:** 14.000 linhas de treino e 3.000 de validação e de teste, com a mesma taxa de churn (cerca de 12%) nos três: a divisão foi **estratificada**. O arquivo de treino tem o alvo na primeira coluna e **não tem cabeçalho** (formato do XGBoost built-in).

## Parte 5 - Criar o Feature Store
1. Execute as células da **Parte 5**. O notebook lê `features.csv`, infere as definições de features e cria o feature group `mla-fg-clientes-conecta` com **online store** e **offline store**.
2. No console, abra **SageMaker AI**, **Feature Store** e veja o grupo, o identificador `cliente_id` e o `event_time`.

**Resultado esperado:** status `Created`.

## Parte 6 - Ingerir e consultar
1. Execute a ingestão (`fg.ingest`). Os 20 mil registros entram em poucos minutos.
2. Execute a leitura do **online store**: o notebook busca um cliente e mostra o tempo em milissegundos.
3. Execute a consulta do **offline store** pelo Athena. Os dados podem levar alguns minutos para aparecerem: o notebook tenta de novo a cada 30 segundos.

**Resultado esperado:** o online store responde em dezenas de milissegundos e o Athena lista cinco registros com `chamados_por_mes` e `nps`.

> **Cai na prova:** online store = última versão, baixa latência, inferência. Offline store = histórico no S3 (Glue + Athena), treino e análise. `record identifier` e `event time` são obrigatórios.

## Pontos de verificação
- Você sabe a ordem segura: limpar, dividir, aprender no treino, aplicar nos três
- O treino tem o alvo na 1ª coluna e sem cabeçalho
- O feature group tem online e offline store
- **Cai na prova:** Processing roda scripts de pré-processamento em containers gerenciados; Feature Store evita training-serving skew; ingestão via `PutRecord` (um registro), `ingest` do SDK (lote) ou streaming

## Limpeza
1. Execute as duas últimas células do notebook: `fg.delete()` apaga o feature group (e o online store) e `limpeza.py` apaga os dados do offline store e a tabela do Glue.
2. **Não apague** `dados/processado/`: os labs de treino usam.
3. **Pare o espaço** do JupyterLab no Studio e confira o inventário final do notebook.
