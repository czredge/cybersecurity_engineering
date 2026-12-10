# ExampleVet booking app in the cloud (fictional): the deployment as the contractor first built it.
resource "aws_vpc" "main" {
  cidr_block = "10.50.0.0/16"
  tags       = { Name = "examplevet" }
}

resource "aws_security_group" "vetapp01" {
  name   = "vetapp01-sg"
  vpc_id = aws_vpc.main.id
  ingress {
    description = "https"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "ssh"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "redis, for debugging"
    from_port   = 6379
    to_port     = 6379
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_s3_bucket" "backups" {
  bucket = "examplevet-backups"
}

resource "aws_s3_bucket_policy" "backups_share" {
  bucket = aws_s3_bucket.backups.id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Sid = "letAccountantDownload", Effect = "Allow", Principal = "*", Action = "s3:GetObject", Resource = "${aws_s3_bucket.backups.arn}/*" }]
  })
}

resource "aws_s3_object" "export" {
  bucket  = aws_s3_bucket.backups.id
  key     = "exports/clients-2026-10.csv"
  content = "client,phone\nC2001,555-0101\nC2002,555-0102\n"
}

resource "aws_s3_bucket" "site" {
  bucket = "examplevet-site"
}

resource "aws_s3_bucket_policy" "site_public" {
  bucket = aws_s3_bucket.site.id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Sid = "publicWebsite", Effect = "Allow", Principal = "*", Action = "s3:GetObject", Resource = "${aws_s3_bucket.site.arn}/*" }]
  })
}

resource "aws_iam_user" "backup" {
  name = "vetapp01-backup"
}

resource "aws_iam_access_key" "backup" {
  user = aws_iam_user.backup.name
}

resource "aws_iam_user_policy" "backup" {
  name = "backup-access"
  user = aws_iam_user.backup.name
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "s3:*", Resource = "*" }]
  })
}
