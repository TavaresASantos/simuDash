import os
import pty
import select
import subprocess
import docker
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO

app = Flask(__name__, static_folder='static', template_folder='static')
socketio = SocketIO(app, cors_allowed_origins="*")

docker_client = docker.from_env()
container = None
fd = None

# ==========================================
# 1. ESTADO E GAMIFICAÇÃO
# ==========================================
# [Substitua o bloco ESTADO no seu app.py atual por este]
# ==========================================
# 1. ESTADO E GAMIFICAÇÃO (LORE SRE)
# ==========================================
ESTADO = {
    "nivel_atual": 1,
    "pontuacao": 1000,
    "dica_atual": 0,
    "cenarios": {
        1: {
            "imagem": "cenario_01:latest",
            "titulo": "Quest 01: Incidente no Datadog",
            "contexto": "Você assumiu o plantão de infraestrutura da XptoEnterprise e notou que o Datadog parou de receber logs de uma API crítica.\n\nO time de desenvolvimento tentou investigar, mas relatou que perdeu acesso ao arquivo de saída no servidor.\n\n[Missão] O SLA está correndo! Encontre o que aconteceu com /var/log/app/output.log e restaure a permissão de leitura para o usuário 'developer'.",
            "dicas": [
                {"texto": "Use 'ls -la /var/log/app/' para investigar as permissões atuais. Repare nos hífens '---'.", "custo": 50},
                {"texto": "Como você não é o dono do arquivo, precisará usar 'sudo chmod 644 /var/log/app/output.log'.", "custo": 100}
            ]
        },
        2: {
            "imagem": "cenario_02:latest", 
            "titulo": "Quest 02: O Devorador de CPU",
            "contexto": "Alerta vermelho de FinOps: Um dos nossos nós da AWS disparou o alarme de 100% de uso de CPU! A latência da aplicação subiu e os clientes estão reclamando.\n\nParece que um processo zumbi entrou em loop infinito.\n\n[Missão] Inspecione os processos ativos, encontre o ofensor e neutralize-o antes que a máquina sofra um kernel panic.",
            "dicas": [
                {"texto": "Use 'htop' ou 'top' para listar os processos ativos ordenados por consumo de CPU.", "custo": 50},
                {"texto": "O processo problemático se chama 'bad_process'. Use 'sudo kill -9 <PID>' para finalizá-lo sumariamente.", "custo": 100}
            ]
        },
        3: {
            "imagem": "cenario_03:latest", 
            "titulo": "Quest 03: Blackout no Load Balancer",
            "contexto": "Os clientes estão recebendo erro 502 Bad Gateway no portal. O nosso proxy reverso Nginx falhou ao reiniciar após um deploy automatizado que corrompeu a configuração.\n\n[Missão] O tempo de inatividade está custando caro! Encontre e corrija o erro de sintaxe no arquivo de configuração do Nginx.",
            "dicas": [
                {"texto": "O Nginx possui uma flag de validação de sintaxe muito útil. Execute 'sudo nginx -t' para descobrir a linha exata do erro.", "custo": 50},
                {"texto": "Use 'nano /etc/nginx/nginx.conf', localize a string 'sendfile onERRO;' e corrija para 'sendfile on;'. Inicie o serviço com 'sudo service nginx start'.", "custo": 100}
            ]
        },
        4: {
            "imagem": "cenario_04:latest", 
            "titulo": "Quest 04: A Chave AWS Perdida",
            "contexto": "A pipeline de CI/CD travou completamente. A chave SSH pem necessária para realizar deploys de infraestrutura desapareceu do diretório padrão (/root/deploy_key.pem).\n\nAlguém moveu o arquivo sem querer durante uma manutenção noturna.\n\n[Missão] Explore os diretórios ocultos usando ferramentas de busca e mova a chave de volta para /root/deploy_key.pem.",
            "dicas": [
                {"texto": "Use o comando 'find /root -type f -name \"*.pem\"' para caçar qualquer arquivo com a extensão de chave.", "custo": 50},
                {"texto": "A chave está escondida. Use 'sudo mv /root/.hidden_backup/.key_lost.pem /root/deploy_key.pem' para restaurá-la ao local original.", "custo": 100}
            ]
        },
        5: {
            "imagem": "cenario_05:latest", 
            "titulo": "Quest 05: Apagão de Roteamento",
            "contexto": "Isolamento total! Um script de automação de rede rodou com parâmetros errados e agora o servidor de banco de dados perdeu acesso à internet. A rede local está operando, mas conexões externas falham.\n\n[Missão] Inspecione a tabela de roteamento do kernel e restaure a conectividade recriando a rota padrão (default gateway).",
            "dicas": [
                {"texto": "Execute 'ip route' para verificar as rotas ativas. Você notará que a linha 'default via ...' não existe.", "custo": 50},
                {"texto": "Para adicionar a rota padrão novamente, o comando é: 'sudo ip route add default via 172.17.0.1'. Teste com 'ping 8.8.8.8'.", "custo": 100}
            ]
        }
    }
}

