# 🛡️ CloudWear Security Project - Livrable Complet

## 🎯 Vue d'ensemble du projet

Le **CloudWear Security Project** est un module de sécurité cloud complet basé sur AWS, conçu pour démontrer les meilleures pratiques de sécurité pour un site web e-commerce. Ce projet combine infrastructure-as-code (Terraform), monitoring avancé, et simulation de tests de sécurité.

---

## 🏗️ Architecture Déployée

### Services AWS Utilisés

| Service | Rôle | Configuration |
|---------|------|---------------|
| **S3** | Hébergement site statique | Bucket privé, chiffrement AES-256, versioning |
| **CloudFront** | CDN + Protection HTTPS | OAC, cache optimisé, compression |
| **WAF** | Protection applicative | Règles managées AWS, rate limiting |
| **CloudTrail** | Audit et conformité | Logging API calls, événements S3 |
| **CloudWatch** | Monitoring et alertes | Métriques, logs, alarmes automatiques |
| **EC2** | Tests de sécurité | Instance pré-configurée avec outils |

### Flux de Sécurité

```
Internet → CloudFront → WAF → S3 (Private)
    ↓
CloudWatch ← CloudTrail ← Tous les services
    ↓
SNS Alerts
```

---

## 🚀 Déploiement - Guide Étape par Étape

### Prérequis

1. **Compte AWS Learner Lab** actif
2. **Terraform** installé (version ≥ 1.0)
3. **AWS CLI** configuré
4. **Paire de clés EC2** créée dans AWS

### Étape 1: Préparation

```bash
# Cloner ou télécharger le projet
cd cloudwear-security-project

# Copier et configurer les variables
cp infra/terraform.tfvars.example infra/terraform.tfvars
```

### Étape 2: Configuration des Variables

Éditez `infra/terraform.tfvars`:

```hcl
# Configuration obligatoire
environment = "dev"
aws_region = "us-east-1"
ec2_key_name = "your-key-pair-name"  # ⚠️ IMPORTANT: Remplacez par votre clé

# Configuration optionnelle
waf_rate_limit = 2000
ec2_instance_type = "t3.micro"
```

### Étape 3: Déploiement Terraform

```bash
cd infra

# Initialisation
terraform init

# Validation
terraform validate

# Planification
terraform plan

# Déploiement
terraform apply
```

### Étape 4: Upload du Site Web

```bash
# Récupérer le nom du bucket depuis les outputs
BUCKET_NAME=$(terraform output -raw s3_website_bucket_name)

# Upload des fichiers du site
aws s3 sync ../website/ s3://$BUCKET_NAME/ --delete

# Invalider le cache CloudFront
DISTRIBUTION_ID=$(terraform output -raw cloudfront_distribution_id)
aws cloudfront create-invalidation --distribution-id $DISTRIBUTION_ID --paths "/*"
```

### Étape 5: Accès et Tests

```bash
# URL du site
terraform output website_url

# Connexion à l'instance EC2
terraform output ssh_command
```

---

## 🛡️ Composants de Sécurité Implémentés

### 1. Protection Réseau et Application

#### AWS WAF Configuration
- **Règles managées AWS** pour protection OWASP Top 10
- **Rate limiting**: 2000 requêtes/5min par IP
- **Protection contre** : SQL injection, XSS, attaques connues
- **Logging complet** des requêtes bloquées

#### CloudFront Security Headers
- **HTTPS forcé** sur tous les endpoints
- **Origin Access Control (OAC)** pour S3
- **Compression** et mise en cache optimisées
- **Geo-restrictions** configurables

### 2. Sécurité des Données

#### S3 Bucket Security
- **Accès privé uniquement** via CloudFront
- **Chiffrement server-side** AES-256
- **Versioning activé** pour récupération
- **Blocage accès public** complet

#### Encryption & Keys
- Chiffrement automatique S3
- Communications HTTPS/TLS 1.2+
- Gestion des clés AWS managed

### 3. Monitoring et Audit

#### CloudWatch Monitoring
```yaml
Métriques surveillées:
  - Nombre de requêtes (seuil: 10,000/5min)
  - Taux d'erreur 4xx (seuil: 10%)
  - Taux d'erreur 5xx (seuil: 5%)
  - Temps de réponse CloudFront
  - Requêtes bloquées par WAF

Logs collectés:
  - CloudFront access logs
  - WAF request logs
  - Application logs
  - CloudTrail audit logs
```

#### CloudTrail Audit
- **Enregistrement complet** des API calls
- **Détection d'anomalies** dans les accès
- **Compliance tracking** pour audit
- **Intégrité des logs** garantie

### 4. Alerting et Response

#### CloudWatch Alarms
- **Alertes automatiques** sur métriques critiques
- **Escalation SNS** par email/SMS
- **Tableaux de bord** temps réel
- **Actions automatisées** possibles

---

## 🔥 Simulation de Tests de Sécurité

### Instance EC2 Pré-configurée

L'instance EC2 inclut des outils de test automatisés:

#### Scripts Disponibles

```bash
# Tests de charge (DDoS simulation)
~/security-tests/load_test.sh

# Tests de sécurité WAF
~/security-tests/waf_test.sh

# Monitoring en temps réel
~/security-tests/monitor.sh

# Génération de rapports
~/security-tests/generate_report.sh
```

#### Outil Python Avancé

```bash
# Suite complète de tests
python3 security_tester.py --url https://your-domain.cloudfront.net --test all

# Test DDoS avec différentes intensités
python3 security_tester.py --url https://your-domain.cloudfront.net --test ddos --intensity high

# Tests WAF détaillés
python3 security_tester.py --url https://your-domain.cloudfront.net --test waf --verbose
```

