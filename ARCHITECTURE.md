# 🏗️ Architecture CloudWear Security Project

## 📋 Vue d'ensemble de l'architecture

```
                                    🌐 INTERNET
                                         │
                                         │
                              ┌──────────▼──────────┐
                              │                     │
                              │    AWS CloudFront   │
                              │   (CDN + HTTPS)     │
                              │                     │
                              └──────────┬──────────┘
                                         │
                              ┌──────────▼──────────┐
                              │                     │
                              │      AWS WAF        │
                              │  (Security Rules)   │
                              │                     │
                              └──────────┬──────────┘
                                         │
                              ┌──────────▼──────────┐
                              │                     │
                              │   S3 Bucket         │
                              │ (Static Website)    │
                              │   [PRIVATE]         │
                              └─────────────────────┘
```

## 🔒 Architecture Détaillée avec Composants de Sécurité

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                 🌐 CLIENT                                        │
└─────────────────────────┬───────────────────────────────────────────────────────┘
                          │ HTTPS Request
                          │
┌─────────────────────────▼───────────────────────────────────────────────────────┐
│                            AWS CLOUDFRONT                                        │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │                        🛡️  AWS WAF                                          ││
│  │  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐              ││
│  │  │ Common RuleSet  │ │  Rate Limiting  │ │ Known Bad IPs   │              ││
│  │  │   (OWASP)       │ │ (2000 req/5min) │ │   Protection    │              ││
│  │  └─────────────────┘ └─────────────────┘ └─────────────────┘              ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                      │                                           │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │                   📊 CloudFront Metrics                                     ││
│  │              (Requests, Errors, Cache Hit Rate)                             ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
└─────────────────────────┬───────────────────────────────────────────────────────┘
                          │ OAC (Origin Access Control)
                          │
┌─────────────────────────▼───────────────────────────────────────────────────────┐
│                              S3 BUCKET                                          │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │                     🔒 PRIVATE BUCKET                                       ││
│  │                                                                             ││
│  │  📁 index.html        📁 style.css        📁 assets/                       ││
│  │  ├── Main website     ├── Stylesheets     └── Images, icons, etc.          ││
│  │                                                                             ││
│  │  🔐 Server-Side Encryption (AES-256)                                       ││
│  │  📝 Versioning Enabled                                                     ││
│  │  🚫 Public Access Blocked                                                  ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────────────────┘
```

## 📊 Composants de Monitoring et Audit

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           🔍 MONITORING & AUDIT                                  │
│                                                                                 │
│  ┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐ │
│  │                     │    │                     │    │                     │ │
│  │    📊 CloudWatch    │    │   📋 CloudTrail     │    │   🚨 SNS Alerts    │ │
│  │                     │    │                     │    │                     │ │
│  │ • Metrics & Alarms  │    │ • API Call Logging  │    │ • Email/SMS Alerts │ │
│  │ • Custom Dashboards │    │ • S3 Events         │    │ • Alarm Actions     │ │
│  │ • Log Groups        │    │ • Compliance Audit  │    │ • Escalation        │ │
│  │                     │    │                     │    │                     │ │
│  └─────────────────────┘    └─────────────────────┘    └─────────────────────┘ │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────┐ │
│  │                            🚨 CLOUDWATCH ALARMS                             │ │
│  │                                                                             │ │
│  │  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────────────────┐   │ │
│  │  │ 4xx Errors      │ │ 5xx Errors      │ │ High Request Count          │   │ │
│  │  │ Threshold: 10%  │ │ Threshold: 5%   │ │ Threshold: 10,000 req/5min  │   │ │
│  │  └─────────────────┘ └─────────────────┘ └─────────────────────────────┘   │ │
│  └─────────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## 💻 Instance EC2 pour Tests de Sécurité

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          🖥️  EC2 SECURITY TEST INSTANCE                         │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────┐ │
│  │                           🛠️  PRE-INSTALLED TOOLS                           │ │
│  │                                                                             │ │
│  │  • curl & wget           • Apache Bench (ab)      • Python3 + pip          │ │
│  │  • AWS CLI v2            • Network tools (nmap)   • Stress testing tools   │ │
│  │  • htop & monitoring     • Security scanners      • Log analysis tools     │ │
│  │                                                                             │ │
│  └─────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────┐ │
│  │                        📋 AUTOMATED TEST SCRIPTS                            │ │
│  │                                                                             │ │
│  │  🔥 load_test.sh         - Simulate DDoS attacks                           │ │
│  │  🛡️  waf_test.sh          - Test WAF security rules                        │ │
│  │  📊 monitor.sh           - Real-time monitoring                            │ │
│  │  📋 generate_report.sh   - Security assessment report                      │ │
│  │                                                                             │ │
│  └─────────────────────────────────────────────────────────────────────────────┘ │
│                                    │                                           │
│                                    │ Test Traffic                              │
│                                    ▼                                           │
└────────────────────────────────────┼───────────────────────────────────────────┘
                                     │
                           ┌─────────▼─────────┐
                           │                   │
                           │   CloudFront      │
                           │   Distribution    │
                           │                   │
                           └───────────────────┘
```

