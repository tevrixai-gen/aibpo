resource "aws_db_instance" "postgres" {
  identifier        = "app-postgres"
  engine            = "postgres"
  instance_class    = "db.t3.medium"
  allocated_storage = 100
  username          = "postgres"
  password          = "postgres123"
  publicly_accessible = false
  skip_final_snapshot = true
}