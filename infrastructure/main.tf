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

# HIGH RISK CHANGES - Multiple Production Resources

# Production RDS Database
resource "aws_db_instance" "production_db" {
  identifier     = "prod-main-db"
  engine         = "postgres"
  engine_version = "15.3"
  instance_class = "db.r5.2xlarge"
  allocated_storage = 500
  
  multi_az = true
  
  tags = {
    Environment = "production"
    Critical    = "true"
  }
}

# Redis Cache for Sessions
resource "aws_elasticache_cluster" "session_cache" {
  cluster_id           = "prod-session-cache"
  engine               = "redis"
  node_type            = "cache.r5.large"
  num_cache_nodes      = 2
  
  tags = {
    Environment = "production"
    Critical    = "true"
  }
}

# Security Group Changes
resource "aws_security_group" "production_api" {
  name        = "production-api-sg"
  description = "Production API security group"
  
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]  # Opening to world - RISKY!
  }
}
