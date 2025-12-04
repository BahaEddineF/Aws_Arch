# 📋 CloudWear Security Project - Instructions de Déploiement

## 🚀 Guide de Déploiement Rapide

### Étape 1: Préparation de l'environnement

```powershell
# Vérifier les prérequis
terraform --version
aws --version

# Naviguer vers le projet
cd "d:\STUDENT\AWSproject\AWs chadha\cloudwear-security-project"
```

### Étape 2: Configuration AWS Learner Lab

```powershell
# Démarrer AWS Learner Lab et récupérer les credentials
# Copier les credentials AWS depuis Learner Lab

# Configurer AWS CLI
aws configure
# Entrer:
# - AWS Access Key ID: [from Learner Lab]
# - AWS Secret Access Key: [from Learner Lab]
# - Default region: us-east-1
# - Default output format: json

# OU utiliser les variables d'environnement
$env:AWS_ACCESS_KEY_ID="YOUR_ACCESS_KEY"
$env:AWS_SECRET_ACCESS_KEY="YOUR_SECRET_KEY"
$env:AWS_SESSION_TOKEN="YOUR_SESSION_TOKEN"  # Si nécessaire
```

### Étape 3: Création de la Paire de Clés EC2

```powershell
# Créer une paire de clés via AWS CLI
aws ec2 create-key-pair --key-name cloudwear-key --query 'KeyMaterial' --output text > cloudwear-key.pem

# OU utiliser la console AWS:
# 1. Aller dans EC2 Console
# 2. Key Pairs > Create Key Pair
# 3. Nom: cloudwear-key
# 4. Type: RSA, Format: .pem
```

### Étape 4: Configuration Terraform

```powershell
# Copier le fichier de configuration
cd infra
Copy-Item terraform.tfvars.example terraform.tfvars

# Éditer terraform.tfvars avec vos paramètres
notepad terraform.tfvars
```

**Contenu minimal de terraform.tfvars:**
```hcl
environment = "dev"
aws_region = "us-east-1"
ec2_key_name = "cloudwear-key"  # Nom de votre paire de clés
```

### Étape 5: Déploiement Infrastructure

```powershell
# Initialisation Terraform
terraform init

# Validation de la configuration
terraform validate

# Aperçu des changements
terraform plan

# Déploiement (confirmer avec 'yes')
terraform apply
```

### Étape 6: Upload du Site Web

```powershell
# Récupérer le nom du bucket
$BUCKET_NAME = terraform output -raw s3_website_bucket_name

# Upload des fichiers
aws s3 sync ../website/ s3://$BUCKET_NAME/ --delete

# Invalider le cache CloudFront
$DISTRIBUTION_ID = terraform output -raw cloudfront_distribution_id
aws cloudfront create-invalidation --distribution-id $DISTRIBUTION_ID --paths "/*"
```

### Étape 7: Vérification

```powershell
# URL du site web
terraform output website_url

# Informations de connexion SSH
terraform output ssh_command

# Résumé du déploiement
terraform output deployment_summary
```

---

## 🛠️ Utilisation des Outils de Test

### Connexion à l'Instance EC2

```powershell
# Récupérer l'IP publique
$EC2_IP = terraform output -raw ec2_instance_public_ip

# Connexion SSH (ajuster le chemin vers votre clé)
ssh -i cloudwear-key.pem ubuntu@$EC2_IP
```

### Tests de Sécurité sur EC2

```bash
# Une fois connecté à l'instance EC2

# 1. Lire le guide d'utilisation
cat ~/README.txt

# 2. Test de connectivité de base
~/security-tests/monitor.sh

# 3. Simulation d'attaque DDoS (Ctrl+C pour arrêter le monitoring)
~/security-tests/load_test.sh

# 4. Test des règles WAF
~/security-tests/waf_test.sh

# 5. Génération de rapport complet
~/security-tests/generate_report.sh

# 6. Utilisation de l'outil Python avancé
python3 security_tester.py --url https://YOUR_CLOUDFRONT_DOMAIN --test all --verbose
```

---

## 📊 Monitoring et Surveillance

### Accès aux Dashboards AWS

```powershell
# URLs des dashboards (récupérer depuis Terraform)
terraform output monitoring_dashboards
```

### Vérification des Métriques

1. **Console CloudWatch**
   - Aller dans AWS Console > CloudWatch
   - Naviguer vers "Metrics" > "AWS/CloudFront"
   - Chercher votre Distribution ID

