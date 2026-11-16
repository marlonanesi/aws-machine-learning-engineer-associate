#!/usr/bin/env python3
"""Lab 13.2: apaga a VPC do curso (endpoints, security group, subnet), a role mínima, a chave KMS (agenda a exclusão) e os arquivos do lab.

Rode no AWS CloudShell (usuário administrador):  python limpar_seguranca.py
"""
import time

import boto3
from botocore.exceptions import ClientError

regiao = boto3.session.Session().region_name or "us-east-2"
conta = boto3.client("sts").get_caller_identity()["Account"]
bucket = f"mla-c02-{conta}-{regiao}"
ec2 = boto3.client("ec2", region_name=regiao)
kms = boto3.client("kms", region_name=regiao)
iam = boto3.client("iam")


def tenta(descricao, fn):
    try:
        fn()
        print("ok:", descricao)
    except ClientError as e:
        print(f"aviso: {descricao}: {e.response['Error']['Code']}")


vpcs = ec2.describe_vpcs(Filters=[{"Name": "tag:Name", "Values": ["mla-vpc"]}])["Vpcs"]
for v in vpcs:
    vpc = v["VpcId"]
    eps = [e["VpcEndpointId"] for e in ec2.describe_vpc_endpoints(Filters=[{"Name": "vpc-id", "Values": [vpc]}])["VpcEndpoints"]]
    if eps:
        tenta(f"endpoints da VPC ({len(eps)})", lambda: ec2.delete_vpc_endpoints(VpcEndpointIds=eps))
        for _ in range(40):                                   # espera os endpoints sumirem (eles seguram as interfaces de rede)
            if not [e for e in ec2.describe_vpc_endpoints(Filters=[{"Name": "vpc-id", "Values": [vpc]}])["VpcEndpoints"] if e["State"] != "deleted"]:
                break
            time.sleep(10)
    for sg in ec2.describe_security_groups(Filters=[{"Name": "vpc-id", "Values": [vpc]}, {"Name": "group-name", "Values": ["mla-sg-sagemaker"]}])["SecurityGroups"]:
        tenta("security group", lambda sg=sg: ec2.delete_security_group(GroupId=sg["GroupId"]))
    for sub in ec2.describe_subnets(Filters=[{"Name": "vpc-id", "Values": [vpc]}])["Subnets"]:
        tenta("subnet", lambda sub=sub: ec2.delete_subnet(SubnetId=sub["SubnetId"]))
    tenta("VPC", lambda: ec2.delete_vpc(VpcId=vpc))
if not vpcs:
    print("VPC mla-vpc: já não existe")

try:
    for p in iam.list_role_policies(RoleName="AmazonSageMaker-MlaMinimo")["PolicyNames"]:
        iam.delete_role_policy(RoleName="AmazonSageMaker-MlaMinimo", PolicyName=p)
    iam.delete_role(RoleName="AmazonSageMaker-MlaMinimo")
    print("ok: role AmazonSageMaker-MlaMinimo")
except ClientError as e:
    print(f"aviso: role: {e.response['Error']['Code']}")

for a in kms.list_aliases()["Aliases"]:
    if a["AliasName"] == "alias/mla-ml":
        tenta("agendar exclusão da chave KMS (7 dias)", lambda a=a: kms.schedule_key_deletion(KeyId=a["TargetKeyId"], PendingWindowInDays=7))
        tenta("alias da chave", lambda: kms.delete_alias(AliasName="alias/mla-ml"))

s3 = boto3.resource("s3")
n = sum(1 for _ in s3.Bucket(bucket).objects.filter(Prefix="lab-13-02/"))
s3.Bucket(bucket).objects.filter(Prefix="lab-13-02/").delete()
print(f"{n} objetos apagados de s3://{bucket}/lab-13-02/")
print("\nConfira: EC2/VPC > Endpoints sem os endpoints do curso, e KMS com a chave em 'pending deletion'.")
