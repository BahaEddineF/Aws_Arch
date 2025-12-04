#!/usr/bin/env python3
"""
CloudWear Advanced Security Testing Suite
==========================================

Suite complète d'outils pour tester la sécurité de l'infrastructure CloudWear.
Utilisation pédagogique uniquement - NE PAS utiliser contre des systèmes non autorisés.

Usage:
    python3 security_tester.py --url https://your-domain.cloudfront.net --test all
    python3 security_tester.py --url https://your-domain.cloudfront.net --test ddos --intensity medium
    python3 security_tester.py --url https://your-domain.cloudfront.net --test waf --verbose
"""

import asyncio
import aiohttp
import argparse
import json
import time
import random
import sys
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import logging

class CloudWearSecurityTester:
    def __init__(self, target_url, verbose=False):
        self.target_url = target_url.rstrip('/')
        self.verbose = verbose
        self.results = {}
        
        # Configuration du logging
        log_level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f'security_test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def print_banner(self):
        """Affiche la bannière de l'outil"""
        banner = """
        ╔══════════════════════════════════════════════════════════════════╗
        ║                    🛡️  CloudWear Security Tester                  ║
        ║                                                                  ║
        ║  Advanced Security Testing Suite for AWS Infrastructure          ║
        ║  ⚠️  Educational Use Only - Authorized Testing Only              ║
        ╚══════════════════════════════════════════════════════════════════╝
        """
        print(banner)
        print(f"Target URL: {self.target_url}")
        print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)
    
    async def test_basic_connectivity(self):
        """Test de connectivité de base"""
        print("\n🔍 Testing Basic Connectivity...")
        
        async with aiohttp.ClientSession() as session:
            try:
                start_time = time.time()
                async with session.get(self.target_url) as response:
                    end_time = time.time()
                    
                    result = {
                        'status_code': response.status,
                        'response_time': round(end_time - start_time, 3),
                        'headers': dict(response.headers),
                        'content_length': len(await response.text())
                    }
                    
                    self.results['connectivity'] = result
                    
                    print(f"   ✅ Status Code: {result['status_code']}")
                    print(f"   ⏱️  Response Time: {result['response_time']}s")
                    print(f"   📦 Content Length: {result['content_length']} bytes")
                    
                    if self.verbose:
                        print(f"   📋 Security Headers:")
                        security_headers = [
                            'X-Frame-Options', 'X-Content-Type-Options', 
                            'X-XSS-Protection', 'Strict-Transport-Security',
                            'Content-Security-Policy'
                        ]
                        for header in security_headers:
                            value = result['headers'].get(header, 'Not Set')
                            print(f"      {header}: {value}")
                    
                    return True
                    
            except Exception as e:
                print(f"   ❌ Connection failed: {str(e)}")
                return False
    
    async def test_waf_security(self):
        """Test des règles de sécurité WAF"""
        print("\n🛡️  Testing WAF Security Rules...")
        
        # Payloads de test pour différents types d'attaques
        test_payloads = {
            'sql_injection': [
                "' OR '1'='1",
                "'; DROP TABLE users; --",
                "' UNION SELECT * FROM information_schema.tables --",
                "admin'--",
                "1' OR 1=1#"
            ],
            'xss': [
                "<script>alert('xss')</script>",
                "<img src=x onerror=alert(1)>",
                "javascript:alert('xss')",
                "<svg onload=alert(1)>",
                "';alert(String.fromCharCode(88,83,83))//'"
            ],
            'command_injection': [
                "; ls -la",
                "| cat /etc/passwd",
                "`whoami`",
                "$(id)",
                "&& echo vulnerable"
            ],
            'path_traversal': [
                "../../../etc/passwd",
                "..\\..\\..\\windows\\system32\\drivers\\etc\\hosts",
                "....//....//....//etc/passwd",
                "%2e%2e%2f%2e%2e%2f%2e%2e%2fetc%2fpasswd"
            ]
        }
        
        waf_results = {}
        
        async with aiohttp.ClientSession() as session:
            for attack_type, payloads in test_payloads.items():
                print(f"\n   🚨 Testing {attack_type.upper()} attacks...")
                
                attack_results = []
                
                for payload in payloads:
                    try:
                        # Test via paramètre GET
                        test_url = f"{self.target_url}?test={payload}"
                        
                        async with session.get(test_url) as response:
                            result = {
                                'payload': payload,
                                'status_code': response.status,
                                'blocked': response.status == 403,
                                'method': 'GET'
                            }
                            attack_results.append(result)
                            
                            status_emoji = "🚫" if result['blocked'] else "⚠️ "
                            if self.verbose:
                                print(f"      {status_emoji} {payload[:30]}... -> {response.status}")
                    
                    except Exception as e:
                        if self.verbose:
                            print(f"      ❌ Error with payload {payload[:20]}...: {str(e)}")
                
                # Statistiques pour ce type d'attaque
                total_tests = len(attack_results)
                blocked_tests = sum(1 for r in attack_results if r['blocked'])
                block_rate = (blocked_tests / total_tests * 100) if total_tests > 0 else 0
                
                waf_results[attack_type] = {
                    'total_tests': total_tests,
                    'blocked': blocked_tests,
                    'block_rate': round(block_rate, 1),
                    'results': attack_results
                }
                
                print(f"      📊 Blocked: {blocked_tests}/{total_tests} ({block_rate:.1f}%)")
        
        self.results['waf_security'] = waf_results
        
        # Résumé des tests WAF
        total_blocked = sum(r['blocked'] for r in waf_results.values())
        total_tests = sum(r['total_tests'] for r in waf_results.values())
        overall_rate = (total_blocked / total_tests * 100) if total_tests > 0 else 0
        
        print(f"\n   📈 WAF Overall Protection Rate: {overall_rate:.1f}% ({total_blocked}/{total_tests})")
    
    async def test_ddos_simulation(self, intensity='medium'):
        """Simulation d'attaque DDoS"""
        print(f"\n🔥 DDoS Simulation (Intensity: {intensity})...")
        
        # Configuration basée sur l'intensité
        intensity_configs = {
            'low': {'threads': 5, 'requests_per_thread': 20, 'delay': 0.5},
            'medium': {'threads': 10, 'requests_per_thread': 50, 'delay': 0.2},
            'high': {'threads': 20, 'requests_per_thread': 100, 'delay': 0.1}
        }
        
        config = intensity_configs.get(intensity, intensity_configs['medium'])
        
        print(f"   📋 Config: {config['threads']} threads, {config['requests_per_thread']} req/thread")
        
        async def worker_thread(thread_id):
            """Thread worker pour les requêtes"""
            thread_results = []
            
            async with aiohttp.ClientSession() as session:
                for i in range(config['requests_per_thread']):
                    try:
                        start_time = time.time()
                        async with session.get(self.target_url) as response:
                            end_time = time.time()
                            
                            result = {
                                'thread_id': thread_id,
                                'request_id': i,
                                'status_code': response.status,
                                'response_time': round(end_time - start_time, 3),
                                'timestamp': start_time
                            }
                            
                            thread_results.append(result)
                            
                        await asyncio.sleep(config['delay'])
                        
                    except Exception as e:
                        thread_results.append({
                            'thread_id': thread_id,
                            'request_id': i,
                            'status_code': 'ERROR',
                            'error': str(e),
                            'timestamp': time.time()
                        })
            
            return thread_results
        
        # Lancement des threads
        print("   🚀 Launching attack threads...")
        start_time = time.time()
        
        tasks = [worker_thread(i) for i in range(config['threads'])]
        thread_results = await asyncio.gather(*tasks)
        
        end_time = time.time()
        
        # Agrégation des résultats
        all_results = [result for thread in thread_results for result in thread]
        
        # Analyse des résultats
        total_requests = len(all_results)
        successful = len([r for r in all_results if r.get('status_code') == 200])
        errors_4xx = len([r for r in all_results if isinstance(r.get('status_code'), int) and 400 <= r['status_code'] < 500])
        errors_5xx = len([r for r in all_results if isinstance(r.get('status_code'), int) and 500 <= r['status_code'] < 600])
        
        avg_response_time = sum(r.get('response_time', 0) for r in all_results if 'response_time' in r) / max(1, total_requests)
        
        ddos_results = {
            'total_requests': total_requests,
            'successful': successful,
            'errors_4xx': errors_4xx,
            'errors_5xx': errors_5xx,
            'success_rate': round((successful / total_requests * 100), 2),
            'avg_response_time': round(avg_response_time, 3),
            'test_duration': round(end_time - start_time, 2),
            'requests_per_second': round(total_requests / (end_time - start_time), 2)
        }
        
        self.results['ddos_simulation'] = ddos_results
        
        # Affichage des résultats
        print(f"   📊 Results:")
        print(f"      Total Requests: {ddos_results['total_requests']}")
        print(f"      Successful (200): {ddos_results['successful']}")
        print(f"      4xx Errors: {ddos_results['errors_4xx']}")
        print(f"      5xx Errors: {ddos_results['errors_5xx']}")
        print(f"      Success Rate: {ddos_results['success_rate']}%")
        print(f"      Avg Response Time: {ddos_results['avg_response_time']}s")
        print(f"      Test Duration: {ddos_results['test_duration']}s")
        print(f"      Requests/sec: {ddos_results['requests_per_second']}")
    
    def test_http_methods(self):
        """Test des méthodes HTTP autorisées"""
        print("\n🔧 Testing HTTP Methods...")
        
        methods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS', 'TRACE']
        method_results = {}
        
        for method in methods:
            try:
                import requests
                response = requests.request(method, self.target_url, timeout=10)
                method_results[method] = {
                    'status_code': response.status_code,
                    'allowed': response.status_code != 405
                }
                
                status_emoji = "✅" if method_results[method]['allowed'] else "🚫"
                print(f"   {status_emoji} {method}: {response.status_code}")
                
            except Exception as e:
                method_results[method] = {'error': str(e)}
                print(f"   ❌ {method}: Error - {str(e)}")
        
        self.results['http_methods'] = method_results
    
    def generate_report(self):
        """Génère un rapport de sécurité complet"""
        print("\n📋 Generating Security Report...")
        
        report = {
            'test_info': {
                'target_url': self.target_url,
                'timestamp': datetime.now().isoformat(),
                'tester': 'CloudWear Security Tester v1.0'
            },
            'results': self.results
        }
        
        # Sauvegarde du rapport JSON
        report_filename = f"security_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Rapport texte lisible
        text_report = self._generate_text_report(report)
        text_filename = f"security_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(text_filename, 'w') as f:
            f.write(text_report)
        
        print(f"   📄 JSON Report: {report_filename}")
        print(f"   📄 Text Report: {text_filename}")
        
        return report_filename, text_filename
    
    def _generate_text_report(self, report):
        """Génère un rapport texte lisible"""
        text = f"""
╔══════════════════════════════════════════════════════════════════╗
║                    🛡️  CLOUDWEAR SECURITY REPORT                 ║
╚══════════════════════════════════════════════════════════════════╝

Target URL: {report['test_info']['target_url']}
Test Date: {report['test_info']['timestamp']}
Tester: {report['test_info']['tester']}

══════════════════════════════════════════════════════════════════
🔍 CONNECTIVITY TEST
══════════════════════════════════════════════════════════════════
"""
        
        if 'connectivity' in self.results:
            conn = self.results['connectivity']
            text += f"Status Code: {conn.get('status_code', 'N/A')}\n"
            text += f"Response Time: {conn.get('response_time', 'N/A')}s\n"
            text += f"Content Length: {conn.get('content_length', 'N/A')} bytes\n"
        
        if 'waf_security' in self.results:
            text += f"""
══════════════════════════════════════════════════════════════════
🛡️  WAF SECURITY ANALYSIS
══════════════════════════════════════════════════════════════════
"""
            for attack_type, data in self.results['waf_security'].items():
                text += f"{attack_type.upper()}: {data['blocked']}/{data['total_tests']} blocked ({data['block_rate']}%)\n"
        
        if 'ddos_simulation' in self.results:
            text += f"""
══════════════════════════════════════════════════════════════════
🔥 DDOS SIMULATION RESULTS
══════════════════════════════════════════════════════════════════
"""
            ddos = self.results['ddos_simulation']
            text += f"Total Requests: {ddos['total_requests']}\n"
            text += f"Success Rate: {ddos['success_rate']}%\n"
            text += f"Average Response Time: {ddos['avg_response_time']}s\n"
            text += f"Requests per Second: {ddos['requests_per_second']}\n"
        
        text += f"""
══════════════════════════════════════════════════════════════════
📊 SECURITY RECOMMENDATIONS
══════════════════════════════════════════════════════════════════
"""
        
        # Recommandations basées sur les résultats
        recommendations = self._generate_recommendations()
        for rec in recommendations:
            text += f"• {rec}\n"
        
        text += f"""
══════════════════════════════════════════════════════════════════
Report generated by CloudWear Security Tester
Educational use only - Test responsibly
══════════════════════════════════════════════════════════════════
"""
        
        return text
    
    def _generate_recommendations(self):
        """Génère des recommandations de sécurité"""
        recommendations = []
        
        # Analyse des résultats de connectivité
        if 'connectivity' in self.results:
            conn = self.results['connectivity']
            if conn.get('status_code') == 200:
                recommendations.append("✅ Site accessible - Connexion HTTPS fonctionnelle")
            
            headers = conn.get('headers', {})
            if 'X-Frame-Options' not in headers:
                recommendations.append("⚠️  Ajouter l'en-tête X-Frame-Options pour prévenir le clickjacking")
            
            if 'Strict-Transport-Security' not in headers:
                recommendations.append("⚠️  Configurer HSTS (Strict-Transport-Security)")
        
        # Analyse WAF
        if 'waf_security' in self.results:
            waf_data = self.results['waf_security']
            overall_protection = sum(d['blocked'] for d in waf_data.values()) / sum(d['total_tests'] for d in waf_data.values()) * 100
            
            if overall_protection > 90:
                recommendations.append("✅ Excellent niveau de protection WAF")
            elif overall_protection > 70:
                recommendations.append("⚠️  Niveau de protection WAF modéré - Considérer des règles supplémentaires")
            else:
                recommendations.append("🚨 Niveau de protection WAF insuffisant - Révision urgente requise")
        
        # Analyse DDoS
        if 'ddos_simulation' in self.results:
            ddos = self.results['ddos_simulation']
            if ddos['success_rate'] < 50:
                recommendations.append("✅ Bonne résistance aux attaques de charge")
            else:
                recommendations.append("⚠️  Considérer une limitation de taux plus stricte")
        
        return recommendations

