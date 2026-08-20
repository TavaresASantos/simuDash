#!/bin/bash
# cenarios/cenario_03/validate.sh

# 1. Checa a integridade da sintaxe utilizando o utilitário nativo
if nginx -t > /dev/null 2>&1; then
    # 2. Se a sintaxe estiver correta, inicia o serviço para testar a resposta HTTP
    service nginx start > /dev/null 2>&1
    
    # 3. Faz uma requisição local validando se retorna HTTP 200 OK
    if curl -s -I http://localhost | grep -q "200 OK"; then
        echo "OK"
        exit 0
    fi
fi

echo "ERRO"
exit 1