2. **Console WAF**
   - Aller dans AWS Console > WAF & Shield
   - Sélectionner votre Web ACL "cloudwear-waf"
   - Vérifier les métriques et logs

3. **Console CloudTrail**
   - Aller dans AWS Console > CloudTrail
   - Naviguer vers "Event history"
   - Filtrer par "cloudwear"

---

## 🚨 Tests et Validation

### Commandes de Test Rapide

```powershell
# Test depuis votre machine locale
# URL récupérée depuis terraform output
$WEBSITE_URL = terraform output -raw website_url

# Test de connectivité
Invoke-WebRequest -Uri $WEBSITE_URL -Method GET

# Test avec curl (si installé)
curl -I $WEBSITE_URL

# Test de performance simple
Measure-Command { Invoke-WebRequest -Uri $WEBSITE_URL }
```

### Simulation d'Attaques (Éducatives)

```bash
# Sur l'instance EC2 - Tests automatisés
cd ~/security-tests

# Test de charge léger
./load_test.sh

# Résultats attendus:
# - Requêtes normales: HTTP 200
# - Requêtes malveillantes: HTTP 403 (bloquées par WAF)
# - Rate limiting: HTTP 429 après seuil
```

---

## 🔧 Dépannage

### Problèmes Fréquents

#### 1. Erreur d'authentification AWS
```
Error: NoCredentialProviders
```
**Solution:**
```powershell
# Vérifier la configuration
aws sts get-caller-identity

# Reconfigurer si nécessaire
aws configure
```

#### 2. Timeout Terraform
```
Error: timeout while waiting for state to become 'available'
```
**Solution:**
```powershell
# Réessayer l'opération
terraform apply

# Ou forcer la recréation
terraform taint aws_cloudfront_distribution.website
terraform apply
```

#### 3. Instance EC2 inaccessible
```
Connection timeout
```
**Solution:**
```powershell
# Vérifier le Security Group
aws ec2 describe-security-groups --group-names cloudwear-*

# Vérifier l'état de l'instance
aws ec2 describe-instances --filters "Name=tag:Name,Values=*CloudWear*"
```

### Commandes de Debug

```powershell
# État des ressources Terraform
terraform state list

# Details d'une ressource
terraform state show aws_cloudfront_distribution.website

# Logs Terraform détaillés
$env:TF_LOG="DEBUG"
terraform apply
```

---

## 🧹 Nettoyage

### Suppression des Ressources

```powershell
# Destruction complète (ATTENTION: irréversible)
terraform destroy

# Confirmer avec 'yes' quand demandé

# Vérification manuelle des ressources restantes
aws s3 ls | Select-String "cloudwear"
aws cloudfront list-distributions --query 'DistributionList.Items[?Comment==`CloudWear`]'

# Nettoyage manuel si nécessaire
aws s3 rm s3://BUCKET_NAME --recursive
aws s3 rb s3://BUCKET_NAME
```

### Nettoyage des Fichiers Locaux

```powershell
# Supprimer les fichiers Terraform
Remove-Item .terraform -Recurse -Force
Remove-Item terraform.tfstate*
Remove-Item .terraform.lock.hcl

# Supprimer les clés (ATTENTION: sauvegarder si nécessaire)
Remove-Item cloudwear-key.pem
```

---

## 📞 Support et Resources

### Documentation AWS
- [AWS WAF Developer Guide](https://docs.aws.amazon.com/waf/)
- [CloudFront User Guide](https://docs.aws.amazon.com/cloudfront/)
- [CloudTrail User Guide](https://docs.aws.amazon.com/cloudtrail/)

### Terraform Resources
- [AWS Provider Documentation](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Terraform Best Practices](https://www.terraform.io/docs/cloud/guides/recommended-practices/index.html)

### Commandes d'Aide

```powershell
# Aide Terraform
terraform -help
terraform plan -help
terraform apply -help

# Aide AWS CLI
aws help
aws ec2 help
aws s3 help
```

---

**🎯 Succès du Déploiement**: Si toutes les étapes sont completées sans erreur, vous devriez avoir:

- ✅ Site web accessible via HTTPS CloudFront
- ✅ Protection WAF active avec règles de sécurité
- ✅ Instance EC2 accessible avec outils de test
- ✅ Monitoring CloudWatch configuré
- ✅ Audit trail CloudTrail actif

**Temps de déploiement estimé**: 15-20 minutes (sans compter la propagation CloudFront)
