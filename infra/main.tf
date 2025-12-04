# =============================================================================
# CloudWear - Configuration Terraform SIMPLE
# Site web sécurisé avec AWS
# =============================================================================

# Configuration Terraform et Providers
terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.1"
    }
  }
}

# Provider AWS
provider "aws" {
  region = var.aws_region
}

# Variables locales
locals {
  project_name = "cloudwear"
}

# Suffixe aléatoire pour noms uniques
resource "random_string" "suffix" {
  length  = 8
  special = false
  upper   = false
}

# ========================================
# 1. S3 BUCKET pour le site web
# ========================================
resource "aws_s3_bucket" "website" {
  bucket = "${local.project_name}-site-${random_string.suffix.result}"
}

# Chiffrement du bucket
resource "aws_s3_bucket_server_side_encryption_configuration" "website" {
  bucket = aws_s3_bucket.website.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Blocage accès public
resource "aws_s3_bucket_public_access_block" "website" {
  bucket = aws_s3_bucket.website.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# ========================================
# 2. CloudFront Origin Access Control
# ========================================
resource "aws_cloudfront_origin_access_control" "website" {
  name                              = "${local.project_name}-oac"
  description                       = "OAC pour site CloudWear"
  origin_access_control_origin_type = "s3"
  signing_behavior                  = "always"
  signing_protocol                  = "sigv4"
}

# ========================================
# 3. WAF pour la sécurité
# ========================================
resource "aws_wafv2_web_acl" "main" {
  name  = "${local.project_name}-waf"
  scope = "CLOUDFRONT"

  default_action {
    allow {}
  }

  # Règle contre attaques communes
  rule {
    name     = "CommonAttacks"
    priority = 1

    override_action {
      none {}
    }

    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesCommonRuleSet"
        vendor_name = "AWS"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "CommonAttacks"
      sampled_requests_enabled   = true
    }
  }

  # Limite de requêtes (anti-DDoS)
  rule {
    name     = "RateLimit"
    priority = 2

    action {
      block {}
    }

    statement {
      rate_based_statement {
        limit              = var.waf_rate_limit
        aggregate_key_type = "IP"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "RateLimit"
      sampled_requests_enabled   = true
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "CloudWearWAF"
    sampled_requests_enabled   = true
  }
}

# ========================================
# 4. CloudFront Distribution
# ========================================
resource "aws_cloudfront_distribution" "website" {
  origin {
    domain_name              = aws_s3_bucket.website.bucket_regional_domain_name
    origin_id                = "S3-${aws_s3_bucket.website.bucket}"
    origin_access_control_id = aws_cloudfront_origin_access_control.website.id
  }

  enabled             = true
  default_root_object = "index.html"
  web_acl_id          = aws_wafv2_web_acl.main.arn

  # Configuration cache
  default_cache_behavior {
    allowed_methods        = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]
    cached_methods         = ["GET", "HEAD"]
    target_origin_id       = "S3-${aws_s3_bucket.website.bucket}"
    compress               = true
    viewer_protocol_policy = "redirect-to-https"

    forwarded_values {
      query_string = false
      cookies {
        forward = "none"
      }
    }

    min_ttl     = 0
    default_ttl = 3600
    max_ttl     = 86400
  }

  # Gestion erreurs
  custom_error_response {
    error_code         = 404
    response_code      = 200
    response_page_path = "/index.html"
  }

  # Restrictions géo (aucune)
  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  # Certificat SSL
  viewer_certificate {
    cloudfront_default_certificate = true
  }
}

# ========================================
# 5. Politique S3 pour CloudFront
# ========================================
resource "aws_s3_bucket_policy" "website" {
  bucket = aws_s3_bucket.website.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "cloudfront.amazonaws.com"
        }
        Action   = "s3:GetObject"
        Resource = "${aws_s3_bucket.website.arn}/*"
        Condition = {
          StringEquals = {
            "AWS:SourceArn" = aws_cloudfront_distribution.website.arn
          }
        }
      }
    ]
  })
}

# ========================================
# 6. CloudTrail pour audit
# ========================================
resource "aws_s3_bucket" "cloudtrail" {
  bucket = "${local.project_name}-trail-${random_string.suffix.result}"
}

