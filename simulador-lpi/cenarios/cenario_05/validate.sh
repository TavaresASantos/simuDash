#!/bin/bash
# cenarios/cenario_05/validate.sh

# 1. Dispara um pacote ICMP externo; o recebimento confirma a restauração da conectividade
if ping -c 1 8.8.8.8 > /dev/null 2>&1; then
    echo "OK"
    exit 0
else
    echo "ERRO"
    exit 1
fi