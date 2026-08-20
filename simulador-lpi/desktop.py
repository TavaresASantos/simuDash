import sys
import threading
import time
from PyQt6.QtCore import QUrl
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtWebEngineWidgets import QWebEngineView

# Importa o app Flask
from app import app, socketio

def rodar_servidor():
    socketio.run(app, port=5000, debug=False, use_reloader=False)

class JanelaSimulador(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simulador de Incidentes Linux (LPI Essentials)")
        self.setGeometry(100, 100, 1200, 750)

        self.browser = QWebEngineView()
        # Aponta para o servidor local Flask
        self.browser.setUrl(QUrl("http://127.0.0.1:5000"))
        self.setCentralWidget(self.browser)

if __name__ == '__main__':
    # 1. Sobe o servidor Flask em background (thread separada)
    t = threading.Thread(target=rodar_servidor)
    t.daemon = True
    t.start()

    # Aguarda o servidor iniciar
    time.sleep(1.5)

    # 2. Abre a Janela Desktop nativa
    app_qt = QApplication(sys.argv)
    janela = JanelaSimulador()
    janela.show()
    sys.exit(app_qt.exec())