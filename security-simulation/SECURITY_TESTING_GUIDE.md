# 🚨 CloudWear Security Testing Guide

## ⚠️ Avertissement Important

**Ce guide est uniquement à des fins éducatives et de test sur votre propre infrastructure AWS. N'utilisez jamais ces techniques contre des systèmes non autorisés.**

## 🎯 Objectifs des Tests de Sécurité

1. **Validation du WAF** - Vérifier que les règles de sécurité fonctionnent
2. **Test de Rate Limiting** - Confirmer la protection anti-DDoS
3. **Monitoring** - Valider les alarmes CloudWatch
4. **Audit Trail** - Vérifier l'enregistrement des événements

---

## 🔥 1. Simulation d'Attaque DDoS

### Script de Test de Charge Simple

```bash
#!/bin/bash
# Script: load_test.sh (déjà installé sur l'instance EC2)

TARGET_URL="your-cloudfront-domain.cloudfront.net"
REQUESTS_COUNT=100
CONCURRENT_USERS=10

echo "🚀 Starting DDoS simulation..."
echo "Target: https://$TARGET_URL"
echo "Requests per thread: $REQUESTS_COUNT"
echo "Concurrent threads: $CONCURRENT_USERS"

for i in $(seq 1 $CONCURRENT_USERS); do
    {
        for j in $(seq 1 $REQUESTS_COUNT); do
            curl -s -o /dev/null -w "%{http_code}\n" \
                "https://$TARGET_URL" >> logs/thread_$i.log 2>&1
            sleep 0.1
        done
    } &
done

wait
echo "✅ DDoS simulation completed"
```

### Commande Curl Avancée pour Tests

```bash
# Test de charge basique
curl -s -o /dev/null -w "Time: %{time_total}s | Status: %{http_code}\n" \
    "https://your-domain.cloudfront.net"

# Test avec User-Agent personnalisé
curl -H "User-Agent: LoadTester/1.0" \
    -w "Status: %{http_code} | Time: %{time_total}s\n" \
    "https://your-domain.cloudfront.net"

# Test en boucle (DDoS simulation)
for i in {1..1000}; do
    curl -s -o /dev/null "https://your-domain.cloudfront.net" &
    if (( $i % 50 == 0 )); then
        echo "Sent $i requests..."
        sleep 1
    fi
done
```

### Script Python pour Tests Avancés

```python
#!/usr/bin/env python3
# Script: ddos_simulation.py

import asyncio
import aiohttp
import time
from concurrent.futures import ThreadPoolExecutor
import argparse

class CloudWearLoadTester:
    def __init__(self, target_url, threads=10, requests_per_thread=100):
        self.target_url = target_url
        self.threads = threads
        self.requests_per_thread = requests_per_thread
        self.results = []
        
    async def send_request(self, session, request_id):
        """Envoie une requête HTTP asynchrone"""
        try:
            start_time = time.time()
            async with session.get(self.target_url) as response:
                end_time = time.time()
                
                return {
                    'id': request_id,
                    'status': response.status,
                    'time': end_time - start_time,
                    'timestamp': start_time
                }
        except Exception as e:
            return {
                'id': request_id,
                'status': 'ERROR',
                'error': str(e),
                'timestamp': time.time()
            }
    
    async def run_batch(self, batch_size=50):
        """Exécute un lot de requêtes"""
        async with aiohttp.ClientSession() as session:
            tasks = []
            
            for i in range(batch_size):
                task = self.send_request(session, i)
                tasks.append(task)
            
            results = await asyncio.gather(*tasks)
            return results
    
    def analyze_results(self, results):
        """Analyse les résultats des tests"""
        total_requests = len(results)
        successful = len([r for r in results if r.get('status') == 200])
        errors_4xx = len([r for r in results if isinstance(r.get('status'), int) and 400 <= r['status'] < 500])
        errors_5xx = len([r for r in results if isinstance(r.get('status'), int) and 500 <= r['status'] < 600])
        
        avg_time = sum(r.get('time', 0) for r in results if 'time' in r) / max(1, total_requests)
        
        print(f"\n📊 Test Results:")
        print(f"Total requests: {total_requests}")
        print(f"Successful (200): {successful}")
        print(f"4xx errors: {errors_4xx}")
        print(f"5xx errors: {errors_5xx}")
        print(f"Average response time: {avg_time:.3f}s")
        print(f"Success rate: {(successful/total_requests)*100:.1f}%")
        
        return {
            'total': total_requests,
            'success': successful,
            'errors_4xx': errors_4xx,
            'errors_5xx': errors_5xx,
            'avg_time': avg_time
        }

# Utilisation
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='CloudWear Load Tester')
    parser.add_argument('--url', required=True, help='Target URL')
    parser.add_argument('--requests', type=int, default=100, help='Total requests')
    parser.add_argument('--batch', type=int, default=50, help='Batch size')
    
    args = parser.parse_args()
    
    tester = CloudWearLoadTester(args.url)
    
    print(f"🚀 Starting load test against {args.url}")
    print(f"Total requests: {args.requests}")
    
    start_time = time.time()
    results = asyncio.run(tester.run_batch(args.requests))
    end_time = time.time()
    
    print(f"⏱️  Test duration: {end_time - start_time:.2f}s")
    tester.analyze_results(results)
```