### Résultats Attendus

| Test | Résultat Attendu | Métrique CloudWatch |
|------|------------------|---------------------|
| **Requête normale** | HTTP 200 | Requests++ |
| **SQL Injection** | HTTP 403 (WAF block) | BlockedRequests++ |
| **XSS Attack** | HTTP 403 (WAF block) | BlockedRequests++ |
| **Rate Limiting** | HTTP 429 | 4xxErrors++ |
| **DDoS Simulation** | Alarmes déclenchées | RequestCount++ |

---

## 📊 Monitoring et Dashboards

### Accès aux Métriques

```bash
# URLs des dashboards (via terraform outputs)
terraform output monitoring_dashboards
```

### Métriques Clés à Surveiller

1. **Performance**
   - Temps de réponse < 1s
   - Cache hit rate > 80%
   - Disponibilité > 99.9%

2. **Sécurité**
   - Requêtes bloquées WAF
   - Tentatives d'intrusion
   - Anomalies de trafic

3. **Coûts**
   - Bandwidth CloudFront
   - Requests WAF
   - Stockage S3

---

## 💰 Optimisation des Coûts

### Configuration Learner Lab

Le projet est optimisé pour AWS Learner Lab:

- **Instance EC2**: t3.micro (gratuite)
- **CloudFront**: PriceClass_100 (Edge locations limitées)
- **S3**: Minimal storage avec lifecycle rules
- **Logs**: Rétention 14 jours par défaut

### Nettoyage des Ressources

```bash
# Destruction complète de l'infrastructure
terraform destroy

# Vérification manuelle
aws s3 ls | grep cloudwear
aws cloudfront list-distributions
```

---

## 🚨 Exemples de Logs et Alertes

### Log WAF (Attaque Bloquée)

```json
{
  "timestamp": 1701512400000,
  "webaclId": "cloudwear-waf",
  "action": "BLOCK",
  "terminatingRuleId": "AWS-AWSManagedRulesCommonRuleSet",
  "httpRequest": {
    "clientIp": "203.0.113.12",
    "uri": "/",
    "args": "id=1' OR '1'='1",
    "httpMethod": "GET"
  }
}
```

### Alerte CloudWatch

```
🚨 [ALARM] CloudWear DDoS Detection - ALARM State

Alarm: cloudwear-high-request-count
Metric: Requests > 10,000 in 5 minutes
Current Value: 15,432 requests
Recommendation: Check WAF logs and consider rate limiting
```

### Log CloudTrail

```json
{
  "eventTime": "2024-12-02T10:30:00Z",
  "eventName": "GetObject",
  "sourceIPAddress": "CloudFront",
  "resources": [{
    "ARN": "arn:aws:s3:::cloudwear-website-abc123/index.html"
  }],
  "responseElements": null
}
```

---

## 🎓 Valeur Pédagogique

### Compétences Développées

1. **Infrastructure as Code**
   - Terraform best practices
   - Modularité et réutilisabilité
   - Gestion des variables et outputs

2. **Sécurité Cloud AWS**
   - WAF configuration avancée
   - S3 bucket security hardening
   - CloudFront security headers

3. **Monitoring et Observabilité**
   - CloudWatch metrics et alarms
   - Log aggregation et analysis
   - Dashboard création

4. **DevSecOps**
   - Security testing automation
   - Continuous monitoring
   - Incident response procedures

### Scenarios d'Apprentissage

1. **Réponse aux Incidents**
   - Simulation d'attaques
   - Analyse des logs
   - Mise en place de countermeasures

2. **Optimisation de Performance**
   - Cache tuning CloudFront
   - Compression et minification
   - Edge location optimization

3. **Compliance et Audit**
   - CloudTrail analysis
   - Security assessment reports
   - Risk management

---

## 🔧 Dépannage et FAQ

### Problèmes Courants

#### 1. Erreur de Clé EC2
```
Error: InvalidKeyPair.NotFound
```
**Solution**: Créer une paire de clés dans la console AWS et mettre à jour `ec2_key_name`

#### 2. Bucket S3 Déjà Existant
```
Error: BucketAlreadyExists
```
**Solution**: Le nom est généré aléatoirement. Réessayer ou changer la region.

#### 3. Limite de Taux WAF
```
HTTP 429 - Too Many Requests
```
**Solution**: Attendre 5 minutes ou augmenter `waf_rate_limit`

### Commandes de Debug

```bash
# Vérifier l'état Terraform
terraform show

# Logs CloudWatch
aws logs describe-log-groups --log-group-name-prefix cloudwear

# Status CloudFront
aws cloudfront get-distribution --id YOUR_DISTRIBUTION_ID

# Test de connectivité
curl -I https://your-domain.cloudfront.net
```

---

## 📝 Conclusion

Le **CloudWear Security Project** offre une démonstration complète d'architecture sécurisée sur AWS, combinant:

- ✅ **Infrastructure sécurisée** avec Terraform
- ✅ **Protection multi-couches** (WAF, CloudFront, S3)
- ✅ **Monitoring avancé** CloudWatch + CloudTrail
- ✅ **Tests de sécurité automatisés** 
- ✅ **Documentation complète** pour l'apprentissage

Ce projet constitue une base solide pour comprendre et implémenter la sécurité cloud AWS dans un contexte professionnel.

---

**⚠️ Rappel Important**: Ce projet est conçu uniquement à des fins éducatives. Toujours tester sur votre propre infrastructure et respecter les conditions d'utilisation AWS.
