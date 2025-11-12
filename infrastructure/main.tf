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

# Adding a new database (this will trigger Timebomb!)
resource "aws_db_instance" "demo" {
  identifier     = "demo-db"
  engine         = "postgres"
  engine_version = "15.3"
  instance_class = "db.t3.micro"
  
  tags = {
    Name = "demo-database"
  }
}