---

## 🛡️ 2. Tests de Sécurité WAF

### Tentatives d'Injections SQL

```bash
# Test 1: Injection SQL basique
curl -G "https://your-domain.cloudfront.net" \
    --data-urlencode "id=1' OR '1'='1" \
    -w "Status: %{http_code}\n"

# Test 2: Union-based SQL injection
curl -G "https://your-domain.cloudfront.net" \
    --data-urlencode "search=' UNION SELECT * FROM users--" \
    -w "Status: %{http_code}\n"

# Test 3: Time-based SQL injection
curl -G "https://your-domain.cloudfront.net" \
    --data-urlencode "id=1'; WAITFOR DELAY '00:00:05'--" \
    -w "Status: %{http_code}\n"
```

### Tentatives XSS (Cross-Site Scripting)

```bash
# Test 1: XSS basique
curl -G "https://your-domain.cloudfront.net" \
    --data-urlencode "q=<script>alert('xss')</script>" \
    -w "Status: %{http_code}\n"

# Test 2: XSS avec encodage
curl -G "https://your-domain.cloudfront.net" \
    --data-urlencode "search=%3Cscript%3Ealert(1)%3C/script%3E" \
    -w "Status: %{http_code}\n"

# Test 3: XSS dans les headers
curl "https://your-domain.cloudfront.net" \
    -H "X-Test: <img src=x onerror=alert(1)>" \
    -w "Status: %{http_code}\n"
```

### Tests d'User-Agents Malveillants

```bash
# Test 1: User-Agent de scanner
curl "https://your-domain.cloudfront.net" \
    -H "User-Agent: sqlmap/1.4" \
    -w "Status: %{http_code}\n"

# Test 2: User-Agent de bot malveillant
curl "https://your-domain.cloudfront.net" \
    -H "User-Agent: Nikto/2.1.6" \
    -w "Status: %{http_code}\n"

# Test 3: User-Agent suspect
curl "https://your-domain.cloudfront.net" \
    -H "User-Agent: () { :; }; echo vulnerable" \
    -w "Status: %{http_code}\n"
```

---

## 📊 3. Monitoring et Détection

### Métriques CloudWatch Attendues

#### Pendant une Simulation DDoS:

```
Métrique: AWS/CloudFront > Requests
- Valeur normale: 1-10 req/min
- Pendant le test: 100-1000+ req/min
- Seuil d'alarme: 10,000 req/5min

Métrique: AWS/WAF > BlockedRequests  
- Valeur normale: 0-5/min
- Pendant le test: 50-500/min (requêtes malveillantes)

Métrique: AWS/CloudFront > 4xxErrorRate
- Valeur normale: < 1%
- Pendant le test: 10-50% (403 Forbidden du WAF)
```

### Logs CloudTrail Générés

```json
{
  "eventTime": "2024-12-02T10:30:00Z",
  "eventName": "GetObject",
  "eventSource": "s3.amazonaws.com",
  "sourceIPAddress": "203.0.113.12",
  "userAgent": "Amazon CloudFront",
  "resources": [
    {
      "ARN": "arn:aws:s3:::cloudwear-website-abc123/index.html",
      "type": "AWS::S3::Object"
    }
  ],
  "responseElements": null,
  "requestParameters": {
    "bucketName": "cloudwear-website-abc123",
    "key": "index.html"
  }
}
```

### Logs WAF (Format CloudWatch)

```json
{
  "timestamp": 1701512400000,
  "formatVersion": 1,
  "webaclId": "cloudwear-waf",
  "terminatingRuleId": "AWS-AWSManagedRulesCommonRuleSet",
  "terminatingRuleType": "MANAGED_RULE_GROUP",
  "action": "BLOCK",
  "httpSourceName": "CF",
  "httpSourceId": "d1234567890.cloudfront.net",
  "ruleGroupList": [
    {
      "ruleGroupId": "AWS-AWSManagedRulesCommonRuleSet",
      "terminatingRule": {
        "ruleId": "GenericRFI_BODY",
        "action": "BLOCK"
      }
    }
  ],
  "httpRequest": {
    "clientIp": "203.0.113.12",
    "country": "FR",
    "headers": [
      {
        "name": "user-agent",
        "value": "sqlmap/1.4"
      }
    ],
    "uri": "/",
    "args": "id=1' OR '1'='1",
    "httpVersion": "HTTP/1.1",
    "httpMethod": "GET"
  }
}
```

