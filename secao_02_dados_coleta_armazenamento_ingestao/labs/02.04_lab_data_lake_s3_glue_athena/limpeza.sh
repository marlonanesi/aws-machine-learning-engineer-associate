#!/usr/bin/env bash
# Lab 2.4: apaga o que o lab criou. Rode no AWS CloudShell:  bash limpeza.sh
# Mantém s3://BUCKET/dados/ (usado pelos próximos labs).
set -u
REGIAO=${AWS_REGION:-us-east-2}
CONTA=$(aws sts get-caller-identity --query Account --output text)
BUCKET="mla-c02-${CONTA}-${REGIAO}"
echo "Bucket: ${BUCKET}"

echo "Apagando o crawler..."
aws glue delete-crawler --name mla-crawler-clientes-raw 2>/dev/null || echo "  (crawler já não existe)"

echo "Apagando o banco mla_conecta (e todas as tabelas dele)..."
aws glue delete-database --name mla_conecta 2>/dev/null || echo "  (banco já não existe)"

echo "Apagando os dados do data lake e os resultados do Athena..."
aws s3 rm "s3://${BUCKET}/lake/" --recursive
aws s3 rm "s3://${BUCKET}/athena-resultados/" --recursive

echo "Apagando a role do crawler..."
for ROLE in $(aws iam list-roles --query "Roles[?starts_with(RoleName, 'AWSGlueServiceRole-mla')].RoleName" --output text); do
  for P in $(aws iam list-attached-role-policies --role-name "$ROLE" --query "AttachedPolicies[].PolicyArn" --output text); do
    aws iam detach-role-policy --role-name "$ROLE" --policy-arn "$P"
  done
  for P in $(aws iam list-role-policies --role-name "$ROLE" --query "PolicyNames[]" --output text); do
    aws iam delete-role-policy --role-name "$ROLE" --policy-name "$P"
  done
  aws iam delete-role --role-name "$ROLE" && echo "  role $ROLE apagada"
done

echo "Pronto. Confira o Glue e o S3 no console."
