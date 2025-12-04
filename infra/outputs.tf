# =============================================================================
# CloudWear - Outputs Simples
# =============================================================================

# URL du site web
output "website_url" {
  description = "URL du site CloudWear"
  value       = "https://${aws_cloudfront_distribution.website.domain_name}"
}

# Nom du bucket S3
output "s3_bucket_name" {
  description = "Nom du bucket S3"
  value       = aws_s3_bucket.website.bucket
}

# ID CloudFront
output "cloudfront_id" {
  description = "ID de la distribution CloudFront"
  value       = aws_cloudfront_distribution.website.id
}

# IP de l'instance EC2
output "ec2_public_ip" {
  description = "IP publique de l'instance EC2"
  value       = aws_instance.test.public_ip
}

# Commande SSH
output "ssh_command" {
  description = "Commande pour se connecter à l'instance EC2"
  value       = "ssh -i ${var.ec2_key_name}.pem ubuntu@${aws_instance.test.public_ip}"
}

# Résumé
output "summary" {
  description = "Résumé du déploiement"
  value = <<-EOT
    ========================================
    🚀 CloudWear déployé avec succès !
    ========================================
    
    🌐 Site web: https://${aws_cloudfront_distribution.website.domain_name}
    🪣 Bucket S3: ${aws_s3_bucket.website.bucket}
    ☁️ CloudFront: ${aws_cloudfront_distribution.website.id}
    🖥️ Instance EC2: ${aws_instance.test.public_ip}
    
    📝 Pour uploader le site:
    aws s3 sync ../website/ s3://${aws_s3_bucket.website.bucket}/
    
    🔧 Pour tester:
    ssh -i ${var.ec2_key_name}.pem ubuntu@${aws_instance.test.public_ip}
    ./test_site.sh
    
    ========================================
  EOT
}
