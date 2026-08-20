Aqui está a documentação oficial unificada do **SimuDash**, integrando o **Runbook de Resolução**, o **Mapeamento Curricular completo com o LPI Linux Essentials** e o **Gabarito de Respostas** de cada cenário.

---

# 📚 SimuDash: Manual Técnico, Mapeamento LPI e Runbook de Operações

Este documento consolida a arquitetura prática do **SimuDash**, alinhando rigorosamente cada desafio prático aos tópicos oficiais do exame **LPI Linux Essentials (Versão 1.6)** e fornecendo o gabarito operacional para troubleshooting.

---

## 🗺️ 1. Matriz de Mapeamento: SimuDash vs. LPI Linux Essentials

| Cenário | Tópico LPI | Capítulo / Objetivo de Estudo | Competência Avaliada |
| --- | --- | --- | --- |
| **Cenário 01** | Tópico 5

 | *Objective 5.3: Manage user and group permissions and file ownership*<br> | Permissões de arquivos (`chmod`), propriedade (`chown`), uso seguro do `sudo` e Princípio do Menor Privilégio.

 |
| **Cenário 02** | Tópico 3

 | *Objective 3.3: Manage running processes and system resources*<br> | Monitoramento de processos do kernel (`top`, `ps`), identificação de PIDs e gerenciamento de sinais (`kill`).

 |
| **Cenário 03** | Tópico 3

 | *Objective 3.1: Basic System Architecture and Services*<br> | Daemons de sistema, gerenciamento de serviços e ferramentas nativas de validação de sintaxe (`nginx -t`).

 |
| **Cenário 04** | Tópico 2

 | *Objective 2.3: Search for files and directories*<br> | Navegação na hierarquia FHS, manipulação de arquivos ocultos e uso avançado do comando `find`.

 |
| **Cenário 05** | Tópico 4

 | *Objective 4.4: Basic Network Configuration*<br> | Configuração fundamental de redes, análise de tabelas de roteamento (`ip route`) e testes ICMP (`ping`).

 |

---

## 🛠️ 2. Runbook e Gabarito de Resposta dos Cenários

### Cenário 01: O Silêncio dos Logs

* **Contexto (Lore SRE):** O Datadog parou de receber métricas de uma API e o usuário comum (`developer`) não tem acesso de leitura ao arquivo `/var/log/app/output.log`.


* **Gabarito de Resolução:**
1. Inspecione as permissões zeradas: `ls -l /var/log/app/output.log`

2. Conceda permissão de leitura via privilégios administrativos: `sudo chmod 644 /var/log/app/output.log`

3. Valide o acesso: `cat /var/log/app/output.log`




---

### Cenário 02: O Devorador de CPU

* **Contexto (Lore SRE):** Alerta de FinOps: um nó da nuvem atingiu 100% de uso de CPU devido a um processo zumbi em loop infinito (`bad_process`).


* **Gabarito de Resolução:**
1. Identifique o processo ofensor: `ps aux | grep bad_process`

2. Finalize o processo de forma forçada: `sudo killall bad_process` (ou `sudo kill -9 <PID>`)





---

### Cenário 03: Blackout no Load Balancer

* **Contexto (Lore SRE):** Erro 502 Bad Gateway no portal. O Nginx falhou ao reiniciar após um deploy corromper a configuração.


* **Gabarito de Resolução:**
1. Audite a sintaxe do serviço: `sudo nginx -t`

2. Edite o arquivo corrompido: `sudo nano /etc/nginx/nginx.conf` (corrigindo `sendfile onERRO;` para `sendfile on;`)


3. Inicie o serviço: `sudo service nginx start`




---

### Cenário 04: A Chave AWS Perdida

* **Contexto (Lore SRE):** A pipeline de CI/CD travou porque a chave PEM de deploy (`deploy_key.pem`) sumiu de `/root/`.


* **Gabarito de Resolução:**
1. Varra o sistema em busca da chave oculta: `sudo find /root -name "*.pem"`

2. Restaure o arquivo ao caminho original: `sudo mv /root/.hidden_backup/.key_lost.pem /root/deploy_key.pem`




---

### Cenário 05: Apagão de Roteamento

* **Contexto (Lore SRE):** O servidor perdeu o acesso à internet após um script de automação remover acidentalmente a rota padrão (gateway).


* **Gabarito de Resolução:**
1. Inspecione as rotas ativas: `ip route`

2. Recrie a rota padrão de saída: `sudo ip route add default via 172.17.0.1`

3. Confirme a conectividade: `ping -c 3 8.8.8.8`