#!/bin/bash
# Quebrando o Nginx propositalmente
sed -i 's/sendfile on;/sendfile onERRO;/' /etc/nginx/nginx.conf

# Criando pastas exploráveis de sites e rotas antigas
mkdir -p /var/www/vhosts/legacy
mkdir -p /var/www/vhosts/api
echo "Legacy site deprecated." > /var/www/vhosts/legacy/index.html
echo "API v1 active." > /var/www/vhosts/api/status.txt

# Easter Egg de Alerta no MOTD
echo "=================================================" > /etc/motd
echo "  [SRE-OPS] Alerta de Deploy Falho no Nginx" >> /etc/motd
echo "  Investigue o arquivo de configuração principal." >> /etc/motd
echo "=================================================" >> /etc/motd
echo "cat /etc/motd" >> /root/.bashrc