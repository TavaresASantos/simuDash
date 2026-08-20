#!/bin/bash
# cenarios/cenario_01/setup.sh

# 1. Instala o sudo
apt-get update && apt-get install -y sudo

# 2. Cria a pasta com permissão de acesso/navegação
mkdir -p /var/log/app
chmod 755 /var/log/app

# 3. Cria o arquivo de log e remove todas as permissões
echo "SUCESSO: Log lido com precisao!" > /var/log/app/output.log
chmod 000 /var/log/app/output.log
chown root:root /var/log/app/output.log

# 4. Cria o usuário developer com sudoers
useradd -m -s /bin/bash developer
usermod -aG sudo developer
echo "developer ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers