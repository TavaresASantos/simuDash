#!/bin/bash
# Processo em loop infinito (CPU Hog)
echo -e '#!/bin/bash\nwhile true; do :; done' > /usr/bin/bad_process
chmod +x /usr/bin/bad_process

# Estrutura explorável de processos simulados e logs do sistema
mkdir -p /var/log/syslog_audit
mkdir -p /opt/monitoring/metrics
echo "[WARNING] CPU usage spike detected on core 0." > /var/log/syslog_audit/cpu_spike.log
echo "Node health: CRITICAL" > /opt/monitoring/metrics/cluster_status.json

# Easter Egg
echo "alias coffee='echo \"Preparando café expresso... Buff de foco ativado!\"'" >> /root/.bashrc