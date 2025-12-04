#!/bin/bash
# Script de connexion SSH pour Windows PowerShell
# CloudWear Security Testing

echo "🚀 Connexion à l'instance CloudWear EC2..."
echo "IP: 3.236.83.139"
echo "Key: cloudwear-key-us-east-1.pem"
echo ""
echo "Commande SSH:"
echo "ssh -i cloudwear-key-us-east-1.pem ubuntu@3.236.83.139"
echo ""
echo "Une fois connecté, exécutez:"
echo "./test_site.sh"
