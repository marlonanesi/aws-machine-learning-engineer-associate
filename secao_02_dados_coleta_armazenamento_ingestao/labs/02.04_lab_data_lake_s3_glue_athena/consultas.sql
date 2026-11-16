-- Lab 2.4: consultas do Athena. O setup_dados.py gera consultas_prontas.sql com {{BUCKET}} já preenchido.
-- Execute uma de cada vez, no banco mla_conecta.

-- Consulta 1: olhar os dados do CSV
SELECT * FROM mla_conecta.raw_clientes LIMIT 10;

-- Consulta 2: variações de escrita em "plano" (sujeira nos dados)
SELECT plano, count(*) AS clientes, round(avg(churn), 3) AS taxa_churn
FROM mla_conecta.raw_clientes
GROUP BY plano
ORDER BY clientes DESC;

-- Consulta 3: duas colunas, mas o CSV é lido inteiro. Anote Data scanned e Run time.
SELECT canal_aquisicao, round(avg(valor_mensal), 2) AS valor_medio
FROM mla_conecta.raw_clientes
GROUP BY canal_aquisicao
ORDER BY valor_medio DESC;

-- Consulta 4: CTAS. Converte para Parquet (Snappy), normaliza "plano" e "uf" e particiona por uf.
-- A coluna de partição precisa ser a última do SELECT.
CREATE TABLE mla_conecta.clientes_parquet
WITH (
  format = 'PARQUET',
  parquet_compression = 'SNAPPY',
  external_location = 's3://{{BUCKET}}/lake/curated/clientes_parquet/',
  partitioned_by = ARRAY['uf']
) AS
SELECT
  cliente_id,
  tempo_contrato_meses,
  upper(replace(trim(plano), ' ', '')) AS plano,
  valor_mensal,
  chamados_suporte_90d,
  atrasos_pagamento_12m,
  uso_dados_gb_mes,
  nps,
  canal_aquisicao,
  faixa_etaria,
  tem_pacote_tv,
  churn,
  upper(uf) AS uf
FROM mla_conecta.raw_clientes;

-- Consulta 5: a mesma da 3, agora no Parquet. Compare Data scanned e Run time.
SELECT canal_aquisicao, round(avg(valor_mensal), 2) AS valor_medio
FROM mla_conecta.clientes_parquet
GROUP BY canal_aquisicao
ORDER BY valor_medio DESC;

-- Consulta 6: filtro na coluna de partição (partition pruning). Só a pasta uf=SP é lida.
SELECT count(*) AS clientes, round(avg(churn), 3) AS taxa_churn
FROM mla_conecta.clientes_parquet
WHERE uf = 'SP';

-- Consulta 7 (opcional): quais arquivos foram lidos
SELECT "$path" AS arquivo, count(*) AS linhas
FROM mla_conecta.clientes_parquet
WHERE uf = 'SP'
GROUP BY "$path";
