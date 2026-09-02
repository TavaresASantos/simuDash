#!/bin/bash
# Remove a rota default se ela existir para simular a queda
ip route del default 2>/dev/null || true
echo "Rota padrão removida."