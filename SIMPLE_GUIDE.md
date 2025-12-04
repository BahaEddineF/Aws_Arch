# 🚀 CloudWear - Guide de Test SIMPLE

## Étapes de déploiement

### 1. Créer la clé EC2
```powershell
# Dans la console AWS, créer une paire de clés nommée "cloudwear-key"
# OU via CLI:
aws ec2 create-key-pair --key-name cloudwear-key --query 'KeyMaterial' --output text > cloudwear-key.pem
```

### 2. Déployer l'infrastructure
```powershell
cd infra

# Initialiser Terraform
terraform init

# Voir le plan
terraform plan

# Déployer (confirmer avec 'yes')
terraform apply
```

### 3. Upload du site web
```powershell
# Récupérer le nom du bucket
$BUCKET = terraform output -raw s3_bucket_name

# Upload des fichiers
cd ..
aws s3 sync website/ s3://$BUCKET/

# Invalider le cache
$DISTRIBUTION = terraform output -raw cloudfront_id  
aws cloudfront create-invalidation --distribution-id $DISTRIBUTION --paths "/*"
```

### 4. Tester le site
```powershell
# Récupérer l'URL
terraform output website_url

# Tester dans le navigateur ou:
$URL = terraform output -raw website_url
Invoke-WebRequest $URL
```

### 5. Se connecter à l'EC2 pour tests
```powershell
# Récupérer la commande SSH
terraform output ssh_command

# Exemple de connexion:
ssh -i cloudwear-key.pem ubuntu@XX.XX.XX.XX

# Une fois connecté, tester le site:
./test_site.sh
```

## 🧹 Pour supprimer tout
```powershell
terraform destroy
```

## 📊 Services créés
- ✅ **S3 Bucket** (site web sécurisé)
- ✅ **CloudFront** (CDN + HTTPS)  
- ✅ **WAF** (protection contre attaques)
- ✅ **CloudTrail** (audit)
- ✅ **CloudWatch** (monitoring)
- ✅ **EC2** (instance de test)

## 🔧 Architecture Simple
```
Internet → CloudFront + WAF → S3 (privé)
                ↓
        CloudWatch + CloudTrail
                ↓  
          EC2 (pour tests)
```

**Temps de déploiement**: ~10-15 minutes
