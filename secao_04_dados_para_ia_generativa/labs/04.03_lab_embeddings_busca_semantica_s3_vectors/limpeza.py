#!/usr/bin/env python3
"""Lab 4.3: limpeza de emergência. Apaga os índices e o vector bucket do lab, se o notebook não chegou a apagar.

Roda no terminal do Studio ou no CloudShell:  python limpeza.py
"""
import boto3
from botocore.exceptions import ClientError

regiao = boto3.session.Session().region_name or "us-east-2"
conta = boto3.client("sts").get_caller_identity()["Account"]
bucket_v = f"mla-vetores-{conta}"
s3v = boto3.client("s3vectors", region_name=regiao)

try:
    indices = s3v.list_indexes(vectorBucketName=bucket_v)["indexes"]
except ClientError as e:
    raise SystemExit(f"Nada a apagar ({e.response['Error']['Code']}): o vector bucket {bucket_v} não existe.")

for i in indices:
    s3v.delete_index(vectorBucketName=bucket_v, indexName=i["indexName"])
    print("índice apagado:", i["indexName"])
s3v.delete_vector_bucket(vectorBucketName=bucket_v)
print("vector bucket apagado:", bucket_v)
