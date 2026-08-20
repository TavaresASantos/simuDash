#!/bin/bash
mkdir -p /root/.hidden_backup
echo "CHAVE_PRIVADA_SUPER_SECRETA_XPTO" > /root/.hidden_backup/.key_lost.pem

# Pastas de ruído para testes de busca (find)
mkdir -p /root/infra/backups/old
mkdir -p /root/infra/terraform/modules
echo "Terraform state config placeholder" > /root/infra/terraform/main.tf
echo "Backup vazio" > /root/infra/backups/old/data.bak

# Easter Egg do Mapa do Tesouro
echo "Se você procura a chave perdida, olhe nas sombras dos arquivos ocultos (iniciados por ponto)." > /root/mapa_do_tesouro.txt