async def main():
    parser = argparse.ArgumentParser(description='CloudWear Security Testing Suite')
    parser.add_argument('--url', required=True, help='Target URL to test')
    parser.add_argument('--test', choices=['all', 'connectivity', 'waf', 'ddos', 'methods'], 
                       default='all', help='Type of test to run')
    parser.add_argument('--intensity', choices=['low', 'medium', 'high'], 
                       default='medium', help='DDoS test intensity')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    tester = CloudWearSecurityTester(args.url, args.verbose)
    tester.print_banner()
    
    # Exécution des tests selon le choix
    if args.test in ['all', 'connectivity']:
        success = await tester.test_basic_connectivity()
        if not success and args.test == 'connectivity':
            print("❌ Connectivity test failed. Stopping.")
            return
    
    if args.test in ['all', 'waf']:
        await tester.test_waf_security()
    
    if args.test in ['all', 'ddos']:
        await tester.test_ddos_simulation(args.intensity)
    
    if args.test in ['all', 'methods']:
        tester.test_http_methods()
    
    # Génération du rapport
    print("\n" + "="*70)
    json_report, text_report = tester.generate_report()
    
    print(f"""
🎯 Test Summary:
   • Tests completed successfully
   • Results saved to {json_report} and {text_report}
   • Review CloudWatch metrics for additional insights
   • Monitor WAF logs for blocked requests
    
⚠️  Remember: This is for educational testing only!
""")

if __name__ == "__main__":
    asyncio.run(main())
