#!/bin/bash

# =============================================================================
# CloudWear Security Project - EC2 User Data Script
# Script d'initialisation pour l'instance EC2 de test de sécurité
# =============================================================================

# Mise à jour du système
apt-get update -y
apt-get upgrade -y

# Installation des outils de base
apt-get install -y \
    curl \
    wget \
    htop \
    jq \
    unzip \
    git \
    python3 \
    python3-pip \
    apache2-utils \
    nmap \
    tcpdump \
    netcat \
    stress-ng

# Installation d'AWS CLI v2
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
./aws/install
rm -rf aws awscliv2.zip

# Configuration de l'utilisateur ubuntu
sudo -u ubuntu bash << 'EOF'
cd /home/ubuntu

# Création du répertoire pour les scripts
mkdir -p /home/ubuntu/security-tests
mkdir -p /home/ubuntu/logs

# Création du script de test de charge simple
cat > /home/ubuntu/security-tests/load_test.sh << 'SCRIPT_END'
#!/bin/bash

# =============================================================================
# CloudWear - Script de Test de Charge (Simulation DDoS)
# ATTENTION: Utilisation pédagogique uniquement !
# =============================================================================

TARGET_URL="${cloudfront_domain}"
REQUESTS_COUNT=100
CONCURRENT_USERS=10
DELAY_SECONDS=0.1

echo "======================================================================"
echo "🔥 CloudWear Security Load Test"
echo "======================================================================"
echo "Target: https://$TARGET_URL"
echo "Requests: $REQUESTS_COUNT per thread"
echo "Concurrent threads: $CONCURRENT_USERS"
echo "======================================================================"
echo ""

# Test avec curl en parallèle
echo "🚀 Starting load test..."
start_time=$(date +%s)

for i in $(seq 1 $CONCURRENT_USERS); do
    {
        echo "Thread $i started"
        for j in $(seq 1 $REQUESTS_COUNT); do
            curl -s -o /dev/null -w "%{http_code} %{time_total}s\n" \
                "https://$TARGET_URL" >> /home/ubuntu/logs/load_test_thread_$i.log 2>&1
            sleep $DELAY_SECONDS
        done
        echo "Thread $i completed"
    } &
done

# Attendre que tous les threads se terminent
wait

end_time=$(date +%s)
duration=$((end_time - start_time))

echo ""
echo "✅ Load test completed in $duration seconds"
echo "📊 Check logs in /home/ubuntu/logs/"
echo ""

# Analyse rapide des résultats
echo "📈 Quick analysis:"
total_requests=0
error_4xx=0
error_5xx=0

for log_file in /home/ubuntu/logs/load_test_thread_*.log; do
    if [ -f "$log_file" ]; then
        requests=$(wc -l < "$log_file")
        total_requests=$((total_requests + requests))
        
        errors_4xx=$(grep -c "^4" "$log_file" || echo "0")
        errors_5xx=$(grep -c "^5" "$log_file" || echo "0")
        
        error_4xx=$((error_4xx + errors_4xx))
        error_5xx=$((error_5xx + errors_5xx))
    fi
done

echo "  Total requests: $total_requests"
echo "  4xx errors: $error_4xx"
echo "  5xx errors: $error_5xx"
echo "  Success rate: $(( (total_requests - error_4xx - error_5xx) * 100 / total_requests ))%"
echo ""
SCRIPT_END

chmod +x /home/ubuntu/security-tests/load_test.sh

# Script de test WAF
cat > /home/ubuntu/security-tests/waf_test.sh << 'SCRIPT_END'
#!/bin/bash

# =============================================================================
# CloudWear - Script de Test WAF
# Test des règles de sécurité WAF
# =============================================================================

TARGET_URL="${cloudfront_domain}"

echo "======================================================================"
echo "🛡️  CloudWear WAF Security Test"
echo "======================================================================"
echo "Target: https://$TARGET_URL"
echo "Testing WAF rules..."
echo "======================================================================"
echo ""

# Test 1: Requête normale
echo "✅ Test 1: Normal request"
curl -s -o /dev/null -w "Status: %{http_code} | Time: %{time_total}s\n" \
    "https://$TARGET_URL"

