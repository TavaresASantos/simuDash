#!/bin/bash
apt-get update && apt-get install -y sudo

# 1. CRIANDO A ESTRUTURA DO DESAFIO PRINCIPAL
mkdir -p /var/log/app
chmod 755 /var/log/app
echo "SUCESSO: Metric ingestion OK." > /var/log/app/output.log
chmod 000 /var/log/app/output.log
chown root:root /var/log/app/output.log

# 2. CRIANDO PASTAS DE "RUÍDO" E EXPLORAÇÃO
mkdir -p /opt/xpto/api/config
mkdir -p /opt/datadog/agent/logs
mkdir -p /var/www/html/public

# 3. POPULANDO COM ARQUIVOS FALSOS (LORE)
echo "DB_HOST=10.0.0.45\nDB_USER=admin\nDB_PASS=secret" > /opt/xpto/api/config/.env
echo "[INFO] Agent running. Forwarding metrics..." > /opt/datadog/agent/logs/agent.log
echo "<html><body><h1>xpto API Status: ONLINE</h1></body></html>" > /var/www/html/public/index.html

# Easter Egg FinOps! (O aluno pode encontrar usando o comando 'tree /opt')
echo "Relatório de Otimização SRE:" > /opt/xpto/finops_report.txt
echo "Meta atingida com sucesso! Reduzimos a indexação de logs no Datadog de 1.4 Bilhões para a nova meta de 2 Milhões." >> /opt/xpto/finops_report.txt

# 4. CONFIGURAÇÃO DE USUÁRIO
useradd -m -s /bin/bash developer
usermod -aG sudo developer
echo "developer ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

# 5. MENSAGENS AO LOGAR
echo "alias rm='echo \"[SRE_SHIELD] Magia bloqueada. Restaure, não destrua!\"'" >> /home/developer/.bashrc