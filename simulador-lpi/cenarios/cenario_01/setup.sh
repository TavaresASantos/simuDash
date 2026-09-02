#!/bin/bash
mkdir -p /var/log/app
touch /var/log/app/output.log
echo "Log de inicializacao da aplicacao..." > /var/log/app/output.log
chmod 000 /var/log/app/output.log
echo "Log criado com sucesso (com falha de permissao)."