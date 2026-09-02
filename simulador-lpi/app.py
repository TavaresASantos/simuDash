import os
import pty
import select
import subprocess
import docker
import struct
import fcntl
import termios
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO

app = Flask(__name__, static_folder='static', template_folder='static')
socketio = SocketIO(app, cors_allowed_origins="*")

docker_client = docker.from_env()
container = None
fd = None

# ==========================================
# 1. ESTADO E GAMIFICAÇÃO (LORE)
# ==========================================
ESTADO = {
    "nivel_atual": 1,
    "pontuacao": 1000,
    "dica_atual": 0,
    "cenarios": {
        1: {
            "imagem": "cenario_01:latest",
            "titulo": "Quest 01: Acesso Negado (LPI 5.3)",
            "contexto": "Você assumiu o plantão e a aplicação principal caiu. O time de desenvolvimento relatou que o sistema não consegue ler o próprio arquivo de log.\n\n[Missão] O SLA está correndo! Restaure a permissão de leitura do arquivo /var/log/app.log para que a aplicação volte a funcionar.",
            "dicas": [
                {"texto": "Use 'ls -la /var/log/' para investigar as permissões atuais do arquivo app.log. Repare nos hífens '---'.", "custo": 50},
                {"texto": "O arquivo perdeu todas as permissões. Use 'chmod +r /var/log/app.log' ou 'chmod 400 /var/log/app.log' para liberar a leitura.", "custo": 100}
            ]
        },
        2: {
            "imagem": "cenario_02:latest", 
            "titulo": "Quest 02: O Devorador de CPU (LPI 4.3)",
            "contexto": "Alerta vermelho: Um processo em loop infinito está consumindo excessivamente os recursos de CPU do ambiente e vai causar um travamento em breve.\n\n[Missão] Inspecione os processos ativos, localize o script ofensor e neutralize-o imediatamente.",
            "dicas": [
                {"texto": "Use 'htop', 'top' ou 'ps aux' para listar os processos ativos.", "custo": 50},
                {"texto": "O processo problemático se chama 'loop_infinito.sh'. Use 'pgrep -f loop_infinito' para achar o PID e depois 'kill -9 <PID>' para matá-lo.", "custo": 100}
            ]
        },
        3: {
            "imagem": "cenario_03:latest", 
            "titulo": "Quest 03: A Chave Perdida (LPI 2.3 e 2.4)",
            "contexto": "A pipeline travou! Uma chave privada SSH (key.pem) foi acidentalmente movida para um diretório oculto dentro da home do root.\n\n[Missão] Encontre o diretório oculto, localize a chave e mova-a de volta para o caminho original: /root/key.pem",
            "dicas": [
                {"texto": "Diretórios ocultos no Linux começam com um ponto (.). Use 'ls -la /root' para listá-os ou 'find /root -name key.pem' para buscar diretamente.", "custo": 50},
                {"texto": "A chave está em /root/.hidden/. Use 'mv /root/.hidden/key.pem /root/key.pem' para restaurá-la ao local correto.", "custo": 100}
            ]
        },
        4: {
            "imagem": "cenario_04:latest", 
            "titulo": "Quest 04: Apagão de Roteamento (LPI 4.4)",
            "contexto": "Isolamento total! O ambiente perdeu a conectividade externa devido à remoção acidental da rota padrão da tabela de roteamento.\n\n[Missão] Inspecione a rede e restaure a rota padrão apontando para o gateway da rede Docker (172.17.0.1).",
            "dicas": [
                {"texto": "Execute 'ip route' para verificar as rotas ativas. Você notará que a linha 'default' desapareceu.", "custo": 50},
                {"texto": "Para adicionar a rota padrão novamente, o comando é: 'ip route add default via 172.17.0.1'. Teste conectividade com 'ping 8.8.8.8'.", "custo": 100}
            ]
        },
        5: {
            "imagem": "cenario_05:latest", 
            "titulo": "Quest 05: Faxina de Logs (LPI 3.3)",
            "contexto": "O disco está quase cheio! Arquivos de log antigos estão se acumulando em /var/log/app_logs/ devido à ausência de uma rotina de limpeza.\n\n[Missão] Crie um script Bash ou execute um comando que exclua APENAS os arquivos .log que tenham mais de 7 dias, preservando os logs recentes.",
            "dicas": [
                {"texto": "O comando 'find' é perfeito para isso. Use os parâmetros '-type f' (arquivo), '-name \"*.log\"' (extensão) e '-mtime +7' (mais de 7 dias).", "custo": 50},
                {"texto": "A solução em uma linha é: 'find /var/log/app_logs -type f -name \"*.log\" -mtime +7 -exec rm {} \\;' ou usando xargs.", "custo": 100}
            ]
        }
    }
}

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
        c_antigo.stop(timeout=1)
        c_antigo.remove(force=True)
    except Exception:
        pass

    imagem_alvo = ESTADO["cenarios"][nivel]["imagem"]
    pasta_cenario = f"cenarios/cenario_0{nivel}"
    
    # Lazy Loading: Se a imagem não existir, faz o build na hora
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
        ["docker", "exec", "-it", "-e", "TERM=xterm-256color", "simulador_lab", "/bin/bash"],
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

# Exemplo de como a rota /validar deve retornar a pontuação
@app.route('/validar', methods=['POST'])
def validar():
    global container
    if container:
        res = container.exec_run("/validate.sh", user="root")
        
        if res.exit_code == 0:
            # Acertou! Podemos bonificar o usuário (ex: +200 pontos por cenário concluído)
            ESTADO["pontuacao"] += 200
            
            if ESTADO["nivel_atual"] < len(ESTADO["cenarios"]):
                ESTADO["nivel_atual"] += 1
                ESTADO["dica_atual"] = 0
                return jsonify({
                    'status': 'SUCCESS', 
                    'proximo_nivel': ESTADO["nivel_atual"],
                    'pontuacao_atual': ESTADO["pontuacao"] # Envia a pontuação atualizada
                })
            else:
                return jsonify({
                    'status': 'WIN', 
                    'mensagem': 'Parabéns!',
                    'pontuacao_final': ESTADO["pontuacao"] # Envia a pontuação final
                })
        else:
            # Errou: aplica penalidade de 50 pontos
            ESTADO["pontuacao"] = max(0, ESTADO["pontuacao"] - 50)
            return jsonify({
                'status': 'FAILED', 
                'nova_pontuacao': ESTADO["pontuacao"] # Envia a pontuação penalizada
            })
    return jsonify({'status': 'ERROR'})

@app.route('/proximo_cenario', methods=['POST'])
def proximo_cenario():
    iniciar_container(ESTADO["nivel_atual"])
    return jsonify({'status': 'OK'})

# ==========================================
# 4. WEBSOCKETS (XTERM.JS)
# ==========================================
@socketio.on('connect')
def connect(auth=None):
    # Aceita o argumento auth enviado pelo Socket.IO para evitar o TypeError
    iniciar_container(ESTADO["nivel_atual"])

@socketio.on('pty_input')
def pty_input(data):
    global fd
    if fd:
        os.write(fd, data['input'].encode())

# A ROTA ABAIXO É O QUE PERMITE O NANO FUNCIONAR DIREITO!
@socketio.on('resize')
def pty_resize(data):
    global fd
    if fd:
        rows = data['rows']
        cols = data['cols']
        winsize = struct.pack("HHHH", rows, cols, 0, 0)
        fcntl.ioctl(fd, termios.TIOCSWINSZ, winsize)

if __name__ == '__main__':
    socketio.run(app, port=5000, debug=False)