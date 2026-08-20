#!/bin/bash
# cenarios/cenario_04/validate.sh

# 1. Verifica de forma estrita se o arquivo foi restaurado para o caminho original esperado
if test -f /root/deploy_key.pem; then
    echo "OK"
    exit 0
else
    echo "ERRO"
    exit 1
fi