---

## 🚨 4. Exemples d'Alertes CloudWatch

### Configuration d'Alarme (Terraform)

```hcl
resource "aws_cloudwatch_metric_alarm" "ddos_detection" {
  alarm_name          = "cloudwear-ddos-detection"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "Requests"
  namespace           = "AWS/CloudFront"
  period              = "300"  # 5 minutes
  statistic           = "Sum"
  threshold           = "10000"
  alarm_description   = "Possible DDoS attack detected"
  
  alarm_actions = [
    aws_sns_topic.security_alerts.arn
  ]
}
```

### Email d'Alerte Typique

```
Subject: 🚨 [ALARM] CloudWear DDoS Detection - ALARM State

You are receiving this email because your Amazon CloudWatch Alarm 
"cloudwear-ddos-detection" in the EU (Ireland) region has entered the ALARM state.

Alarm Details:
- Alarm Name: cloudwear-ddos-detection
- Alarm Description: Possible DDoS attack detected
- State Change: OK -> ALARM
- Reason for State Change: Threshold Crossed: 1 datapoint [15432.0 (02/12/24 10:35:00)] was greater than the threshold (10000.0).

Current Metrics:
- Requests: 15,432 in the last 5 minutes
- Error Rate: 23.4%
- Blocked by WAF: 8,234 requests

Recommended Actions:
1. Check WAF logs in CloudWatch
2. Verify CloudFront distribution status
3. Review source IPs in access logs
4. Consider temporary rate limiting
```

---

## 📋 5. Commandes de Diagnostic

### Vérification en Temps Réel

```bash
# Surveillance continue du site
watch -n 5 'curl -s -o /dev/null -w "Status: %{http_code} | Time: %{time_total}s | Size: %{size_download} bytes\n" https://your-domain.cloudfront.net'

# Test de performance
ab -n 1000 -c 50 https://your-domain.cloudfront.net/

# Analyse des headers de sécurité
curl -I https://your-domain.cloudfront.net

# Test de géolocalisation
curl -H "CloudFront-Viewer-Country: CN" https://your-domain.cloudfront.net
```

### Monitoring AWS CLI

```bash
# Métriques CloudFront en temps réel
aws cloudwatch get-metric-statistics \
  --namespace AWS/CloudFront \
  --metric-name Requests \
  --dimensions Name=DistributionId,Value=YOUR_DISTRIBUTION_ID \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 300 \
  --statistics Sum

# Logs WAF récents
aws logs describe-log-streams \
  --log-group-name aws-waf-logs-cloudwear \
  --order-by LastEventTime \
  --descending
```

---

## 🎯 Résultats Attendus des Tests

### ✅ Comportement Normal (Requêtes Légitimes)
- **Status Code**: 200 (OK)
- **Response Time**: 0.1-0.5 secondes
- **WAF Action**: ALLOW
- **CloudWatch**: Métriques normales

### 🚫 Protection WAF (Requêtes Malveillantes)
- **Status Code**: 403 (Forbidden)
- **Response Time**: < 0.1 seconde
- **WAF Action**: BLOCK
- **CloudWatch**: Pic dans BlockedRequests

### ⚡ Rate Limiting (Trop de Requêtes)
- **Status Code**: 429 (Too Many Requests)
- **Response Time**: Variable
- **WAF Action**: RATE_LIMITED
- **CloudWatch**: Alarme déclenchée

### 🚨 Attaque DDoS Détectée
- **CloudWatch**: Alarmes activées
- **SNS**: Emails d'alerte envoyés
- **CloudTrail**: Événements enregistrés
- **WAF**: Règles de protection activées

---

## ⚠️ Notes de Sécurité Importantes

1. **Tests Autorisés Uniquement**: Ne testez que votre propre infrastructure
2. **Environment Isolé**: Utilisez un environnement de test dédié
3. **Rate Limiting**: Respectez les limites pour éviter les coûts
4. **Monitoring**: Surveillez les métriques pendant les tests
5. **Cleanup**: Arrêtez les tests si nécessaire

Cette simulation permet de valider l'efficacité de votre architecture de sécurité de manière contrôlée et éducative.