resource "aws_s3_bucket_public_access_block" "cloudtrail" {
  bucket = aws_s3_bucket.cloudtrail.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_policy" "cloudtrail" {
  bucket = aws_s3_bucket.cloudtrail.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "cloudtrail.amazonaws.com"
        }
        Action   = "s3:PutObject"
        Resource = "${aws_s3_bucket.cloudtrail.arn}/*"
        Condition = {
          StringEquals = {
            "s3:x-amz-acl" = "bucket-owner-full-control"
          }
        }
      },
      {
        Effect = "Allow"
        Principal = {
          Service = "cloudtrail.amazonaws.com"
        }
        Action   = "s3:GetBucketAcl"
        Resource = aws_s3_bucket.cloudtrail.arn
      }
    ]
  })
}

resource "aws_cloudtrail" "main" {
  depends_on     = [aws_s3_bucket_policy.cloudtrail]
  name           = "${local.project_name}-trail"
  s3_bucket_name = aws_s3_bucket.cloudtrail.bucket
}

# ========================================
# 7. CloudWatch Logs
# ========================================
resource "aws_cloudwatch_log_group" "app" {
  name              = "/aws/cloudwear/logs"
  retention_in_days = var.log_retention_days
}

# ========================================
# 8. Alarmes CloudWatch
# ========================================
resource "aws_sns_topic" "alerts" {
  name = "${local.project_name}-alerts"
}

# Alarme erreurs 4xx
resource "aws_cloudwatch_metric_alarm" "errors_4xx" {
  alarm_name          = "${local.project_name}-errors-4xx"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "4xxErrorRate"
  namespace           = "AWS/CloudFront"
  period              = "300"
  statistic           = "Average"
  threshold           = var.error_4xx_threshold
  alarm_description   = "CloudFront 4xx errors"
  alarm_actions       = [aws_sns_topic.alerts.arn]

  dimensions = {
    DistributionId = aws_cloudfront_distribution.website.id
  }
}

# Alarme erreurs 5xx
resource "aws_cloudwatch_metric_alarm" "errors_5xx" {
  alarm_name          = "${local.project_name}-errors-5xx"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "5xxErrorRate"
  namespace           = "AWS/CloudFront"
  period              = "300"
  statistic           = "Average"
  threshold           = var.error_5xx_threshold
  alarm_description   = "CloudFront 5xx errors"
  alarm_actions       = [aws_sns_topic.alerts.arn]

  dimensions = {
    DistributionId = aws_cloudfront_distribution.website.id
  }
}

# ========================================
# 9. Instance EC2 pour tests
# ========================================
# VPC par défaut
data "aws_vpc" "default" {
  default = true
}

data "aws_subnets" "default" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default.id]
  }
}

# Security Group
resource "aws_security_group" "ec2" {
  name        = "${local.project_name}-ec2-sg"
  description = "Security group pour EC2 CloudWear"
  vpc_id      = data.aws_vpc.default.id

  # SSH
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Trafic sortant
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# AMI Ubuntu récente
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }
}

# Instance EC2
resource "aws_instance" "test" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = var.ec2_instance_type
  key_name               = var.ec2_key_name
  vpc_security_group_ids = [aws_security_group.ec2.id]
  subnet_id              = data.aws_subnets.default.ids[0]

  user_data = base64encode(<<-EOF
    #!/bin/bash
    apt update
    apt install -y curl wget htop
    
    # Script simple de test
    echo "#!/bin/bash" > /home/ubuntu/test_site.sh
    echo "echo 'Test du site CloudWear...'" >> /home/ubuntu/test_site.sh
    echo "curl -I https://${aws_cloudfront_distribution.website.domain_name}" >> /home/ubuntu/test_site.sh
    chmod +x /home/ubuntu/test_site.sh
    chown ubuntu:ubuntu /home/ubuntu/test_site.sh
    
    echo "Instance CloudWear prête !" > /var/log/user-data.log
  EOF
  )

  tags = {
    Name = "CloudWear-Test-Instance"
  }
}

# ========================================
# DATA SOURCES
# ========================================
data "aws_caller_identity" "current" {}
data "aws_region" "current" {}
