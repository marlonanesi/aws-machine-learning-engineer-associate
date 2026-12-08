# Convenções dos laboratórios

Regras comuns a todos os labs do curso. Valem para o roteiro do aluno, o guia do instrutor e os arquivos de apoio.

## Ambiente
- **Conta:** plano gratuito da AWS, com US$ 100 de crédito mais até US$ 100 por atividades. Sem cobrança quando os créditos acabam, mas a conta fecha.
- **Região:** `us-east-2` (US East, Ohio). É a região fixa de quem tem endereço no Brasil. Não usar outra e não usar recursos entre regiões.
- **Onde roda o código:** notebooks no **SageMaker AI Studio (JupyterLab)**. O terminal do JupyterLab e o AWS CloudShell (Bash) servem para os scripts `.sh`. Nada precisa ser instalado na máquina do aluno.
- **SDK:** `boto3` e SageMaker Python SDK na série 2.x (`pip install "sagemaker<3"`). O SDK 3 existe, mas o exame cobra conceitos e a série 2 é a mais documentada.
- **Primeira célula de todo notebook:** instala dependências fixadas e chama `mla.contexto(...)` (arquivo `_compartilhado/mla.py`), que devolve sessão, role, região, conta e bucket do curso.

## Nomes e tags
| Item | Padrão | Exemplo |
|---|---|---|
| Bucket único do curso | `mla-c02-<conta>-<região>` | `mla-c02-123456789012-us-east-2` |
| Prefixo por lab | `lab-NN-MM/` dentro do bucket | `lab-03-04/` |
| Recursos nomeados | `mla-<recurso>-<tema>` em kebab-case | `mla-churn-xgb`, `mla-fg-clientes` |
| Tag em tudo que aceitar tag | `curso=mla-c02` e `lab=NN-MM` | |
| Scripts de limpeza | `limpeza.py` (notebook ou terminal) ou `limpeza.sh` (CloudShell) | |

Nomes fixos e previsíveis: o roteiro, o código e o guia do instrutor precisam bater.

## Estrutura de cada lab
```
NN.MM_lab_slug/
├── roteiro.md        passo a passo do aluno (obrigatório)
├── lab.json          contrato do lab: objetivo, pré-requisitos, partes, arquivos, limpeza e nomes fixos (conferido por validar_lab.py)
├── NN_tema.ipynb     notebook do lab (quando houver código), o `.ipynb` do repositório é a versão oficial
└── arquivos de apoio JSON, YAML, SQL, scripts .py e .sh, nomeados pelo que fazem
```

## Estrutura do roteiro.md (modelo em `modelos/roteiro-modelo.md`)
1. Título: `# Lab NN.MM - <resultado em poucas palavras>`.
2. Bloco de custo e Free Tier no topo, com a estimativa e o aviso de limpeza.
3. Objetivo (1 ou 2 frases), pré-requisitos, serviços usados.
4. Partes numeradas (3 a 7), cada uma com o caminho no console em inglês e a tradução entre parênteses, e **Resultado esperado** depois de cada verificação.
5. Pontos de verificação e o que costuma cair na prova.
6. **Limpeza**, sempre a última parte, com a lista do que foi criado. Limpeza não é um lab à parte.

Regras de estilo: português do Brasil com acentuação, sem travessão longo (usar vírgula ou hífen), código em arquivos e não colado inteiro no roteiro, nomes de serviços e botões do console em inglês, como aparecem na tela.

## Regras de custo
1. Todo lab informa a estimativa de custo e o aluno confere em **Billing and Cost Management** depois.
2. Tipos de instância pequenos (`ml.t3.medium`, `ml.m5.large`, `ml.m5.xlarge`) e poucos minutos de uso.
3. Endpoints, domínios, MLflow, Knowledge Bases e índices vetoriais são **apagados no próprio lab**.
4. Antes de dormir ou parar de estudar: parar o espaço do Studio e conferir `inventario_recursos.py`.
5. Perto do limite de gasto a AWS bloqueia criar endpoints e jobs: o aluno deve acompanhar o crédito restante na página de Free Tier.

## Notebooks
- Fonte em `_orquestracao/nb_src/*.py` (formato percent, `# %%`), convertida com `python _orquestracao/build_nb.py`. Não editar o `.ipynb` à mão.
- Cada notebook tem uma célula final de **limpeza** e outra de **conferência** do que ficou ligado.
- Saídas vazias no repositório.

## Marca de rascunho
Enquanto um roteiro ou guia não foi executado numa conta nova, o topo traz `> **Status: RASCUNHO.** ...` e a lista de **Pontos a validar antes de gravar** fica com o instrutor. O Daniel troca por `Validado em AAAA-MM-DD` depois de executar. Esqueletos gerados da grade trazem `PRELIMINAR`.
