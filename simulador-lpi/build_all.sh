#!/bin/bash

echo "Iniciando o build de todos os cenários LPI..."

# Navega por todas as pastas dentro de cenarios/
for dir in cenarios/cenario_*/; do
    # Remove a barra no final e pega só o nome da pasta (ex: cenario_01)
    cenario_nome=$(basename "$dir")
    
    echo "---------------------------------------------------"
    echo " Construindo imagem: $cenario_nome:latest..."
    echo "---------------------------------------------------"
    
    # Roda o docker build apontando para o diretório
    docker build -t "$cenario_nome:latest" "$dir"
done

echo "Todos os laboratórios foram construídos com sucesso!"