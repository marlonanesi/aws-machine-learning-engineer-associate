# Lab 8.6 - Construindo um RAG com Knowledge Bases e S3 Vectors

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,05 a 0,30**. Embeddings, S3 Vectors e algumas chamadas ao modelo custam centavos. O que gera custo de verdade é esquecer a knowledge base e o vector store ligados. **Faça a limpeza da última parte.** (Evite o OpenSearch Serverless: ele tem custo mínimo mensal mesmo sem consultas.)

## Objetivo
Criar uma **knowledge base** do Amazon Bedrock com os manuais da Conecta Fibra usando o **Amazon S3 Vectors** como banco vetorial, consultar por código com **Retrieve** e **RetrieveAndGenerate** (com citações), medir a recuperação e testar o **ciclo de atualização**: documento muda, sincroniza, resposta muda.

## Pré-requisitos
- Labs 4.3 e 8.2 concluídos (política na role e acesso aos modelos)
- Espaço `mla-lab` do JupyterLab em execução e a pasta do curso aberta
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon Bedrock (Knowledge Bases, Titan Text Embeddings V2, um modelo de geração)
- Amazon S3 Vectors e Amazon S3

## Arquitetura
```
S3 (manuais .md) --ingestion job--> Knowledge Base (parsing, chunking, embeddings) --> S3 Vectors
Pergunta --Retrieve--> trechos + pontuação
Pergunta --RetrieveAndGenerate--> Nova Lite + trechos --> resposta com citações
```

## Parte 1 - Subir os documentos
1. Abra `08_rag_knowledge_base.ipynb` e execute as células de instalação, contexto e da **Parte 1**.

**Resultado esperado:** seis arquivos `.md` em `s3://mla-c02-<conta>-us-east-2/lab-08-06/docs/`.

## Parte 2 - Criar a knowledge base no console
1. Abra **Amazon Bedrock**, **Knowledge Bases** (Bases de conhecimento), **Create** (Criar), **Knowledge Base with vector store**.
2. Nome: `mla-kb-conecta`. Permissões do IAM: **Create and use a new service role** (criar uma nova role de serviço).
3. Fonte de dados: **Amazon S3**. Nome: `docs-conecta`. **S3 URI:** `s3://<seu-bucket>/lab-08-06/docs/`. Parsing: padrão. **Chunking strategy:** padrão (ou **Hierarchical**, para comparar depois).
4. **Embeddings model:** Titan Text Embeddings V2. **Vector database:** **Quick create a new vector store** e escolha **Amazon S3 Vectors**.
5. Crie a knowledge base. Depois, selecione a fonte de dados e clique em **Sync** (Sincronizar).
6. Quando o status for **Available** e a sincronização estiver completa, use **Test knowledge base** (Testar) no painel lateral, escolha um modelo da família **Nova** e pergunte: `Quanto custa o plano de 300 megas?`

**Resultado esperado:** a resposta no painel de teste com **citações** apontando para `planos_e_precos.md`.

> **Cai na prova:** a **Knowledge Base** é o RAG gerenciado: fontes de dados, parsing, chunking, embeddings e banco vetorial. O **ingestion job** (sincronização) lê as fontes e atualiza os vetores.

## Parte 3 - Retrieve: só a recuperação
1. Execute a célula que localiza a knowledge base e a fonte de dados pelo nome.
2. Execute a célula do `retrieve`.

**Resultado esperado:** uma tabela com **pontuação**, **documento** e o início do **trecho** dos resultados mais próximos, com `suporte_tecnico.md` no topo.

## Parte 4 - RetrieveAndGenerate: resposta com citações
1. Execute a célula que escolhe o modelo (Nova Lite, direto ou por perfil de inferência) e as perguntas.
2. Leia as três respostas e as fontes. A terceira pergunta, sobre um plano que **não existe**, mostra se o assistente se mantém fiel aos documentos.

**Resultado esperado:** respostas fundamentadas com as fontes. Para o plano inexistente, o modelo deve dizer que não encontrou a informação.

> **Cai na prova:** **Retrieve** devolve os trechos (controle total do prompt); **RetrieveAndGenerate** recupera e gera com citações. O RAG reduz **alucinações** ao ancorar a resposta em documentos.

## Parte 5 - Medir a recuperação
1. Execute a célula das 12 perguntas de teste: o documento esperado aparece entre os 3 primeiros resultados?

**Resultado esperado:** uma taxa de acerto (por exemplo 10 a 12 de 12). Se alguma pergunta falhar, discuta ajustes: tamanho do chunk, `numberOfResults`, filtros de metadado ou reranking.

## Parte 6 - O ciclo de atualização
1. Execute a célula que altera o preço do plano de 300 megas no documento, sobe de novo e pergunta **antes de sincronizar**.
2. Execute a célula do **ingestion job** e acompanhe o status até `COMPLETE`.
3. Pergunte de novo.

**Resultado esperado:** antes da sincronização, a resposta traz o preço antigo (R$ 99,90). Depois, o novo (R$ 109,90).

> **Cai na prova:** documento mudou e o assistente está desatualizado? **Sincronize a knowledge base**. A sincronização pode ser automatizada com EventBridge, agenda ou Step Functions.

## Pontos de verificação
- Knowledge base `mla-kb-conecta` sincronizada, com S3 Vectors
- Respostas com citações e recuperação medida
- Você viu o efeito do ingestion job
- **Cai na prova:** S3 Vectors (menor custo, 100 a 200 ms) x OpenSearch (busca híbrida) x pgvector; chunking padrão, hierárquico e semântico

## Limpeza
1. No **AWS CloudShell**, na pasta do lab, execute `python limpeza.py`. Ele apaga a knowledge base, a fonte de dados, o índice e o vector bucket do S3 Vectors, a role do serviço e os documentos do S3.
2. Confira no console: **Bedrock > Knowledge bases** sem `mla-kb-conecta`, **S3 > Vector buckets** vazio e **IAM > Roles** sem a role `AmazonBedrockExecutionRoleForKnowledgeBase_...` deste lab.
3. **Pare o espaço** do JupyterLab.
