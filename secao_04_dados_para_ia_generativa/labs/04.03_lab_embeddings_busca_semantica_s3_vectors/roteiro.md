# Lab 4.3 - Embeddings e busca semântica com Amazon Titan e S3 Vectors

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,01 a 0,10**. O Titan Text Embeddings V2 cobra por token (centavos para estes manuais) e o S3 Vectors cobra por armazenamento e consulta (frações de centavo). **Apague os índices e o vector bucket no fim.**

## Objetivo
Gerar embeddings dos manuais da Conecta Fibra com o **Amazon Titan Text Embeddings V2**, guardá-los num índice do **Amazon S3 Vectors**, buscar por significado (com e sem filtro de metadado) e comparar duas estratégias de chunking com perguntas reais.

## Pré-requisitos
- Lab 1.5 concluído (domínio do Studio e bucket do curso)
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon Bedrock (Titan Text Embeddings V2)
- Amazon S3 Vectors
- IAM (política da role de execução)

## Arquitetura
```
manuais (.md) --chunking--> trechos --Titan embeddings--> vetores de 512 posições
                                                              |
        pergunta --Titan--> vetor da pergunta --consulta--> S3 Vectors (índice, cosseno) --> trechos mais próximos
```

## Parte 1 - Conferir as permissões da role e o acesso ao modelo
1. Confirme que a role de execução do Studio tem a política `mla-ia-generativa`, anexada no lab 1.5. Se você pulou aquela parte, volte e anexe agora (a role não enxerga o Bedrock nem o S3 Vectors por padrão). Dica: no notebook, `print(ctx.role)` mostra a role.
2. Abra **Amazon Bedrock** e, se a tela pedir, habilite o acesso ao modelo **Titan Text Embeddings V2** (os modelos da Amazon costumam estar liberados por padrão).

> **Por que tão ampla?** Estamos em conta de estudo. Na seção de segurança, vamos trocar essa política por uma de **menor privilégio**.

**Resultado esperado:** a role tem a política e o Titan Text Embeddings V2 aparece como disponível no catálogo do Bedrock.

## Parte 2 - Abrir o notebook e gerar um embedding
1. Abra `04_embeddings_s3_vectors.ipynb` e execute as células de instalação e de contexto.
2. Execute a célula de **Parte 2**: chamamos o Titan com `dimensions=512` e `normalize=true`.

**Resultado esperado:** o notebook imprime `dimensões: 512` e os primeiros valores do vetor.

## Parte 3 - Significado parecido, vetores próximos
1. Execute a célula da **Parte 3**: a pergunta "Minha internet fica caindo de noite" é comparada com três frases.
2. Observe as similaridades de cosseno.

**Resultado esperado:** a frase "Oscilação intermitente no período noturno" tem a maior similaridade, **sem nenhuma palavra em comum** com a pergunta.

> **Cai na prova:** o embedding captura **significado**, e a busca por similaridade (cosseno, produto interno ou distância euclidiana) encontra textos próximos mesmo com palavras diferentes.

## Parte 4 - Preparar os trechos (chunking)
1. Execute a célula que carrega os 6 manuais e as duas funções de chunking.
2. Compare as quantidades: **tamanho fixo com sobreposição** (600 caracteres, 100 de sobreposição) e **por estrutura** (cada seção `##` vira um trecho).

**Resultado esperado:** cerca de 24 trechos de tamanho fixo e 34 trechos por seção. O chunking por seção gera mais trechos, porém menores e cada um com uma ideia completa e o título do documento.

## Parte 5 - Criar o vector bucket e os índices
1. Execute a célula que cria o **vector bucket** `mla-vetores-<conta>` e dois **índices**: `manuais-fixo` e `manuais-secoes` (dimensão 512, métrica **cosine**).
2. No console, abra **Amazon S3**, **Vector buckets** (Buckets de vetores) e veja os índices.

**Resultado esperado:** os dois índices aparecem no vector bucket.

## Parte 6 - Gerar e inserir os vetores
1. Execute a célula que gera um embedding por trecho e envia com `put_vectors`. Cada vetor leva **metadados**: documento, área e texto.

**Resultado esperado:** `manuais-fixo: N vetores inseridos` e `manuais-secoes: M vetores inseridos`.

## Parte 7 - Buscar por significado, com e sem filtro
1. Execute a busca "Minha internet fica caindo de noite" no índice por seção. Veja o documento e a distância de cada resultado (menor = mais perto).
2. Execute a segunda busca com **filtro** `area = juridico`: o S3 Vectors descarta os vetores fora da área antes de comparar.

**Resultado esperado:** o primeiro resultado da busca 1 vem de `suporte_tecnico.md`; o da busca 2 vem de `privacidade_e_lgpd.md`.

> **Cai na prova:** **metadados e filtros** restringem a busca (por produto, data, permissão) e são essenciais em RAG corporativo.

## Parte 8 - Qual chunking acerta mais?
1. Execute a avaliação: para cada uma das 12 perguntas de teste, o notebook verifica se o documento esperado está entre os 3 primeiros resultados.
2. Compare a **taxa de acerto no top 3** dos dois índices.

**Resultado esperado:** duas taxas de acerto (por exemplo 83% x 100%). Discuta por que o chunking por estrutura costuma preservar melhor o contexto neste conjunto de manuais.

## Pontos de verificação
- Você sabe explicar embedding, dimensão, similaridade do cosseno e filtro de metadado
- Você mediu o efeito do chunking com perguntas reais
- **Cai na prova:** S3 Vectors = menor custo e latência de 100 a 200 ms; OpenSearch = busca híbrida e baixa latência; pgvector = vetores ao lado de dados relacionais; chunking hierárquico e semântico existem no Bedrock Knowledge Bases

## Limpeza
1. Execute a célula final do notebook: ela apaga os dois índices e o vector bucket. Se esqueceu, rode `python limpeza.py` na pasta do lab.
2. Confira no console, em **S3**, **Vector buckets**, que não sobrou nada.
3. Mantenha a política `mla-ia-generativa` na role (os próximos labs de IA generativa usam).
4. **Pare o espaço** do JupyterLab.
