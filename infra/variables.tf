# =============================================================================
# CloudWear - Variables Simples
# =============================================================================

# Configuration de base
variable "environment" {
  description = "Environment (dev, prod)"
  type        = string
  default     = "dev"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

# Variables EC2
variable "ec2_key_name" {
  description = "Nom de la clé EC2 (doit exister dans AWS)"
  type        = string
  default     = "cloudwear-key"
}

variable "ec2_instance_type" {
  description = "Type d'instance EC2"
  type        = string
  default     = "t3.micro"
}

# Variables de sécurité (valeurs simples)
variable "waf_rate_limit" {
  description = "Limite WAF (requêtes par 5min)"
  type        = number
  default     = 2000
}

variable "log_retention_days" {
  description = "Rétention logs (jours)"
  type        = number
  default     = 14
}

variable "error_4xx_threshold" {
  description = "Seuil erreurs 4xx"
  type        = number
  default     = 10
}

variable "error_5xx_threshold" {
  description = "Seuil erreurs 5xx"
  type        = number
  default     = 5
}

variable "request_count_threshold" {
  description = "Seuil nombre requêtes"
  type        = number
  default     = 10000
}