# Test 2: Tentative d'injection SQL (sera bloquée par WAF)
echo "🚨 Test 2: SQL Injection attempt"
curl -s -o /dev/null -w "Status: %{http_code} | Time: %{time_total}s\n" \
    "https://$TARGET_URL?id=1' OR '1'='1"

# Test 3: Tentative de XSS (sera bloquée par WAF)
echo "🚨 Test 3: XSS attempt"
curl -s -o /dev/null -w "Status: %{http_code} | Time: %{time_total}s\n" \
    "https://$TARGET_URL?search=<script>alert('xss')</script>"

# Test 4: User-Agent suspect
echo "🚨 Test 4: Suspicious User-Agent"
curl -s -o /dev/null -w "Status: %{http_code} | Time: %{time_total}s\n" \
    -H "User-Agent: sqlmap/1.0" \
    "https://$TARGET_URL"

# Test 5: Requête avec payload suspect
echo "🚨 Test 5: Suspicious payload"
curl -s -o /dev/null -w "Status: %{http_code} | Time: %{time_total}s\n" \
    -d "username=admin&password=../../../etc/passwd" \
    "https://$TARGET_URL"

echo ""
echo "✅ WAF tests completed"
echo "   403 responses indicate WAF is working correctly"
echo ""
SCRIPT_END

chmod +x /home/ubuntu/security-tests/waf_test.sh

# Script de monitoring simple
cat > /home/ubuntu/security-tests/monitor.sh << 'SCRIPT_END'
#!/bin/bash

# =============================================================================
# CloudWear - Monitoring Script
# Surveillance en temps réel des métriques
# =============================================================================

TARGET_URL="${cloudfront_domain}"

echo "======================================================================"
echo "📊 CloudWear Real-time Monitoring"
echo "======================================================================"
echo "Target: https://$TARGET_URL"
echo "Press Ctrl+C to stop"
echo "======================================================================"
echo ""

# Fonction de monitoring en boucle
monitor_loop() {
    local counter=1
    while true; do
        timestamp=$(date "+%Y-%m-%d %H:%M:%S")
        
        # Test de connectivité
        response=$(curl -s -o /dev/null -w "%{http_code},%{time_total}" "https://$TARGET_URL")
        status_code=$(echo $response | cut -d',' -f1)
        response_time=$(echo $response | cut -d',' -f2)
        
        # Colorisation basée sur le status code
        if [ "$status_code" = "200" ]; then
            color="\033[32m" # Vert
        elif [ "${status_code:0:1}" = "4" ]; then
            color="\033[33m" # Jaune
        elif [ "${status_code:0:1}" = "5" ]; then
            color="\033[31m" # Rouge
        else
            color="\033[36m" # Cyan
        fi
        
        printf "[$timestamp] Request #%03d | Status: ${color}%s\033[0m | Response Time: %.3fs\n" \
            $counter $status_code $response_time
        
        # Log dans un fichier
        echo "$timestamp,$counter,$status_code,$response_time" >> /home/ubuntu/logs/monitoring.log
        
        counter=$((counter + 1))
        sleep 5
    done
}

# Création des headers du fichier log
if [ ! -f /home/ubuntu/logs/monitoring.log ]; then
    echo "timestamp,request_number,status_code,response_time" > /home/ubuntu/logs/monitoring.log
fi

monitor_loop
SCRIPT_END

chmod +x /home/ubuntu/security-tests/monitor.sh

# Script de génération de rapport
cat > /home/ubuntu/security-tests/generate_report.sh << 'SCRIPT_END'
#!/bin/bash

# =============================================================================
# CloudWear - Générateur de Rapport de Sécurité
# =============================================================================

REPORT_FILE="/home/ubuntu/security_report_$(date +%Y%m%d_%H%M%S).txt"
TARGET_URL="${cloudfront_domain}"

echo "======================================================================"
echo "📋 Generating CloudWear Security Report"
echo "======================================================================"

