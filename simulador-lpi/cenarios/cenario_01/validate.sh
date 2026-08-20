#!/bin/bash
# cenarios/cenario_01/validate.sh

# Executa o teste de leitura explicitamente na pele do usuário 'developer'
if sudo -u developer cat /var/log/app/output.log > /dev/null 2>&1; then
    echo "OK"
    exit 0   # Retorno 0 = Sucesso
else
    echo "ERRO"
    exit 1   # Retorno 1 = Falha
fi