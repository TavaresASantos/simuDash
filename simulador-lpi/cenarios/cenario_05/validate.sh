#!/bin/bash
# Conta quantos arquivos com mais de 7 dias ainda existem
LOGS_ANTIGOS=$(find /var/log/app_logs -type f -name "*.log" -mtime +7 2>/dev/null | wc -l)

if [ "$LOGS_ANTIGOS" -eq 0 ] && [ -f /var/log/app_logs/app_atual.log ]; then
    exit 0
else
    exit 1
fi