# [Adicione esta nova rota no final das rotas HTTP, perto do /proximo_cenario]
@app.route('/reiniciar_cenario', methods=['POST'])
def reiniciar_cenario():
    # Rota chamada pelo JavaScript quando o tempo de 10 minutos se esgota
    ESTADO["pontuacao"] = max(0, ESTADO["pontuacao"] - 100) # Penalidade pesada por violar o SLA
    iniciar_container(ESTADO["nivel_atual"])
    return jsonify({'status': 'OK', 'nova_pontuacao': ESTADO["pontuacao"]})

# ==========================================
# 2. ORQUESTRAÇÃO DOCKER
# ==========================================
def iniciar_container(nivel):
    global container, fd
    
    try:
        c_antigo = docker_client.containers.get("simulador_lab")
        c_antigo.stop()
        c_antigo.remove()
    except Exception:
        pass

    imagem_alvo = ESTADO["cenarios"][nivel]["imagem"]
    pasta_cenario = f"cenarios/cenario_0{nivel}"
    
    # Lazy Loading: Se a imagem não existir, faz o build na hora!
    try:
        docker_client.images.get(imagem_alvo)
    except docker.errors.ImageNotFound:
        print(f"[*] Imagem {imagem_alvo} ausente. Iniciando build automático...")
        try:
            docker_client.images.build(path=pasta_cenario, tag=imagem_alvo, rm=True)
            print(f"[+] Build da {imagem_alvo} concluído!")
        except Exception as e:
            print(f"[!] Erro no build: {e}")
            return

    print(f"[+] Provisionando nível {nivel} com a imagem {imagem_alvo}")
    container = docker_client.containers.run(
        imagem_alvo, detach=True, tty=True, stdin_open=True,
        name="simulador_lab", cap_add=["NET_ADMIN"]
    )

    master, slave = pty.openpty()
    proc = subprocess.Popen(
        ["docker", "exec", "-it", "simulador_lab", "/bin/bash"],
        stdin=slave, stdout=slave, stderr=slave, close_fds=True
    )
    fd = master

    def read_output():
        while True:
            socketio.sleep(0.01)
            if fd:
                timeout_sec = 0
                r, w, e = select.select([fd], [], [], timeout_sec)
                if r:
                    try:
                        output = os.read(fd, 1024).decode('utf-8', errors='ignore')
                        socketio.emit('pty_output', {'output': output})
                    except OSError:
                        break 

    socketio.start_background_task(target=read_output)

# ==========================================
# 3. ROTAS FLASK (HTTP API)
# ==========================================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/status_atual', methods=['GET'])
def status_atual():
    nivel = ESTADO["nivel_atual"]
    cenario = ESTADO["cenarios"][nivel]
    return jsonify({
        "nivel": nivel,
        "titulo": cenario["titulo"],
        "contexto": cenario["contexto"],
        "pontuacao": ESTADO["pontuacao"],
        "dica_atual": ESTADO["dica_atual"],
        "total_dicas": len(cenario["dicas"])
    })

@app.route('/pedir_dica', methods=['POST'])
def pedir_dica():
    nivel = ESTADO["nivel_atual"]
    cenario = ESTADO["cenarios"][nivel]
    
    if ESTADO["dica_atual"] < len(cenario["dicas"]):
        dica_info = cenario["dicas"][ESTADO["dica_atual"]]
        if ESTADO["pontuacao"] >= dica_info["custo"]:
            ESTADO["pontuacao"] -= dica_info["custo"]
            ESTADO["dica_atual"] += 1
            return jsonify({"status": "OK", "texto": dica_info["texto"], "nova_pontuacao": ESTADO["pontuacao"]})
        else:
            return jsonify({"status": "NO_FUNDS", "mensagem": "Pontos insuficientes."})
    return jsonify({"status": "MAX_HINTS", "mensagem": "Todas as dicas já foram usadas."})

@app.route('/validar', methods=['POST'])
def validar():
    global container
    if container:
        res = container.exec_run("/validate.sh", user="root")
        if res.exit_code == 0:
            if ESTADO["nivel_atual"] < len(ESTADO["cenarios"]):
                ESTADO["nivel_atual"] += 1
                ESTADO["dica_atual"] = 0 # Reseta dicas pro prox nivel
                return jsonify({'status': 'SUCCESS', 'proximo_nivel': ESTADO["nivel_atual"]})
            else:
                return jsonify({'status': 'WIN', 'mensagem': 'Parabéns! Você salvou a infraestrutura.'})
        else:
            ESTADO["pontuacao"] = max(0, ESTADO["pontuacao"] - 50) # Penalidade de erro
            return jsonify({'status': 'FAILED', 'nova_pontuacao': ESTADO["pontuacao"]})
    return jsonify({'status': 'ERROR'})

@app.route('/proximo_cenario', methods=['POST'])
def proximo_cenario():
    iniciar_container(ESTADO["nivel_atual"])
    return jsonify({'status': 'OK'})

# ==========================================
# 4. WEBSOCKETS (XTERM.JS)
# ==========================================
@socketio.on('connect')
def connect():
    iniciar_container(ESTADO["nivel_atual"])

@socketio.on('pty_input')
def pty_input(data):
    global fd
    if fd:
        os.write(fd, data['input'].encode())

if __name__ == '__main__':
    socketio.run(app, port=5000, debug=False)