#!/bin/bash
# Pastas de ruído de rede e configurações estáticas
mkdir -p /etc/network/interfaces.d
mkdir -p /var/log/network
echo "auto eth0\niface eth0 inet dhcp" > /etc/network/interfaces.d/eth0.cfg
echo "[NET] Interface up. Gateway unreachable." > /var/log/network/gateway.log

# Easter Egg
echo "alias ping_google='echo \"Tentando rota externa... Sem saída!\"; ping -c 1 8.8.8.8'" >> /root/.bashrc
exit 0