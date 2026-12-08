# Lab 2.4 - Data lake do zero: S3, Glue Crawler e Athena (do CSV ao Parquet)

> **Status: RASCUNHO.** Escrito a partir da documentação, ainda não executado numa conta nova. Nomes de telas do console podem variar um pouco.

> **Custos e Free Tier.** Custo estimado: **US$ 0,05 a 0,20**. O maior item é a execução do crawler do Glue (cobrada por tempo de execução). O Athena cobra por volume de dado lido (centavos para estes arquivos). **Execute a limpeza da última parte.**

## Objetivo
Montar um mini data lake com os dados da Conecta Fibra: arquivos no **S3**, catálogo com o **AWS Glue Crawler** e consultas no **Amazon Athena**, convertendo CSV para **Parquet particionado** e comparando o volume de dados lido.

## Pré-requisitos
- Lab 1.5 concluído: bucket `mla-c02-<conta>-us-east-2` com `dados/clientes_conecta.csv`
- Console na região **us-east-2 (Ohio)**
- Terminal do SageMaker AI Studio ou **AWS CloudShell** (para os scripts)

## Serviços usados
- Amazon S3
- AWS Glue (Data Catalog e Crawler)
- Amazon Athena

## Arquitetura
```
S3 lake/raw/clientes (CSV)  --Crawler-->  Glue Data Catalog (database mla_conecta)
                                                    |
                                    Athena (SQL) ---+--- CTAS --> S3 lake/curated/clientes_parquet (Parquet por uf)
```

## Parte 1 - Preparar os dados no S3
1. Abra o **AWS CloudShell** (ícone de terminal na barra superior do console) ou o terminal do Studio.
2. Entre na pasta deste lab. No Studio ela já está clonada. No CloudShell, clone o material (`git clone https://github.com/marlonanesi/aws-machine-learning-engineer-associate.git mla-c02`) e entre na pasta do lab. Execute: `python setup_dados.py`.
3. O script copia `dados/clientes_conecta.csv` para `lake/raw/clientes/` e imprime o **nome do seu bucket** e o arquivo `consultas_prontas.sql`, com o bucket já preenchido. Anote o nome do bucket.

**Resultado esperado:** no console do **S3**, a pasta `lake/raw/clientes/` contém `clientes_conecta.csv`.

> **Cai na prova:** o data lake no S3 separa as camadas, por exemplo **raw** (dado bruto) e **curated** (dado tratado, em formato colunar).

## Parte 2 - Catalogar com o Glue Crawler
1. Abra **AWS Glue**, **Databases** (Bancos de dados), **Add database** (Adicionar banco). Nome: `mla_conecta`.
2. Em **Crawlers**, clique em **Create crawler** (Criar crawler). Nome: `mla-crawler-clientes-raw`.
3. Fonte de dados: **S3**, caminho `s3://<seu-bucket>/lake/raw/clientes/`.
4. Função do IAM: **Create new IAM role** (Criar nova role). Sufixo: `mla`. O assistente gera uma role com acesso a esse caminho do S3.
5. Banco de destino: `mla_conecta`. **Table name prefix** (prefixo da tabela): `raw_`. Frequência: **On demand** (sob demanda).
6. Crie o crawler e clique em **Run crawler** (Executar).

**Resultado esperado:** o crawler termina com sucesso e cria a tabela `raw_clientes` em **Tables** (Tabelas). Abra a tabela e veja o **esquema**: tipos como `bigint`, `double` e `string`.

> **Cai na prova:** o **Glue Data Catalog** é o repositório de metadados (esquemas) usado por Athena, EMR, Redshift Spectrum e Glue. O **crawler** descobre o esquema e cria ou atualiza as tabelas.

## Parte 3 - Consultar o CSV no Athena
1. Abra o **Amazon Athena** e o **Query editor** (Editor de consultas). Em **Settings** (Configurações), defina o **Query result location** (local dos resultados) como `s3://<seu-bucket>/athena-resultados/`.
2. Escolha o banco `mla_conecta`.
3. Execute as consultas 1, 2 e 3 do arquivo `consultas_prontas.sql`.
4. Depois de cada consulta, abra **Query stats** (Estatísticas da consulta) e anote **Data scanned** (dados lidos) e **Run time** (tempo).

**Resultado esperado:** a consulta 2 mostra **variações de escrita** em `plano` (por exemplo `300MB`, `300mb` e ` 300 MB`). Isso é sujeira dos dados, que vamos tratar na conversão. A consulta 3 lê o arquivo CSV inteiro mesmo usando só duas colunas.

## Parte 4 - Converter para Parquet particionado (CTAS)
1. Execute a consulta 4 (**CREATE TABLE AS SELECT**, ou CTAS). Ela normaliza o texto de `plano`, grava em **Parquet** com compressão **Snappy** e **particiona por `uf`**.
2. No **S3**, abra `lake/curated/clientes_parquet/` e veja as pastas `uf=SP/`, `uf=RJ/` e as demais.
3. Execute a consulta 5 (a mesma da 3) agora sobre `clientes_parquet` e compare **Data scanned** e **Run time** com os da consulta 3.
4. Execute a consulta 6, que filtra `WHERE uf = 'SP'`, e veja que o Athena lê só a partição de SP (**partition pruning**).

**Resultado esperado:** a tabela Parquet lê bem menos bytes. Como os arquivos do laboratório são pequenos, a diferença é de KB e de milissegundos. Imagine o mesmo ganho em 200 GB de dados.

## Pontos de verificação
- O CSV foi lido inteiro; o Parquet leu só as colunas pedidas. Qual foi a redução percentual de **Data scanned**?
- Quantas partições foram criadas e por que `uf` foi uma boa chave (poucos valores, usada em filtros)?
- **Cai na prova:**
  - Athena cobra **por dado escaneado** (por TB). Parquet, compressão e partições reduzem o custo.
  - Particionar por coluna de **alta cardinalidade** gera partições demais e piora o desempenho.
  - **CTAS** é o jeito prático de converter formato dentro do Athena. **AWS Lake Formation** adiciona governança e permissões por cima do catálogo.

## Limpeza
1. No **CloudShell**, execute `bash limpeza.sh`. Ele apaga o crawler, o banco `mla_conecta` (com as tabelas), os prefixos `lake/` e `athena-resultados/` do bucket e a role do crawler.
2. Confira no console: **Glue** sem crawlers e sem tabelas, e o **S3** sem as pastas `lake/` e `athena-resultados/`.
3. **Mantenha** `dados/` no bucket: os próximos labs usam.
