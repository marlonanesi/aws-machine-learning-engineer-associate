# Lab 13.4 - Clarify: viés e explicabilidade com SHAP

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,15 a 0,50**. São três jobs de Processing em `ml.m5.xlarge` e, no pós-treino e no SHAP, um endpoint temporário que o próprio Clarify cria e apaga. Se o notebook for interrompido, **rode o `limpeza.py`** para não deixar endpoint ligado.

## Objetivo
Usar o **SageMaker Clarify** para medir o **viés nos dados** (pré-treino), o **viés do modelo** (pós-treino) para o grupo de clientes com 60 anos ou mais e **explicar o modelo com SHAP**.

## Pré-requisitos
- Labs 3.5 e 6.2 concluídos (dados processados, `colunas.json` e modelo XGBoost)
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon SageMaker AI (Clarify, Processing, Model)
- Amazon S3

## Parte 1 - O dataset
1. Abra `13_clarify.ipynb`, execute as células de instalação e de contexto.
2. Execute a célula da **Parte 1**: cria um CSV com cabeçalho (o rótulo `churn` na primeira coluna) com 3.000 linhas, e mostra a taxa de churn por grupo (`idade_60_mais`).

**Resultado esperado:** churn em torno de 10% a 12% nos demais grupos e em torno de 16% no grupo 60+ (a diferença que vimos na aula de viés).

## Parte 2 - Configurar o Clarify
1. Leia a célula da **Parte 2**: o `DataConfig` (dados, saída, rótulo, cabeçalhos) e o `BiasConfig`: **rótulo positivo** `churn = 1` e **faceta** `idade_60_mais = 1`.

**Resultado esperado:** você entende que a **faceta** é o grupo sensível que vamos comparar com os demais.

> **Cai na prova:** **faceta** (ou atributo sensível) é a característica cujos grupos queremos comparar. O Clarify mede viés **nos dados** e **no modelo**.

## Parte 3 - Viés pré-treino
1. Execute a célula do job `run_pre_training_bias` (alguns minutos) e depois a leitura do `analysis.json`.
2. Leia a tabela: **CI** (desequilíbrio de classes: o grupo 60+ tem poucos exemplos), **DPL** (diferença de proporção do rótulo positivo), **KL** e **JS** (divergência entre as distribuições de rótulos).

**Resultado esperado:** CI com valor alto (grupo menor), DPL positivo (churn mais frequente no grupo 60+). No S3, em `relatorios/pre/`, há um relatório HTML/PDF para abrir.

## Parte 4 - Viés pós-treino
1. Execute a célula que cria o **Model** do SageMaker a partir do XGBoost do lab 6.2 e a configuração do modelo.
2. Execute `run_post_training_bias` (alguns minutos, com um endpoint temporário) e leia as métricas: **DPPL** (diferença nas proporções de previsões positivas), **DI** (impacto desigual) e outras.

**Resultado esperado:** o grupo 60+ recebe mais previsões de churn. Discuta: o modelo **reproduz ou amplifica** o padrão dos dados? O que fazer (rebalancear, retirar a feature, ajustar o limiar, documentar no Model Card)?

> **Cai na prova:** **viés pré-treino** usa só os dados (CI, DPL). **Viés pós-treino** usa as previsões do modelo (DPPL, DI). Os dois ajudam a decidir ações.

## Parte 5 - Explicabilidade com SHAP
1. Leia a célula do **SHAPConfig**: **linha de base** (cliente típico, com a mediana de cada feature), número de amostras e agregação.
2. Execute `run_explainability` e, em seguida, o gráfico de **importância global** (média do valor absoluto do SHAP).

**Resultado esperado:** as features mais importantes (por exemplo chamados de suporte, atrasos de pagamento e NPS) e a posição de `idade_60_mais`. No S3, em `relatorios/shap/`, há também o SHAP local por cliente.

> **Cai na prova:** **SHAP** explica **quanto cada feature contribuiu** para a previsão, no geral (importância global) e em cada previsão (local). Para **explicar a decisão a um regulador**, use Clarify com SHAP.

## Pontos de verificação
- Três jobs do Clarify concluídos e os relatórios no S3
- Você sabe ler CI, DPL, DPPL e DI e a importância global do SHAP
- **Cai na prova:** Clarify (viés pré e pós, SHAP), monitoramento de bias drift e feature attribution drift, Model Cards

## Limpeza
1. A última célula apaga o **Model** criado. O Clarify apaga sozinho o endpoint temporário. Se o notebook foi interrompido, execute `python limpeza.py`.
2. Os relatórios do S3 podem ficar (custam centavos).
3. **Pare o espaço** do JupyterLab.
