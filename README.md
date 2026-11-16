# 🤖 AWS Certified Machine Learning Engineer Associate (MLA-C02)

Material prático do curso em **português brasileiro** preparatório para a certificação **AWS Certified Machine Learning Engineer - Associate (MLA-C02)**, a versão em vigor desde 29/09/2026. Teoria curta e focada no que cai na prova, e **23 laboratórios** que rodam inteiros no **plano gratuito da AWS**.

🎓 **Curso completo (vídeo-aulas e laboratórios)**
- 🔗 Udemy: `<disponibilizado em breve>`
- 🌐 CloudForAll: `<disponibilizado em breve>`

> **💡 Sobre os laboratórios**
> Os roteiros (`roteiro.md`) são o passo a passo de cada lab, com o custo estimado no topo e a **limpeza** na última parte. Os notebooks rodam no **SageMaker AI Studio (JupyterLab)** e os scripts de limpeza no terminal do Studio ou no **AWS CloudShell**. Nada precisa ser instalado no seu computador.
> Sem experiência prévia em ML? Tudo bem: cada lab explica o que está fazendo e por quê. 🤖

---

## 🏢 O cenário do curso: Conecta Fibra

Um provedor de internet fictício, com duas frentes que se encontram no projeto final:

- 📉 **ML clássico:** prever quais clientes vão cancelar (churn), do dado bruto ao modelo em produção, com pipeline, deploy seguro e monitoramento.
- 💬 **IA generativa:** um assistente de atendimento que responde com os manuais da empresa (RAG), consulta a fatura e chama o modelo de churn (agente), protegido por Guardrails.

Os dados são **sintéticos** (gerados por `_compartilhado/dados/gerar_clientes.py`): sem dados reais.

---

## 💸 Plano gratuito da AWS

Os laboratórios foram desenhados para o **plano gratuito**: US$ 100 de crédito no cadastro e até US$ 100 adicionais ao concluir atividades, sem cobrança quando os créditos acabam (a conta é encerrada, e há um prazo para fazer upgrade).

- 🌎 **Região única: `us-east-2` (Ohio)**, a região do plano gratuito para quem tem endereço no Brasil.
- 💰 Cada lab traz a **estimativa de custo** e termina com a **limpeza** dos recursos. Não pule: é o que mantém o seu crédito.
- 🧹 No fim do curso, o lab de limpeza total e o inventário de recursos conferem que nada ficou ligado.
- 📌 O que o plano gratuito não oferece (por exemplo Kinesis, EMR, Textract, Macie, Inspector) é cobrido na **teoria**.

---

## 📁 Organização do Repositório

```
secao_NN_nome_do_tema/
├── README.md                  # 📖 Visão da seção e lista de aulas
└── NN.MM_lab_nome_do_lab/     # 🧪 Um laboratório
    ├── roteiro.md             # 📋 Passo a passo do lab
    ├── lab.json               # 🧾 Contrato do lab: objetivo, pré-requisitos, partes e nomes de recursos
    ├── *.ipynb                # 📓 Notebook (SageMaker AI Studio)
    └── *.py / *.json / *.yml  # 💻 Scripts, dados e configurações de apoio
_compartilhado/                # 🧰 Dados do cenário, base de conhecimento do RAG, política IAM, utilitários
```

> **Exemplo — Seção 8: Amazon Bedrock**
>
> ```
> secao_08_bedrock_fms_customizacao_rag_avaliacao/
> ├── 08.02_lab_primeiros_passos_no_bedrock/
> ├── 08.06_lab_rag_com_knowledge_bases/
> │   ├── roteiro.md
> │   ├── lab.json
> │   ├── 08_rag_knowledge_base.ipynb
> │   └── limpeza.py
> └── 08.08_lab_avaliando_com_bedrock_evaluations/
> ```

---

## 🗺️ Visão Geral das Seções

| Seção | Tema | Aulas | Labs |
|:-----:|------|:-----:|:----:|
| 1  | 👋 Boas-vindas, exame e ambiente | 3 | 2 |
| 2  | 🗄️ Dados para ML: coleta, armazenamento e ingestão | 3 | 1 |
| 3  | 🧪 Dados para ML: transformação, features e qualidade | 6 | 1 |
| 4  | 📚 Dados para IA generativa: embeddings, RAG e ajuste de FMs | 3 | 1 |
| 5  | 🧭 Escolhendo a abordagem: algoritmos, serviços de IA e FMs | 3 | 1 |
| 6  | 🏋️ Treinando e otimizando modelos no SageMaker AI | 3 | 2 |
| 7  | 📏 Avaliando modelos e gerenciando experimentos | 2 | 1 |
| 8  | 💎 Amazon Bedrock: FMs, customização, RAG e avaliação | 5 | 3 |
| 9  | 🚀 Deploy e inferência | 4 | 1 |
| 10 | 🔁 MLOps: orquestração e CI/CD | 3 | 2 |
| 11 | 🤖 Agentes de IA com Bedrock e AgentCore | 2 | 1 |
| 12 | 📊 Monitoramento, observabilidade e custos | 3 | 2 |
| 13 | 🔒 Segurança e IA responsável | 2 | 3 |
| 14 | 🏁 Projeto final: MLOps e IA generativa de ponta a ponta | 1 | 2 |
| 15 | 🎯 Preparação para o exame | 3 | - |

---

## 🎓 Domínios do Exame MLA-C02

| Domínio | Peso |
|---------|:----:|
| 🗄️ Preparação de dados para ML e IA | 28% |
| 🧠 Desenvolvimento de modelos de ML e de foundation models | 24% |
| 🚀 Deploy e orquestração de workflows de ML e IA | 24% |
| 🛡️ Operação, monitoramento e segurança de soluções de ML e IA | 24% |

---

## 🚀 Como Usar

1. Faça os laboratórios **na ordem** das seções: cada roteiro lista os pré-requisitos.
2. Siga o `roteiro.md` e confira o **Resultado esperado** de cada parte.
3. Termine sempre pela **Limpeza** do roteiro.
4. Quer conferir a sua conta antes de um lab? Rode `python _compartilhado/preflight.py 8.6` (troque pelo número do lab) no terminal do Studio ou no CloudShell.
5. Ao final, rode `python _compartilhado/inventario_recursos.py`: a lista **Pode estar COBRANDO** deve estar vazia.

---

## 🧠 Contribuições

Sugestões, correções e melhorias são muito bem-vindas! ✨
Quer ajustar um laboratório? Veja o [CONTRIBUINDO.md](CONTRIBUINDO.md): como mexer sem quebrar os labs seguintes.

---

## 📢 Observações Importantes

- Nomes de API, IDs de modelo e preços da AWS mudam. Se algo divergir do que você vê na tela, siga a documentação atual da AWS e abra uma issue.
- Os laboratórios ainda estão em fase de validação em conta nova e podem receber ajustes.

---

**Bons estudos e sucesso na sua certificação AWS!** ☁️🚀
<br>
[Marlon Brehmer Anesi](https://www.linkedin.com/in/marlon-anesi/)
<br>
[Daniel Melo](https://www.linkedin.com/in/danielaugustormelo/)