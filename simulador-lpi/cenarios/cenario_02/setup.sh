#!/bin/bash
cat << 'EOF' > /usr/bin/bad_process
#!/bin/bash
while true; do
    : 
done
EOF
chmod +x /usr/bin/bad_process
/usr/bin/bad_process &
echo "Processo bad_process iniciado em background."