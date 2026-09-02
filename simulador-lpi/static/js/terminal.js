const socket = io();
let term = null;
let fitAddon = null;

// Variáveis globais do Cronômetro / SLA
let tempoRestante = 600; // 10 minutos em segundos
let timerInterval = null;

document.addEventListener('DOMContentLoaded', () => {
    carregarStatusAtual();
});

// =====================================
// 1. SISTEMA DE CRONÔMETRO E SLA
// =====================================
function iniciarTimer() {
    clearInterval(timerInterval);
    tempoRestante = 600;
    atualizarDisplayTimer();
    
    timerInterval = setInterval(() => {
        tempoRestante--;
        atualizarDisplayTimer();
        
        if (tempoRestante <= 0) {
            clearInterval(timerInterval);
            estourouTempo();
        }
    }, 1000);
}

function atualizarDisplayTimer() {
    const m = Math.floor(tempoRestante / 60).toString().padStart(2, '0');
    const s = (tempoRestante % 60).toString().padStart(2, '0');
    const display = document.getElementById('timer-display');
    
    if (display) {
        display.innerText = `${m}:${s}`;
        
        // Alerta visual quando faltar menos de 2 minutos
        if (tempoRestante <= 120) {
            display.style.color = '#ff0000';
            display.style.animation = 'blink 1s infinite';
        } else {
            display.style.color = '#da3633';
            display.style.animation = 'none';
        }
    }
}

function estourouTempo() {
    alert(" TEMPO ESGOTADO! O SLA foi violado e a aplicação principal caiu.\n\nA máquina será reiniciada para você tentar novamente.");
    fetch('/reiniciar_cenario', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            if (data.nova_pontuacao !== undefined) {
                document.getElementById('global-score').innerText = data.nova_pontuacao + " PTS";
            }
            if (term) { 
                term.clear(); 
                term.focus(); 
            }
            iniciarTimer();
        });
}

// =====================================
// 2. GERENCIAMENTO DE ESTADO E TELAS
// =====================================
function carregarStatusAtual() {
    fetch('/status_atual')
        .then(res => res.json())
        .then(data => {
            if (data.pontuacao !== undefined) {
                document.getElementById('global-score').innerText = data.pontuacao + " PTS";
            }
            document.getElementById('inbox-title').innerHTML = `<b>[CRÍTICO] ${data.titulo}</b>`;
            document.getElementById('inbox-subject').innerText = `Incidente #${data.nivel} Detectado`;
            document.getElementById('inbox-desc').innerHTML = data.contexto.replace(/\n/g, '<br>');
            document.getElementById('challenge-title').innerText = data.titulo;
            document.getElementById('challenge-desc').innerHTML = data.contexto.replace(/\n/g, '<br>');
        });
}

function abrirDesafio() {
    document.getElementById('view-home').style.display = 'none';
    document.getElementById('view-challenge').style.display = 'flex';

    if (!term) {
        term = new Terminal({ 
            cursorBlink: true, 
            theme: { background: '#1e1e1e', foreground: '#ffffff' } 
        });
        
        fitAddon = new FitAddon.FitAddon();
        term.loadAddon(fitAddon);
        term.open(document.getElementById('terminal-container'));
        
        setTimeout(() => {
            fitAddon.fit();
        }, 50);

        term.onData(data => socket.emit('pty_input', { input: data }));
        socket.on('pty_output', data => term.write(data.output));

        term.onResize(size => {
            socket.emit('resize', { cols: size.cols, rows: size.rows });
        });

        window.addEventListener('resize', () => {
            if (fitAddon && term) {
                fitAddon.fit();
            }
        });
        
        iniciarTimer();
    } else {
        setTimeout(() => { 
            fitAddon.fit(); 
            term.focus(); 
        }, 100);
    }
}

function voltarHome() {
    document.getElementById('view-challenge').style.display = 'none';
    document.getElementById('view-home').style.display = 'flex';
}

function pedirDica() {
    fetch('/pedir_dica', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'OK') {
                if (data.nova_pontuacao !== undefined) {
                    document.getElementById('global-score').innerText = data.nova_pontuacao + " PTS";
                }
                alert(" INTELIGÊNCIA LPI:\n\n" + data.texto);
            } else {
                alert(" " + data.mensagem);
            }
        });
}

function validarSolucao() {
    const btnValidar = document.getElementById('btn-validar');
    btnValidar.innerText = " Verificando Integridade...";
    btnValidar.disabled = true;

    fetch('/validar', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            const resDiv = document.getElementById('result-msg');
            const btnNext = document.getElementById('btn-next');
            resDiv.style.display = 'block';
            btnValidar.innerText = " Validar Solução";
            btnValidar.disabled = false;

            if (data.status === 'SUCCESS') {
                clearInterval(timerInterval);
                resDiv.style.backgroundColor = '#2ea043'; 
                resDiv.style.color = '#fff';
                resDiv.innerHTML = ` TROUBLESHOOTING CONCLUÍDO! Nível ${data.proximo_nivel} Liberado.`;
                btnValidar.style.display = 'none';
                btnNext.style.display = 'block';
                
                // Atualiza a pontuação atual acumulada
                if (data.pontuacao_atual !== undefined) {
                    document.getElementById('global-score').innerText = data.pontuacao_atual + " PTS";
                }
            } else if (data.status === 'WIN') {
                clearInterval(timerInterval);
                
                // Exibe a pontuação final na barra superior e na tela de parabéns
                if (data.pontuacao_final !== undefined) {
                    document.getElementById('global-score').innerText = data.pontuacao_final + " PTS";
                    document.getElementById('final-score-display').innerText = data.pontuacao_final + " PTS";
                }

                // Abre a tela de parabéns / vitória
                document.getElementById('view-win').style.display = 'flex';
            } else {
                resDiv.style.backgroundColor = '#da3633'; 
                resDiv.style.color = '#fff';
                resDiv.innerHTML = ' O INCIDENTE PERSISTE. Sistema ainda comprometido.';
                
                // Atualiza o placar com o valor penalizado
                if (data.nova_pontuacao !== undefined) {
                    document.getElementById('global-score').innerText = data.nova_pontuacao + " PTS";
                }
            }
        });
}

function avancarNivel() {
    const btnNext = document.getElementById('btn-next');
    btnNext.innerText = "⏳ Provisionando laboratório...";
    btnNext.disabled = true;

    fetch('/proximo_cenario', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'OK') {
                document.getElementById('result-msg').style.display = 'none';
                document.getElementById('btn-validar').style.display = 'block';
                btnNext.style.display = 'none';
                btnNext.innerText = "➔ Iniciar Próxima Quest";
                btnNext.disabled = false;
                
                if (term) { 
                    term.clear(); 
                    term.focus(); 
                }
                
                carregarStatusAtual();
                iniciarTimer();
            }
        });
}