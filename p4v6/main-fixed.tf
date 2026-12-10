# ExampleVet booking app in the cloud (fictional): after the exposure review (P4-V6).
resource "aws_vpc" "main" {
  cidr_block = "10.50.0.0/16"
  tags       = { Name = "examplevet" }
}

resource "aws_security_group" "vetapp01" {
  name        = "vetapp01-sg"
  description = "booking app: https for clients, ssh from the admin bastion only"
  vpc_id      = aws_vpc.main.id
  ingress {
    description = "https for clients"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "ssh from the clinic admin bastion only (P4-V3)"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["203.0.113.10/32"]
  }
  egress {
    description = "https out: updates, offsite backup"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_s3_bucket" "backups" {
  bucket = "examplevet-backups"
}

# no bucket policy for "the accountant": share single files with short-lived presigned URLs instead
resource "aws_s3_bucket_public_access_block" "backups" {
  bucket                  = aws_s3_bucket.backups.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "backups" {
  bucket = aws_s3_bucket.backups.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "backups" {
  bucket = aws_s3_bucket.backups.id
  rule {
    apply_server_side_encryption_by_default { sse_algorithm = "AES256" }
  }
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
  #checkov:skip=CKV_AWS_70:public website assets by design; exception in exceptions.csv, review 2027-05-01
  bucket = aws_s3_bucket.site.id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Sid = "publicWebsite", Effect = "Allow", Principal = "*", Action = "s3:GetObject", Resource = "${aws_s3_bucket.site.arn}/*" }]
  })
}

# the server gets a role (short-lived credentials) that can only ADD backups, not read or delete them (P3-V3 R1)
resource "aws_iam_role" "vetapp01" {
  name = "vetapp01-role"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "ec2.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}

resource "aws_iam_role_policy" "backup_write_only" {
  name = "backup-write-only"
  role = aws_iam_role.vetapp01.id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "s3:PutObject", Resource = "${aws_s3_bucket.backups.arn}/backups/*" }]
  })
}

resource "aws_iam_instance_profile" "vetapp01" {
  name = "vetapp01-profile"
  role = aws_iam_role.vetapp01.name
}

# audit log: every API call, to a bucket of its own
resource "aws_s3_bucket" "audit" {
  bucket = "examplevet-audit-logs"
}

resource "aws_s3_bucket_public_access_block" "audit" {
  bucket                  = aws_s3_bucket.audit.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_policy" "audit" {
  bucket = aws_s3_bucket.audit.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "trailAclCheck", Effect = "Allow", Principal = { Service = "cloudtrail.amazonaws.com" }, Action = "s3:GetBucketAcl", Resource = aws_s3_bucket.audit.arn },
      { Sid = "trailWrite", Effect = "Allow", Principal = { Service = "cloudtrail.amazonaws.com" }, Action = "s3:PutObject", Resource = "${aws_s3_bucket.audit.arn}/AWSLogs/*" }
    ]
  })
}

resource "aws_cloudtrail" "audit" {
  name                          = "examplevet-audit"
  s3_bucket_name                = aws_s3_bucket.audit.id
  include_global_service_events = true
  is_multi_region_trail         = true
  enable_log_file_validation    = true
  enable_logging                = true
  depends_on                    = [aws_s3_bucket_policy.audit]
}
