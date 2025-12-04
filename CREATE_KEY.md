# 🔑 CRÉATION CLÉ EC2 REQUISE

## Action Immédiate Nécessaire

Avant de continuer avec `terraform apply`, vous devez créer la clé EC2 :

### 📋 **Étapes** :

1. **Aller dans AWS Console** → https://console.aws.amazon.com
2. **Services** → **EC2**  
3. **Key Pairs** (dans le menu gauche)
4. **Create Key Pair**
   - Name: `cloudwear-key`
   - Type: RSA
   - Format: .pem
5. **Create** et télécharger le fichier

### ⚡ **Commande Alternative (AWS CLI)** :
```powershell
aws ec2 create-key-pair --key-name cloudwear-key --query 'KeyMaterial' --output text > cloudwear-key.pem
```

### 🚀 **Après création de la clé** :
```powershell
# Appliquer l'infrastructure
terraform apply

# Attendre ~15 minutes pour déploiement CloudFront
# Puis uploader le site web
```

## ⚠️ **Important**
Sans cette clé, `terraform apply` va échouer !
