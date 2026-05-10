# Smart City Edge AI & AIOps — AWS Infrastructure
# Designed for AWS Free Tier compatibility

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# ---- VPC ----
resource "aws_vpc" "smartcity" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name        = "smartcity-vpc"
    Environment = var.environment
    Project     = "smart-city-aiops"
  }
}

resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.smartcity.id
  cidr_block              = "10.0.1.0/24"
  availability_zone       = "${var.aws_region}a"
  map_public_ip_on_launch = true

  tags = { Name = "smartcity-public-subnet" }
}

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.smartcity.id
  tags   = { Name = "smartcity-igw" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.smartcity.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }
  tags = { Name = "smartcity-public-rt" }
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

# ---- Security Group ----
resource "aws_security_group" "edge_server" {
  name_prefix = "smartcity-edge-"
  vpc_id      = aws_vpc.smartcity.id

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.allowed_ssh_cidr]
    description = "SSH access"
  }

  ingress {
    from_port   = 3000
    to_port     = 3000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Grafana"
  }

  ingress {
    from_port   = 9090
    to_port     = 9090
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Prometheus"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "smartcity-edge-sg" }
}

# ---- EC2 Instance (Free Tier t2.micro) ----
resource "aws_instance" "edge_server" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = "t2.micro"
  subnet_id              = aws_subnet.public.id
  vpc_security_group_ids = [aws_security_group.edge_server.id]
  key_name               = var.key_pair_name

  user_data = file("${path.module}/user_data.sh")

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
  }

  tags = {
    Name        = "smartcity-edge-server"
    Environment = var.environment
    Role        = "edge-compute"
  }
}

data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-*-22.04-amd64-server-*"]
  }
}

# ---- ECR Repository ----
resource "aws_ecr_repository" "edge_service" {
  name                 = "smart-city-edge"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = { Project = "smart-city-aiops" }
}

# ---- CloudWatch Log Group ----
resource "aws_cloudwatch_log_group" "smartcity" {
  name              = "/smartcity/edge-services"
  retention_in_days = 90

  tags = { Project = "smart-city-aiops" }
}

# ---- Outputs ----
output "edge_server_public_ip" {
  value = aws_instance.edge_server.public_ip
}

output "ecr_repository_url" {
  value = aws_ecr_repository.edge_service.repository_url
}

output "vpc_id" {
  value = aws_vpc.smartcity.id
}
