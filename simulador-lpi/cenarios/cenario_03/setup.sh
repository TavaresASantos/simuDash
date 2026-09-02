#!/bin/bash
mkdir -p /root/.hidden_backup
touch /root/.hidden_backup/.key_lost.pem
echo "-----BEGIN RSA PRIVATE KEY-----" > /root/.hidden_backup/.key_lost.pem
echo "Chave movida para local oculto."