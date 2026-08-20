const socket = io();
let term = null;
let fitAddon = null;
let score = 1000;

function atualizarPlacar() {
    document.getElementById('global-score').innerText = score + " PTS";
}

function abrirDesafio(idCenario) {
    // Esconde a Home e exibe a tela do Desafio
    document.getElementById('view-home').style.display = 'none';
    document.getElementById('view-challenge').style.display = 'flex';

    // Inicializa o xterm.js na primeira vez que abre o desafio
    if (!term) {
        term = new Terminal({
            cursorBlink: true,
            theme: { background: '#000000', foreground: '#ffffff' }
        });
        fitAddon = new FitAddon.FitAddon();
        term.loadAddon(fitAddon);
        term.open(document.getElementById('terminal-container'));
        fitAddon.fit();

        term.onData(data => {
            socket.emit('pty_input', { input: data });
        });

        socket.on('pty_output', data => {
            term.write(data.output);
        });
    } else {
        setTimeout(() => fitAddon.fit(), 200);
    }
}

function voltarHome() {
    document.getElementById('view-challenge').style.display = 'none';
    document.getElementById('view-home').style.display = 'flex';
}

function pedirDica() {
    if (score >= 100) {
        score -= 100;
        atualizarPlacar();
        alert("DICA LPI: Use o comando 'sudo chmod 644 /var/log/app/output.log' para liberar acesso de leitura aos demais usuários.");
    } else {
        alert("Pontos insuficientes para pedir dica!");
    }
}

function validarSolucao() {
    fetch('/validar', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            const resDiv = document.getElementById('result-msg');
            resDiv.style.display = 'block';
            if (data.status === 'SUCCESS') {
                resDiv.style.backgroundColor = '#008000';
                resDiv.style.color = '#ffffff';
                resDiv.innerHTML = '🎉 PARABÉNS! Incidente resolvido com sucesso!';
            } else {
                resDiv.style.backgroundColor = '#800000';
                resDiv.style.color = '#ffffff';
                resDiv.innerHTML = '❌ FALHA! O usuário ainda não tem permissão de leitura.';
            }
        });
}