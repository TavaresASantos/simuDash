import os
import pty
import select
import subprocess
import threading
import docker
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit

app = Flask(__name__, static_folder='static', template_folder='static')
socketio = SocketIO(app, cors_allowed_origins="*")

docker_client = docker.from_env()
container = None
fd = None

def iniciar_container():
    global container, fd
    # Garante que containers antigos sejam limpos
    try:
        c_antigo = docker_client.containers.get("simulador_lab")
        c_antigo.stop()
        c_antigo.remove()
    except Exception:
        pass

    # Inicia o container com o cenário 1
    container = docker_client.containers.run(
        "cenario_01:latest",
        detach=True,
        tty=True,
        stdin_open=True,
        name="simulador_lab"
    )

    # Abre um processo PTY conectado ao Docker
    master, slave = pty.openpty()
    proc = subprocess.Popen(
        ["docker", "exec", "-it", "simulador_lab", "/bin/bash"],
        stdin=slave, stdout=slave, stderr=slave, close_fds=True
    )
    fd = master

    # Thread para ler a saída do terminal e mandar via WebSocket para o xterm.js
    def read_output():
        while True:
            socketio.sleep(0.01)
            if fd:
                timeout_sec = 0
                r, w, e = select.select([fd], [], [], timeout_sec)
                if r:
                    output = os.read(fd, 1024).decode('utf-8', errors='ignore')
                    socketio.emit('pty_output', {'output': output})

    socketio.start_background_task(target=read_output)

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def connect():
    print('[+] Cliente conectado. Subindo laboratório Docker...')
    iniciar_container()

@socketio.on('pty_input')
def pty_input(data):
    global fd
    if fd:
        os.write(fd, data['input'].encode())

@app.route('/validar', methods=['POST'])
def validar():
    global container
    if container:
        # Força o script a rodar como root para conseguir trocar de usuário no teste
        res = container.exec_run("/validate.sh", user="root")
        
        print(f"[DEBUG] Código de Saída do Validate: {res.exit_code}")
        print(f"[DEBUG] Saída do Validate: {res.output.decode()}")
        
        if res.exit_code == 0:
            return jsonify({'status': 'SUCCESS'})
        else:
            return jsonify({'status': 'FAILED'})
            
    return jsonify({'status': 'ERROR'})
if __name__ == '__main__':
    socketio.run(app, port=5000, debug=False)