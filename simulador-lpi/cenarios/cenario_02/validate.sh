#!/bin/bash
# cenarios/cenario_02/validate.sh

# O teste checa a tabela de processos no kernel buscando o nome do ofensor
if pgrep bad_process > /dev/null 2>&1; then
    echo "ERRO"
    exit 1   # Falha: O processo ainda está rodando
else
    echo "OK"
    exit 0   # Sucesso: O processo não foi encontrado
fi