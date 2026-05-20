provider "aws" {
  region = "us-east-1"
  alias  = "primary"
}

provider "aws" {
  region = "eu-west-1"
  alias  = "secondary"
}

resource "aws_rds_global_cluster" "ai_bpo_global_db" {
  global_cluster_identifier = "ai-bpo-global-db"
  engine                    = "aurora-postgresql"
  engine_version            = "15.3"
  database_name             = "ai_bpo"
}

resource "aws_rds_cluster" "primary_cluster" {
  provider                  = aws.primary
  engine                    = aws_rds_global_cluster.ai_bpo_global_db.engine
  engine_version            = aws_rds_global_cluster.ai_bpo_global_db.engine_version
  cluster_identifier        = "ai-bpo-primary"
  global_cluster_identifier = aws_rds_global_cluster.ai_bpo_global_db.id
  master_username           = "admin"
  master_password           = "SUPER_SECRET_PASSWORD"
  skip_final_snapshot       = true
}

resource "aws_rds_cluster" "secondary_cluster" {
  provider                  = aws.secondary
  engine                    = aws_rds_global_cluster.ai_bpo_global_db.engine
  engine_version            = aws_rds_global_cluster.ai_bpo_global_db.engine_version
  cluster_identifier        = "ai-bpo-secondary"
  global_cluster_identifier = aws_rds_global_cluster.ai_bpo_global_db.id
  skip_final_snapshot       = true
  depends_on                = [aws_rds_cluster.primary_cluster]
}
