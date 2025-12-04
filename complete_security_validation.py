
#!/usr/bin/env python3
"""
CloudWear Complete Security Validation
=====================================
Test COMPLET de tous les composants de sécurité de l'infrastructure CloudWear

Ce script effectue une validation automatisée de 5 aspects critiques de sécurité :
1. Protection S3 (accès direct bloqué)
2. Chiffrement AES-256 
3. WAF avec règles OWASP
4. CloudTrail pour l'audit
5. CloudWatch pour le monitoring

Utilisation : python complete_security_validation.py
Résultat : Score de sécurité sur 500 points + rapport JSON détaillé
"""

# Imports des bibliothèques nécessaires
import requests    # Pour les requêtes HTTP (tests de connectivité et WAF)
import boto3      # SDK AWS pour interagir avec les services AWS
import json       # Pour sauvegarder les rapports au format JSON
import time       # Pour les mesures de performance
from datetime import datetime, timedelta  # Pour la gestion des dates/heures

class CloudWearSecurityValidator:
    def __init__(self, cloudfront_url, region='us-east-1'):
        """
        🏗️ CONSTRUCTEUR DE LA CLASSE
        Initialise le validateur avec l'URL CloudFront cible et la région AWS
        
        Args:
            cloudfront_url (str): URL de la distribution CloudFront à tester
            region (str): Région AWS où sont déployées les ressources
        """
        self.cloudfront_url = cloudfront_url.rstrip('/')  # Supprime le "/" final si présent
        self.region = region                              # Stocke la région AWS
        self.session = boto3.Session()                    # Crée une session AWS avec les credentials par défaut
        self.results = {}                                 # Dictionnaire pour stocker tous les résultats de tests
        
    def print_header(self, title):
        """
        🎨 FONCTION D'AFFICHAGE
        Affiche un en-tête formaté pour chaque section de test
        Améliore la lisibilité des résultats dans la console
        """
        print(f"\n{'='*70}")  # Ligne de séparation
        print(f"🔍 {title}")   # Titre avec emoji
        print(f"{'='*70}")     # Ligne de séparation
        
    def test_s3_direct_access_blocked(self):
        """
        🛡️ TEST 1: PROTECTION S3 - ACCÈS DIRECT BLOQUÉ
        
        OBJECTIF: Vérifier que le bucket S3 est privé et inaccessible directement
        SÉCURITÉ: Seul CloudFront doit pouvoir accéder au contenu via Origin Access Control (OAC)
        
        COMMENT ÇA MARCHE:
        ┌─ CloudFront (✅ 200 OK) ─┐
        │                          │
        │  Origin Access Control   │ ──► S3 Bucket (Privé)
        │        (OAC)             │
        └──────────────────────────┘
        
        ┌─ Accès direct S3 (❌ 403 Forbidden) ──► S3 Bucket
        
        Si quelqu'un essaie d'accéder directement au S3, il doit recevoir une erreur 403
        """
        self.print_header("TEST 1: S3 Direct Access Protection")
        
        # 🔍 ÉTAPE 1: Tester l'accès via CloudFront (doit marcher)
        try:
            # Requête via CloudFront - doit fonctionner (200 OK)
            cf_response = requests.get(self.cloudfront_url)
            
            # 🔍 ÉTAPE 2: Tenter l'accès direct S3 (doit être bloqué)
            # On teste plusieurs formats d'URL S3 possibles
            bucket_patterns = [
                f"https://cloudwear-site-qug4asug.s3.amazonaws.com/index.html",           # Format standard
                f"https://cloudwear-site-qug4asug.s3.us-east-1.amazonaws.com/index.html" # Format régional
            ]
            
            # 🎯 LOGIQUE DE TEST: Chercher un accès S3 qui retourne 403 (bloqué)
            s3_blocked = False
            for bucket_url in bucket_patterns:
                try:
                    # Tentative d'accès direct au bucket S3
                    s3_response = requests.get(bucket_url, timeout=10)
                    
                    if s3_response.status_code == 403:
                        # 🎉 PARFAIT! Le S3 est bien protégé (403 = Forbidden)
                        s3_blocked = True
                        print(f"✅ S3 Direct Access BLOCKED: {bucket_url} → 403 Forbidden")
                        break
                    else:
                        # ⚠️ PROBLÈME! Le S3 est accessible directement (faille de sécurité)
                        print(f"⚠️  S3 Accessible: {bucket_url} → {s3_response.status_code}")
                except Exception as e:
                    # Erreur réseau ou autre (on continue le test)
                    print(f"🔍 Testing {bucket_url}: {str(e)}")
            
            # 📊 ÉVALUATION DES RÉSULTATS
            cloudfront_accessible = cf_response.status_code == 200
            print(f"✅ CloudFront Access OK: {self.cloudfront_url} → 200 OK" if cloudfront_accessible else f"❌ CloudFront Error: {cf_response.status_code}")
            
            # 💾 STOCKAGE DES RÉSULTATS pour le rapport final
            self.results['s3_protection'] = {
                's3_blocked': s3_blocked,                                                    # S3 bloqué ?
                'cloudfront_accessible': cloudfront_accessible,                             # CloudFront OK ?
                'security_score': 100 if (s3_blocked and cloudfront_accessible) else 0     # Score parfait si les 2 OK
            }
            
        except Exception as e:
            print(f"❌ Error testing S3 access: {str(e)}")
            self.results['s3_protection'] = {'error': str(e)}
    
    def test_encryption_active(self):
        """
        🔒 TEST 2: CHIFFREMENT AES-256 
        
        OBJECTIF: Vérifier que tous les fichiers sur S3 sont chiffrés avec AES-256
        SÉCURITÉ: Protection des données au repos (data-at-rest encryption)
        
        COMMENT ÇA MARCHE:
        ┌─ Client ──► CloudFront ──► S3 Bucket ┐
        │                                      │
        │  📁 Fichier stocké chiffré:         │
        │  🔒 index.html → AES-256 encrypted   │
        │  🔒 style.css → AES-256 encrypted    │
        └──────────────────────────────────────┘
        
        VÉRIFICATION: Header HTTP 'x-amz-server-side-encryption: AES256'
        """
        self.print_header("TEST 2: AES-256 Encryption Validation")
        
        try:
            # 🔍 ÉTAPE 1: Récupérer les headers HTTP de la réponse CloudFront
            response = requests.head(self.cloudfront_url)  # HEAD = récupère seulement les headers
            encryption_header = response.headers.get('x-amz-server-side-encryption')
            
            # 🎯 VÉRIFICATION: Le header indique-t-il AES256 ?
            if encryption_header == 'AES256':
                # ✅ PARFAIT! Le chiffrement AES-256 est actif
                print("✅ AES-256 Encryption ACTIVE")
                print(f"   Header: x-amz-server-side-encryption: {encryption_header}")
                encryption_active = True
            else:
                # ⚠️ PROBLÈME! Pas de chiffrement détecté ou chiffrement différent
                print("⚠️  AES-256 Encryption not detected in headers")
                print(f"   Available headers: {dict(response.headers)}")
                encryption_active = False
            
            # 🔍 ÉTAPE 2: Vérification directe via AWS API (plus fiable)
            s3_client = self.session.client('s3', region_name=self.region)
            try:
                # Lister tous les buckets de l'account AWS
                buckets = s3_client.list_buckets()
                for bucket in buckets['Buckets']:
                    if 'cloudwear-site' in bucket['Name']:  # Trouver le bucket CloudWear
                        # Récupérer la configuration de chiffrement du bucket
                        encryption = s3_client.get_bucket_encryption(Bucket=bucket['Name'])
                        algorithm = encryption['ServerSideEncryptionConfiguration']['Rules'][0]['ApplyServerSideEncryptionByDefault']['SSEAlgorithm']
                        print(f"✅ S3 Bucket Encryption: {algorithm}")
                        break
            except Exception as e:
                # Pas grave si l'API échoue, on a déjà le test via headers HTTP
                print(f"🔍 S3 encryption check via API: {str(e)}")
            
            # 💾 STOCKAGE DES RÉSULTATS pour le rapport final
            self.results['encryption'] = {
                'aes256_active': encryption_active,                    # AES-256 détecté ?
                'header_present': encryption_header is not None       # Header encryption présent ?
            }
            
        except Exception as e:
            print(f"❌ Error checking encryption: {str(e)}")
            self.results['encryption'] = {'error': str(e)}
    
    def test_waf_protection(self):
        """
        🛡️ TEST 3: WAF (Web Application Firewall) - RÈGLES OWASP
        
        OBJECTIF: Vérifier que le WAF bloque les attaques web courantes
        SÉCURITÉ: Protection contre les Top 10 OWASP (SQL injection, XSS, etc.)
        
        COMMENT ÇA MARCHE:
        ┌─ Attaquant ──► WAF ──► CloudFront ──► S3 ┐
        │                │                        │
        │        🚫 BLOQUÉ si malveillant         │
        │        ✅ AUTORISÉ si légitime          │
        └─────────────────────────────────────────┘
        
        TYPES D'ATTAQUES TESTÉES:
        • SQL Injection  : Tentative d'injection SQL
        • XSS            : Cross-Site Scripting
        • Path Traversal : Accès fichiers système
        • Command Injection : Exécution commandes
        """
        self.print_header("TEST 3: WAF OWASP Rules Validation")
        
        # 💣 PAYLOADS MALVEILLANTS pour tester les défenses WAF
        # Chaque payload représente une technique d'attaque différente
        malicious_payloads = [
            "' OR '1'='1",                      # 🚨 SQL Injection - Bypass authentication
            "<script>alert('xss')</script>",    # 🚨 XSS - Cross-Site Scripting
            "../../../etc/passwd",              # 🚨 Path Traversal - Accès fichiers système
            "; cat /etc/passwd"                 # 🚨 Command Injection - Exécution commandes
        ]
        
        # 📊 COMPTEURS pour calculer l'efficacité du WAF
        blocked_count = 0                       # Nombre d'attaques bloquées
        total_tests = len(malicious_payloads)   # Nombre total de tests
        
        print("🛡️  Testing WAF with malicious payloads...")
        
        # 🎯 BOUCLE DE TEST: Envoyer chaque payload malveillant
        for i, payload in enumerate(malicious_payloads, 1):
            try:
                # 📡 ENVOI DE L'ATTAQUE: Via paramètre GET (méthode courante)
                test_url = f"{self.cloudfront_url}?test={payload}"
                response = requests.get(test_url, timeout=10)
                
                # 🎯 ANALYSE DE LA RÉPONSE:
                if response.status_code == 403:
                    # ✅ EXCELLENT! WAF a détecté et bloqué l'attaque (403 Forbidden)
                    print(f"   ✅ Payload {i}: BLOCKED (403)")
                    blocked_count += 1
                else:
                    # ⚠️ PROBLÈME! L'attaque est passée (faille potentielle)
                    print(f"   ⚠️  Payload {i}: Passed ({response.status_code})")
                    
            except Exception as e:
                # Erreur réseau (timeout, etc.)
                print(f"   ❌ Payload {i}: Error - {str(e)}")
        
        # 📈 CALCUL DU TAUX DE PROTECTION
        protection_rate = (blocked_count / total_tests) * 100
        print(f"\n📊 WAF Protection Rate: {protection_rate:.1f}% ({blocked_count}/{total_tests})")
        
        # 🚀 TEST BONUS: RATE LIMITING (Protection anti-DDoS)
        print("\n🚀 Testing Rate Limiting...")
        rate_limit_triggered = False
        
        # 🔄 SIMULATION D'ATTAQUE DDoS: Envoi rapide de 50 requêtes
        for i in range(50):
            try:
                response = requests.get(self.cloudfront_url, timeout=5)
                # 🎯 VÉRIFICATION: WAF bloque-t-il après trop de requêtes ?
                if response.status_code == 429 or response.status_code == 403:
                    # ✅ PARFAIT! Rate limiting déclenché (429 = Too Many Requests)
                    print(f"   ✅ Rate Limiting TRIGGERED at request {i+1}")
                    rate_limit_triggered = True
                    break
            except:
                pass  # Ignorer les erreurs de connexion
        
        if not rate_limit_triggered:
            # ℹ️ Normal: Le rate limiting nécessite plus de charge pour se déclencher
            print("   ℹ️  Rate limiting not triggered in quick test (may need sustained load)")
        
        # 💾 STOCKAGE DES RÉSULTATS pour le rapport final
        self.results['waf_protection'] = {
            'malicious_blocked': blocked_count,         # Nombre d'attaques bloquées
            'total_tests': total_tests,                # Nombre total de tests
            'protection_rate': protection_rate,        # Pourcentage de protection
            'rate_limiting_active': rate_limit_triggered  # Rate limiting déclenché ?
        }
    
    def test_cloudtrail_active(self):
        """
        📋 TEST 4: CLOUDTRAIL - AUDIT ET CONFORMITÉ
        
        OBJECTIF: Vérifier que tous les appels API AWS sont enregistrés
        SÉCURITÉ: Traçabilité complète des actions (qui a fait quoi, quand)
        
        COMMENT ÇA MARCHE:
        ┌─ Action AWS ──► CloudTrail ──► S3 Bucket (Logs) ┐
        │                                                  │
        │  📝 Logs enregistrés:                           │
        │  • Qui: Utilisateur/Service                     │
        │  • Quoi: Action effectuée                       │
        │  • Quand: Timestamp précis                      │
        │  • Où: IP source + région                       │
        └──────────────────────────────────────────────────┘
        
        UTILITÉ: Audit de sécurité, investigation incidents, conformité
        """
        self.print_header("TEST 4: CloudTrail Audit Logging")
        
        try:
            # 🔌 CONNEXION AU SERVICE CLOUDTRAIL
            cloudtrail_client = self.session.client('cloudtrail', region_name=self.region)
            
            # 📋 ÉTAPE 1: Lister tous les trails AWS de l'account
            trails = cloudtrail_client.describe_trails()
            
            # 🔍 ÉTAPE 2: Chercher le trail CloudWear spécifiquement
            cloudwear_trail = None
            for trail in trails['trailList']:
                if 'cloudwear' in trail['Name'].lower():  # Recherche insensible à la casse
                    cloudwear_trail = trail
                    break
            
            # 🎯 ANALYSE DES RÉSULTATS
            if cloudwear_trail:
                # ✅ PARFAIT! Trail CloudWear trouvé
                print(f"✅ CloudTrail Active: {cloudwear_trail['Name']}")
                print(f"   📁 S3 Bucket: {cloudwear_trail['S3BucketName']}")           # Où sont stockés les logs
                print(f"   🌍 Global Events: {cloudwear_trail['IncludeGlobalServiceEvents']}")  # Services globaux inclus
                print(f"   🏠 Home Region: {cloudwear_trail['HomeRegion']}")           # Région principale
                
                # 🔍 ÉTAPE 3: Vérifier si le logging est vraiment actif
                status = cloudtrail_client.get_trail_status(Name=cloudwear_trail['TrailARN'])
                is_logging = status['IsLogging']
                print(f"   🟢 Logging Status: {'Active' if is_logging else 'Inactive'}")
                
                # 🔍 ÉTAPE 4: Tenter de récupérer des événements récents (preuve que ça fonctionne)
                try:
                    events = cloudtrail_client.lookup_events(
                        LookupAttributes=[
                            {
                                'AttributeKey': 'EventName',        # Filtrer par type d'événement
                                'AttributeValue': 'GetObject'       # Rechercher les accès S3
                            }
                        ],
                        StartTime=datetime.now() - timedelta(hours=1),  # Dernière heure
                        MaxResults=5  # Limiter à 5 événements (correction du paramètre)
                    )
                    print(f"   📊 Recent Events: {len(events['Events'])} found")
                except Exception as e:
                    # Pas grave si la recherche d'événements échoue
                    print(f"   ℹ️  Events lookup: {str(e)}")
                
                # 💾 STOCKAGE DES RÉSULTATS pour le rapport final
                self.results['cloudtrail'] = {
                    'active': True,                           # Trail existe
                    'trail_name': cloudwear_trail['Name'],    # Nom du trail
                    'logging_enabled': is_logging             # Logging actif ?
                }
            else:
                print("❌ No CloudWear CloudTrail found")
                self.results['cloudtrail'] = {'active': False}
                
        except Exception as e:
            print(f"❌ Error checking CloudTrail: {str(e)}")
            self.results['cloudtrail'] = {'error': str(e)}
    
    def test_cloudwatch_logs(self):
        """
        📊 TEST 5: CLOUDWATCH - MONITORING ET ALERTES
        
        OBJECTIF: Vérifier que le monitoring en temps réel est actif
        SÉCURITÉ: Détection d'anomalies et alertes automatiques
        
        COMMENT ÇA MARCHE:
        ┌─ Application ──► CloudWatch Logs ──► Alarmes ──► SNS ──► Email/SMS ┐
        │                                                                     │
        │  📊 Métriques surveillées:                                         │
        │  • Erreurs 4xx/5xx (problèmes site)                              │
        │  • Taux de requêtes (attaques DDoS)                              │
        │  • Performance (temps réponse)                                     │
        └─────────────────────────────────────────────────────────────────────┘
        
        UTILITÉ: Détection rapide des incidents, monitoring proactif
        """
        self.print_header("TEST 5: CloudWatch Logs Monitoring")
        
        try:
            # 🔌 CONNEXION AU SERVICE CLOUDWATCH LOGS
            logs_client = self.session.client('logs', region_name=self.region)
            
            # 🔍 ÉTAPE 1: Chercher les groupes de logs CloudWear
            log_groups = logs_client.describe_log_groups(
                logGroupNamePrefix='/aws/cloudwear'  # Préfixe pour filtrer nos logs
            )
            
            # 🎯 ANALYSE DES GROUPES DE LOGS
            if log_groups['logGroups']:
                # ✅ PARFAIT! Groupes de logs trouvés
                for log_group in log_groups['logGroups']:
                    print(f"✅ Log Group Active: {log_group['logGroupName']}")
                    print(f"   📅 Created: {datetime.fromtimestamp(log_group['creationTime']/1000)}")  # Conversion timestamp
                    print(f"   🗓️  Retention: {log_group.get('retentionInDays', 'Never')} days")       # Durée conservation
                    print(f"   💾 Stored: {log_group['storedBytes']} bytes")                         # Taille stockée
                
                # 🚨 ÉTAPE 2: Vérifier les alarmes CloudWatch (détection automatique des problèmes)
                cloudwatch_client = self.session.client('cloudwatch', region_name=self.region)
                alarms = cloudwatch_client.describe_alarms(
                    AlarmNamePrefix='cloudwear'  # Filtrer nos alarmes CloudWear
                )
                
                print(f"\n🚨 CloudWatch Alarms:")
                for alarm in alarms['MetricAlarms']:
                    # 🎨 EMOJIS selon l'état de l'alarme
                    state_emoji = {
                        "OK": "✅",                    # Tout va bien
                        "ALARM": "🚨",                # Problème détecté !
                        "INSUFFICIENT_DATA": "⚠️"     # Pas assez de données
                    }
                    print(f"   {state_emoji.get(alarm['StateValue'], '❓')} {alarm['AlarmName']}: {alarm['StateValue']}")
                
                # 💾 STOCKAGE DES RÉSULTATS pour le rapport final
                self.results['cloudwatch'] = {
                    'log_groups_count': len(log_groups['logGroups']),   # Nombre de groupes de logs
                    'alarms_count': len(alarms['MetricAlarms']),        # Nombre d'alarmes
                    'monitoring_active': True                            # Monitoring fonctionnel
                }
            else:
                print("⚠️  No CloudWear log groups found")
                self.results['cloudwatch'] = {'monitoring_active': False}
                
        except Exception as e:
            print(f"❌ Error checking CloudWatch: {str(e)}")
            self.results['cloudwatch'] = {'error': str(e)}
    
    def generate_security_score(self):
        """
        🎯 CALCUL DU SCORE DE SÉCURITÉ GLOBAL
        
        OBJECTIF: Évaluer la sécurité globale sur 500 points (5 tests × 100 points)
        MÉTHODE: Agrégation pondérée de tous les résultats de tests
        
        BARÈME:
        • 🛡️  S3 Protection    : 100 points (accès privé + CloudFront OK)
        • 🔒 Encryption       : 100 points (AES-256 actif)
        • 🛡️  WAF Protection   : 100 points (% d'attaques bloquées)
        • 📋 CloudTrail       : 100 points (audit actif)
        • 📊 CloudWatch       : 100 points (monitoring actif)
        
        INTERPRÉTATION:
        • 90-100% : 🌟 EXCELLENT (Production Ready)
        • 70-89%  : ✅ GOOD (Améliorations mineures)
        • 50-69%  : ⚠️  MODERATE (Failles à corriger)
        • 0-49%   : 🚨 CRITICAL (Problèmes majeurs)
        """
        self.print_header("SECURITY SCORECARD")
        
        total_score = 0
        max_score = 500  # 5 tests × 100 points maximum
        
        # 🛡️ TEST 1: S3 Protection (100 points)
        s3_score = self.results.get('s3_protection', {}).get('security_score', 0)
        total_score += s3_score
        print(f"🛡️  S3 Protection: {s3_score}/100")
        
        # 🔒 TEST 2: Encryption (100 points)
        enc_score = 100 if self.results.get('encryption', {}).get('aes256_active', False) else 0
        total_score += enc_score
        print(f"🔒 Encryption: {enc_score}/100")
        
        # 🛡️ TEST 3: WAF Protection (score basé sur % d'attaques bloquées)
        waf_rate = self.results.get('waf_protection', {}).get('protection_rate', 0)
        waf_score = int(waf_rate)  # Conversion du pourcentage en score sur 100
        total_score += waf_score
        print(f"🛡️  WAF Protection: {waf_score}/100")
        
        # 📋 TEST 4: CloudTrail (100 points si actif)
        trail_score = 100 if self.results.get('cloudtrail', {}).get('active', False) else 0
        total_score += trail_score
        print(f"📋 CloudTrail: {trail_score}/100")
        
        # 📊 TEST 5: CloudWatch (100 points si monitoring actif)
        cw_score = 100 if self.results.get('cloudwatch', {}).get('monitoring_active', False) else 0
        total_score += cw_score
        print(f"📊 CloudWatch: {cw_score}/100")
        
        # 🎯 CALCUL DU POURCENTAGE FINAL
        percentage = (total_score / max_score) * 100
        print(f"\n🎯 OVERALL SECURITY SCORE: {total_score}/{max_score} ({percentage:.1f}%)")
        
        # 🏆 INTERPRÉTATION DU SCORE (avec recommandations)
        if percentage >= 90:
            print("🌟 EXCELLENT - Production Ready!")
        elif percentage >= 70:
            print("✅ GOOD - Minor improvements recommended")
        elif percentage >= 50:
            print("⚠️  MODERATE - Several security gaps to address")
        else:
            print("🚨 CRITICAL - Major security issues detected")
        
        return percentage
    
    def run_all_tests(self):
        """
        🚀 ORCHESTRATEUR PRINCIPAL - EXÉCUTION DE TOUS LES TESTS
        
        OBJECTIF: Lancer tous les tests de sécurité dans l'ordre logique
        SÉQUENCE:
        1. 🛡️  Protection S3 (fondamental)
        2. 🔒 Chiffrement (données au repos)
        3. 🛡️  WAF (protection applicative)
        4. 📋 CloudTrail (audit)
        5. 📊 CloudWatch (monitoring)
        6. 🎯 Calcul score final
        7. 💾 Génération rapport
        
        RETOUR: Dictionnaire avec tous les résultats + score global
        """
        print("🚀 Starting CloudWear Complete Security Validation...")
        print(f"Target: {self.cloudfront_url}")
        print(f"Region: {self.region}")
        
        # 🔄 EXÉCUTION SÉQUENTIELLE DES 5 TESTS DE SÉCURITÉ
        self.test_s3_direct_access_blocked()  # Test 1: Protection S3
        self.test_encryption_active()         # Test 2: Chiffrement AES-256
        self.test_waf_protection()           # Test 3: WAF OWASP
        self.test_cloudtrail_active()        # Test 4: Audit CloudTrail
        self.test_cloudwatch_logs()          # Test 5: Monitoring CloudWatch
        
        # 🎯 CALCUL DU SCORE GLOBAL DE SÉCURITÉ
        score = self.generate_security_score()
        
        # 📊 PRÉPARATION DU RAPPORT COMPLET
        report = {
            'timestamp': datetime.now().isoformat(),    # Horodatage du test
            'target_url': self.cloudfront_url,          # URL testée
            'region': self.region,                      # Région AWS
            'results': self.results,                    # Tous les résultats détaillés
            'security_score': score                     # Score final sur 100%
        }
        
        # 💾 SAUVEGARDE DU RAPPORT AU FORMAT JSON
        filename = f"cloudwear_security_validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)  # Format lisible avec indentation
        
        print(f"\n📄 Full report saved: {filename}")
        return report

# 🎯 POINT D'ENTRÉE DU SCRIPT
if __name__ == "__main__":
    """
    ⚡ CONFIGURATION ET LANCEMENT AUTOMATIQUE
    
    Cette section s'exécute quand le script est lancé directement
    (pas quand il est importé comme module)
    """
    
    # 🔧 CONFIGURATION: URL CloudFront à tester
    CLOUDFRONT_URL = "https://dgul1h3xaiocg.cloudfront.net"
    
    # 🚀 LANCEMENT DE LA VALIDATION COMPLÈTE
    validator = CloudWearSecurityValidator(CLOUDFRONT_URL)
    report = validator.run_all_tests()
    
    # 🎊 Le rapport est automatiquement sauvegardé et les résultats affichés !