cat > $REPORT_FILE << REPORT_HEADER
====================================================================
🛡️  CLOUDWEAR SECURITY ASSESSMENT REPORT
====================================================================
Generated: $(date)
Target: https://$TARGET_URL
Instance: $(curl -s http://169.254.169.254/latest/meta-data/instance-id)
Region: $(curl -s http://169.254.169.254/latest/meta-data/placement/region)
====================================================================

REPORT_HEADER

echo ""
echo "1. CONNECTIVITY TEST" >> $REPORT_FILE
echo "===================" >> $REPORT_FILE

# Test de connectivité de base
response=$(curl -s -o /dev/null -w "%{http_code},%{time_total},%{size_download}" "https://$TARGET_URL")
status=$(echo $response | cut -d',' -f1)
time=$(echo $response | cut -d',' -f2)
size=$(echo $response | cut -d',' -f3)

echo "Status Code: $status" >> $REPORT_FILE
echo "Response Time: ${time}s" >> $REPORT_FILE
echo "Content Size: ${size} bytes" >> $REPORT_FILE
echo "" >> $REPORT_FILE

echo "2. SSL/TLS SECURITY" >> $REPORT_FILE
echo "==================" >> $REPORT_FILE

# Test SSL avec openssl (si disponible)
if command -v openssl >/dev/null; then
    echo "Testing SSL configuration..." >> $REPORT_FILE
    timeout 10 openssl s_client -connect $TARGET_URL:443 -servername $TARGET_URL </dev/null 2>/dev/null | \
        grep -E "(Protocol|Cipher)" >> $REPORT_FILE
else
    echo "OpenSSL not available for detailed SSL testing" >> $REPORT_FILE
fi
echo "" >> $REPORT_FILE

echo "3. HTTP HEADERS ANALYSIS" >> $REPORT_FILE
echo "======================" >> $REPORT_FILE

curl -s -I "https://$TARGET_URL" | grep -E "(Server|X-|Cache-Control|Content-Security)" >> $REPORT_FILE || \
    echo "Standard headers detected" >> $REPORT_FILE
echo "" >> $REPORT_FILE

echo "4. PERFORMANCE METRICS" >> $REPORT_FILE
echo "=====================" >> $REPORT_FILE

# Test de performance avec 10 requêtes
echo "Running performance test (10 requests)..." >> $REPORT_FILE
total_time=0
min_time=999
max_time=0
success_count=0

for i in {1..10}; do
    response_time=$(curl -s -o /dev/null -w "%{time_total}" "https://$TARGET_URL")
    status=$(curl -s -o /dev/null -w "%{http_code}" "https://$TARGET_URL")
    
    if [ "$status" = "200" ]; then
        success_count=$((success_count + 1))
    fi
    
    total_time=$(echo "$total_time + $response_time" | bc -l 2>/dev/null || \
        python3 -c "print($total_time + $response_time)")
    
    if (( $(echo "$response_time < $min_time" | bc -l 2>/dev/null || \
        python3 -c "print($response_time < $min_time)") )); then
        min_time=$response_time
    fi
    
    if (( $(echo "$response_time > $max_time" | bc -l 2>/dev/null || \
        python3 -c "print($response_time > $max_time)") )); then
        max_time=$response_time
    fi
done

avg_time=$(echo "scale=3; $total_time / 10" | bc -l 2>/dev/null || \
    python3 -c "print(round($total_time / 10, 3))")

echo "Success Rate: $success_count/10 ($(( success_count * 10 ))%)" >> $REPORT_FILE
echo "Average Response Time: ${avg_time}s" >> $REPORT_FILE
echo "Min Response Time: ${min_time}s" >> $REPORT_FILE
echo "Max Response Time: ${max_time}s" >> $REPORT_FILE
echo "" >> $REPORT_FILE

echo "5. SYSTEM INFORMATION" >> $REPORT_FILE
echo "====================" >> $REPORT_FILE
echo "Instance Type: $(curl -s http://169.254.169.254/latest/meta-data/instance-type)" >> $REPORT_FILE
echo "AMI ID: $(curl -s http://169.254.169.254/latest/meta-data/ami-id)" >> $REPORT_FILE
echo "Local IP: $(curl -s http://169.254.169.254/latest/meta-data/local-ipv4)" >> $REPORT_FILE
echo "Public IP: $(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)" >> $REPORT_FILE
echo "" >> $REPORT_FILE

echo "=====================================================================" >> $REPORT_FILE
echo "Report generated successfully: $REPORT_FILE"
echo ""
echo "📋 Security Report saved to: $REPORT_FILE"
echo ""
echo "To view: cat $REPORT_FILE"
echo ""

SCRIPT_END

chmod +x /home/ubuntu/security-tests/generate_report.sh

# Création d'un README pour l'utilisateur
cat > /home/ubuntu/README.txt << 'README_END'
====================================================================
🛡️  CloudWear Security Testing Instance
====================================================================

This EC2 instance is configured for security testing of the CloudWear
website infrastructure. All tools are for educational purposes only.

🚀 AVAILABLE SCRIPTS:
--------------------------------------------------------------------

1. Load Testing (DDoS simulation):
   ./security-tests/load_test.sh
   
   Simulates high traffic load to test WAF rate limiting and 
   CloudWatch alarms.

2. WAF Security Testing:
   ./security-tests/waf_test.sh
   
   Tests WAF rules with various attack patterns (SQL injection,
   XSS, etc.)

3. Real-time Monitoring:
   ./security-tests/monitor.sh
   
   Continuous monitoring of website availability and response times.

4. Security Report Generation:
   ./security-tests/generate_report.sh
   
   Generates comprehensive security assessment report.

📊 LOG FILES:
--------------------------------------------------------------------
All test results are stored in: ~/logs/

- monitoring.log: Continuous monitoring data (CSV format)
- load_test_thread_*.log: Load test results per thread
- security_report_*.txt: Generated security reports

🔍 MONITORING COMMANDS:
--------------------------------------------------------------------

# Check logs in real-time
tail -f ~/logs/monitoring.log

# View system resources
htop

# Network connections
netstat -tulpn

# Check website status
curl -I https://${cloudfront_domain}

⚠️  IMPORTANT NOTES:
--------------------------------------------------------------------
- All tests target: https://${cloudfront_domain}
- Tests are for educational purposes only
- WAF will block malicious requests (expected behavior)
- Monitor CloudWatch for alarms during load tests
- SSH access: ssh -i your-key.pem ubuntu@<public-ip>

📚 EXPECTED RESULTS:
--------------------------------------------------------------------
- Normal requests: HTTP 200
- Malicious requests: HTTP 403 (blocked by WAF)
- High load: May trigger CloudWatch alarms
- Rate limiting: HTTP 429 after threshold

====================================================================

Happy testing! 🚀

====================================================================
README_END

EOF

# Installation de BC calculator pour les calculs
apt-get install -y bc

# Configuration des permissions
chown -R ubuntu:ubuntu /home/ubuntu/security-tests
chown -R ubuntu:ubuntu /home/ubuntu/logs
chown ubuntu:ubuntu /home/ubuntu/README.txt

# Création d'un service systemd pour le monitoring automatique (optionnel)
cat > /etc/systemd/system/cloudwear-monitor.service << 'SERVICE_END'
[Unit]
Description=CloudWear Monitoring Service
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu
ExecStart=/home/ubuntu/security-tests/monitor.sh
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
SERVICE_END

# Activation du service (commenté par défaut)
# systemctl enable cloudwear-monitor
# systemctl start cloudwear-monitor

# Message de fin dans les logs système
echo "CloudWear Security Testing Instance initialized successfully" | logger -t cloudwear-init

# Affichage du message de bienvenue
cat > /etc/motd << 'MOTD_END'

====================================================================
🛡️  CloudWear Security Testing Instance
====================================================================

Welcome to the CloudWear security testing environment!

📋 Quick Start:
  - Read the guide: cat ~/README.txt
  - Start monitoring: ~/security-tests/monitor.sh
  - Run load test: ~/security-tests/load_test.sh
  - Generate report: ~/security-tests/generate_report.sh

🌐 Target Website: https://${cloudfront_domain}

⚠️  Educational Use Only - Do not test against unauthorized targets

====================================================================

MOTD_END

echo "User data script completed successfully" | logger -t cloudwear-init
