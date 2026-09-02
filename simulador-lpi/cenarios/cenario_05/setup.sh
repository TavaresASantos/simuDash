#!/bin/bash
mkdir -p /var/log/app_logs
touch -d "15 days ago" /var/log/app_logs/app_error_velho.log
touch -d "10 days ago" /var/log/app_logs/app_acesso_velho.log
touch /var/log/app_logs/app_atual.log
echo "Logs gerados em /var/log/app_logs/"