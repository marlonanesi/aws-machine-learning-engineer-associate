#!/usr/bin/env python3
"""Lab 13.2: cria a chave KMS, a VPC privada com endpoints e a role de menor privilégio do SageMaker.

Rode no AWS CloudShell (usuário administrador), na pasta do lab:  python setup_seguranca.py
Resultado: arquivo s3://BUCKET/lab-13-02/seguranca.json com os IDs que o notebook usa.

ATENÇÃO: os endpoints de interface da VPC cobram por hora (5 endpoints, 1 subnet). Rode o lab em uma sessão só e
execute `python limpar_seguranca.py` no fim.
"""
import json
import time
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

AQUI = Path(__file__).resolve().parent
regiao = boto3.session.Session().region_name or "us-east-2"
conta = boto3.client("sts").get_caller_identity()["Account"]
bucket = f"mla-c02-{conta}-{regiao}"
ROLE = "AmazonSageMaker-MlaMinimo"          # o nome contém 'AmazonSageMaker' para a role do Studio poder usá-la (PassRole)
TAGS = [{"Key": "curso", "Value": "mla-c02"}, {"Key": "lab", "Value": "13-02"}]

kms = boto3.client("kms", region_name=regiao)
ec2 = boto3.client("ec2", region_name=regiao)
iam = boto3.client("iam")
s3 = boto3.client("s3", region_name=regiao)


def chave():
    for a in kms.list_aliases()["Aliases"]:
        if a["AliasName"] == "alias/mla-ml" and a.get("TargetKeyId"):
            arn = kms.describe_key(KeyId=a["TargetKeyId"])["KeyMetadata"]["Arn"]
            print("chave KMS já existe:", arn)
            return arn
    k = kms.create_key(Description="Chave do curso MLA-C02 (lab 13.2)", Tags=[{"TagKey": "curso", "TagValue": "mla-c02"}])["KeyMetadata"]
    kms.create_alias(AliasName="alias/mla-ml", TargetKeyId=k["KeyId"])
    kms.enable_key_rotation(KeyId=k["KeyId"])
    print("chave KMS criada (com rotação anual):", k["Arn"])
    return k["Arn"]


def rede():
    r = ec2.describe_vpcs(Filters=[{"Name": "tag:Name", "Values": ["mla-vpc"]}])["Vpcs"]
    if r:
        vpc = r[0]["VpcId"]
        print("VPC já existe:", vpc)
    else:
        vpc = ec2.create_vpc(CidrBlock="10.20.0.0/16", TagSpecifications=[{"ResourceType": "vpc", "Tags": TAGS + [{"Key": "Name", "Value": "mla-vpc"}]}])["Vpc"]["VpcId"]
        ec2.modify_vpc_attribute(VpcId=vpc, EnableDnsSupport={"Value": True})
        ec2.modify_vpc_attribute(VpcId=vpc, EnableDnsHostnames={"Value": True})
        print("VPC criada (sem internet gateway, sem NAT):", vpc)
    az = ec2.describe_availability_zones()["AvailabilityZones"][0]["ZoneName"]
    sub = ec2.describe_subnets(Filters=[{"Name": "vpc-id", "Values": [vpc]}])["Subnets"]
    if sub:
        subnet = sub[0]["SubnetId"]
    else:
        subnet = ec2.create_subnet(VpcId=vpc, CidrBlock="10.20.1.0/24", AvailabilityZone=az,
                                   TagSpecifications=[{"ResourceType": "subnet", "Tags": TAGS + [{"Key": "Name", "Value": "mla-subnet-privada"}]}])["Subnet"]["SubnetId"]
    sgs = ec2.describe_security_groups(Filters=[{"Name": "vpc-id", "Values": [vpc]}, {"Name": "group-name", "Values": ["mla-sg-sagemaker"]}])["SecurityGroups"]
    if sgs:
        sg = sgs[0]["GroupId"]
    else:
        sg = ec2.create_security_group(GroupName="mla-sg-sagemaker", Description="SageMaker do curso: so trafego interno", VpcId=vpc,
                                       TagSpecifications=[{"ResourceType": "security-group", "Tags": TAGS}])["GroupId"]
        ec2.authorize_security_group_ingress(GroupId=sg, IpPermissions=[{"IpProtocol": "-1", "UserIdGroupPairs": [{"GroupId": sg}]}])
    rt = ec2.describe_route_tables(Filters=[{"Name": "vpc-id", "Values": [vpc]}, {"Name": "association.main", "Values": ["true"]}])["RouteTables"][0]["RouteTableId"]

    existentes = {e["ServiceName"] for e in ec2.describe_vpc_endpoints(Filters=[{"Name": "vpc-id", "Values": [vpc]}])["VpcEndpoints"]}
    s3_nome = f"com.amazonaws.{regiao}.s3"
    if s3_nome not in existentes:
        ec2.create_vpc_endpoint(VpcId=vpc, ServiceName=s3_nome, VpcEndpointType="Gateway", RouteTableIds=[rt], TagSpecifications=[{"ResourceType": "vpc-endpoint", "Tags": TAGS}])
        print("endpoint de gateway do S3 criado (gratuito)")
    for servico in ("sagemaker.api", "ecr.api", "ecr.dkr", "logs", "sts"):
        nome = f"com.amazonaws.{regiao}.{servico}"
        if nome in existentes:
            continue
        ec2.create_vpc_endpoint(VpcId=vpc, ServiceName=nome, VpcEndpointType="Interface", SubnetIds=[subnet], SecurityGroupIds=[sg],
                                PrivateDnsEnabled=True, TagSpecifications=[{"ResourceType": "vpc-endpoint", "Tags": TAGS}])
        print("endpoint de interface criado:", servico)
    print("aguardando os endpoints ficarem disponíveis (alguns minutos)...")
    for _ in range(40):
        estados = {e["State"] for e in ec2.describe_vpc_endpoints(Filters=[{"Name": "vpc-id", "Values": [vpc]}])["VpcEndpoints"]}
        if estados <= {"available"}:
            break
        time.sleep(15)
    return vpc, subnet, sg


def role(kms_arn):
    politica = (AQUI / "politica-minima.json").read_text(encoding="utf-8")
    for k, v in {"{{BUCKET}}": bucket, "{{KMS_ARN}}": kms_arn, "{{REGIAO}}": regiao, "{{CONTA}}": conta}.items():
        politica = politica.replace(k, v)
    confianca = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "sagemaker.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
    try:
        arn = iam.create_role(RoleName=ROLE, AssumeRolePolicyDocument=json.dumps(confianca), Tags=TAGS)["Role"]["Arn"]
        print("role criada:", ROLE)
    except ClientError as e:
        if e.response["Error"]["Code"] != "EntityAlreadyExists":
            raise
        arn = iam.get_role(RoleName=ROLE)["Role"]["Arn"]
    iam.put_role_policy(RoleName=ROLE, PolicyName="menor-privilegio-lab-13-02", PolicyDocument=politica)
    time.sleep(12)
    return arn


def main():
    kms_arn = chave()
    vpc, subnet, sg = rede()
    role_arn = role(kms_arn)
    info = {"kms_arn": kms_arn, "vpc": vpc, "subnet": subnet, "security_group": sg, "role_minima": role_arn, "bucket": bucket}
    s3.put_object(Bucket=bucket, Key="lab-13-02/seguranca.json", Body=json.dumps(info, indent=2).encode("utf-8"))
    print("\nPronto. Configuração gravada em s3://%s/lab-13-02/seguranca.json" % bucket)
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
