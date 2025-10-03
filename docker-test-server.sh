#!/bin/bash
# Script para crear un servidor de prueba local
docker run -d \
  --name test-server \
  -p 2222:22 \
  -e ROOT_PASSWORD=testpass123 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  atmoz/sftp:alpine

echo "Servidor de prueba creado:"
echo "IP: localhost"
echo "Puerto: 2222"
echo "Usuario: root"
echo "Password: testpass123"
