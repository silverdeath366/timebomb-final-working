# Sample Terraform configuration for Timebomb demo

terraform {
  required_version = ">= 1.0"
}

# Sample EC2 instance
resource "aws_instance" "web" {
  ami           = "ami-12345678"
  instance_type = "t2.micro"
  
  tags = {
    Name = "demo-web-server"
  }
}

# Sample S3 bucket
resource "aws_s3_bucket" "data" {
  bucket = "demo-data-bucket-12345"
  
  tags = {
    Name = "demo-data"
  }
}

# CRITICAL: Production Database Schema Changes
resource "aws_db_instance" "main_production" {
  identifier     = "main-production-db"
  engine         = "postgres"
  instance_class = "db.r5.8xlarge"
  
  # DANGEROUS: Changing these requires downtime
  allocated_storage     = 2000
  storage_encrypted     = true
  deletion_protection   = false  # RISKY!
  skip_final_snapshot   = true   # VERY RISKY!
  
  tags = {
    Environment = "production"
    Critical    = "true"
    CostCenter  = "high"
  }
}

# Changing VPC - affects ALL services
resource "aws_vpc" "main" {
  cidr_block = "10.0.0.0/16"
  
  tags = {
    Name = "production-vpc"
  }
}