## 🔐 Flux de Sécurité et Protection

```
1️⃣  CLIENT REQUEST
    │
    └─► 🌐 https://d1234567890.cloudfront.net/
    
2️⃣  CLOUDFRONT PROCESSING
    │
    ├─► 🛡️  WAF INSPECTION
    │   ├─► ✅ Common Attack Patterns (OWASP)
    │   ├─► ✅ Rate Limiting (2000 req/5min)
    │   ├─► ✅ Known Bad IPs
    │   └─► ⚡ SQL Injection, XSS, etc.
    │
    └─► 📊 LOGGING & METRICS
        ├─► CloudWatch Metrics
        ├─► CloudFront Access Logs
        └─► WAF Logs

3️⃣  ORIGIN ACCESS
    │
    └─► 🔒 S3 BUCKET (Private)
        ├─► OAC Authentication
        ├─► AES-256 Encryption
        └─► Versioning Enabled

4️⃣  MONITORING & ALERTING
    │
    ├─► 📊 CloudWatch Alarms
    │   ├─► High 4xx/5xx Errors
    │   ├─► Unusual Request Patterns
    │   └─► DDoS Attack Detection
    │
    └─► 📋 CloudTrail Audit
        ├─► API Call Logging
        ├─► Resource Changes
        └─► Compliance Tracking
```

## 🚀 Flux de Déploiement

```
DEVELOPER                    TERRAFORM                      AWS CLOUD
    │                           │                              │
    │ 1. terraform plan         │                              │
    ├──────────────────────────►│                              │
    │                           │ 2. Create Resources          │
    │                           ├─────────────────────────────►│
    │                           │                              │
    │ 3. terraform apply        │                              │
    ├──────────────────────────►│                              │
    │                           │ 4. Deploy Infrastructure    │
    │                           ├─────────────────────────────►│
    │                           │                              │
    │ 5. Upload website         │                              │
    ├──────────────────────────────────────────────────────────┤
    │   aws s3 sync website/    │                              │
    │                           │                              │
    │ 6. Test & Monitor         │                              │
    ├──────────────────────────────────────────────────────────┤
    │   SSH to EC2 instance     │                              │
    │   Run security tests      │                              │
```

## 📈 Métriques de Sécurité Surveillées

| Métrique | Seuil | Action | Description |
|----------|--------|--------|-------------|
| **4xx Errors** | > 10% | 🚨 Alarm | Erreurs client (403 Forbidden, 404 Not Found) |
| **5xx Errors** | > 5% | 🚨 Alarm | Erreurs serveur (500, 502, 503) |
| **Request Count** | > 10,000/5min | 🚨 Alarm | Détection d'attaques DDoS |
| **WAF Blocked** | N/A | 📊 Monitor | Requêtes bloquées par WAF |
| **Cache Hit Rate** | < 80% | 📊 Monitor | Efficacité du cache CloudFront |
| **Origin Response Time** | > 3s | 📊 Monitor | Performance du site |

## 🛡️ Matrice de Sécurité

| Menace | Protection | Niveau | Status |
|--------|------------|--------|--------|
| **DDoS** | CloudFront + WAF Rate Limiting | 🔴 High | ✅ Active |
| **SQL Injection** | WAF Common RuleSet | 🔴 High | ✅ Active |
| **XSS** | WAF Common RuleSet | 🔴 High | ✅ Active |
| **Direct S3 Access** | OAC + Private Bucket | 🔴 High | ✅ Active |
| **Data in Transit** | CloudFront HTTPS Redirect | 🟡 Medium | ✅ Active |
| **Data at Rest** | S3 Server-Side Encryption | 🟡 Medium | ✅ Active |
| **API Abuse** | WAF Rate Limiting | 🟡 Medium | ✅ Active |
| **Compliance** | CloudTrail Logging | 🟢 Low | ✅ Active |

---

*Cette architecture offre une protection multi-couches avec monitoring en temps réel et capacités de test de sécurité intégrées.*
