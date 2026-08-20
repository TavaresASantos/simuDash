---

# 📖 SimuDash: Documentação Técnica, Guia de Instalação e Licenciamento Open Source

O **SimuDash** é um sistema educacional interativo baseado em desktop e arquitetura web/containers que viabiliza o aprendizado prático de administração de sistemas Linux e resolução de incidentes através da metodologia de Aprendizagem Baseada em Problemas (PBL).

---

## 🏗️ 1. Arquitetura Técnica do Sistema

A aplicação foi estruturada em uma arquitetura modular de três camadas principais desacopladas:

1. **Camada de Apresentação (Interface com o Usuário):** Desenvolvida como uma aplicação desktop nativa utilizando **PyQt6**, integrando um componente web (`QWebEngineView`) que renderiza a interface HTML5 e a biblioteca **xterm.js** para emulação de terminal no navegador.


2. **Camada de Motor / Orquestração (Engine):** Implementada em **Python 3** utilizando o microframework **Flask** e **Flask-SocketIO**. Utiliza a biblioteca oficial **Docker SDK for Python** para gerenciar o ciclo de vida dos containers de laboratório e estabelece uma ponte de comunicação assíncrona bidirecional (Pseudo-Terminal PTY via WebSockets) entre o terminal web e o shell do container.


3. **Camada de Execução (Containers Docker):** Ambientes isolados e efêmeros baseados em imagens Docker dedicadas para cada cenário. Cada laboratório executa rotinas automatizadas de injeção de falhas (`setup.sh`) e verificação de integridade pós-intervenção (`validate.sh`).



---

## ⚙️ 2. Requisitos de Infraestrutura e Execução

Para rodar o SimuDash em sua estação de trabalho, os seguintes componentes são obrigatórios:

* **Sistema Operacional:** Linux (Recomendado Ubuntu 20.04 LTS ou superior), macOS ou Windows (com WSL2 habilitado).


* **Docker Engine:** Versão 20.10 ou superior, com o daemon ativo em background (Docker Desktop para Windows/macOS).


* **Interpretador Python:** Versão 3.10 ou superior (necessária apenas para o modo de desenvolvimento via código-fonte).
* **Hardware:** Mínimo de 4 GB de memória RAM livres.



---

## 🚀 3. Guia de Instalação e Execução

### Opção A: Modo Usuário Final (Executável Binário)

O projeto pode ser distribuído como um binário autônomo compilado via `PyInstaller`, que agrupa a interface PyQt6, os assets estáticos e o motor Python:

1. Certifique-se de que o serviço do Docker está em execução.


2. Baixe o executável pré-compilado na seção *Releases* do repositório oficial.


3. Conceda permissão de execução (se em ambiente Linux/macOS):


```bash
chmod +x simulador-lpi

```


4. Execute o arquivo diretamente:


```bash
./simulador-lpi

```



### Opção B: Modo Desenvolvedor (Código-Fonte)

Caso deseje executar a aplicação diretamente do código-fonte ou estender os cenários:

1. Clone o repositório oficial:


```bash
git clone https://github.com/TavaresASantos/simuDash
cd simuDash/simulador-lpi

```


2. Crie e ative um ambiente virtual Python:


```bash
python3 -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate

```


3. Instale as dependências listadas no projeto:


```bash
pip install -r requirements.txt

```


4. Inicie o motor de orquestração Flask (Servidor Backend):


```bash
python app.py

```


5. Em um segundo terminal (com o ambiente virtual ativado), abra a interface gráfica nativa:


```bash
python desktop.py

```



---

## ⚖️ 4. Licenciamento Open Source

O **SimuDash** é um software de código aberto distribuído sob os termos da licença pública de código aberto, concebido com o propósito de democratizar o acesso à educação tecnológica e fomentar a colaboração acadêmica e comunitária.

### Termos e Condições de Uso:

* **Uso Gratuito:** O código-fonte, os binários e as imagens de laboratório são de livre acesso para uso pessoal, educacional e comercial sem incidência de taxas de licenciamento.


* **Modificação e Redistribuição:** Desenvolvedores, pesquisadores e docentes têm total autonomia para clonar, modificar o código-fonte, criar novos cenários de incidentes alinhados a certificações de mercado e redistribuir suas próprias versões customizadas, desde que mantenham os créditos aos autores originais.
* **Contribuições (Colaboração):** A comunidade de tecnologia é encorajada a submetral melhorias de código, otimizações na suíte de validação automatizada e correções estruturais por meio de pull requests no repositório oficial.


* **Isenção de Garantia:** O software é fornecido *"no estado em que se encontra" (as-is)*, sem garantias implícitas de adequação a fins comerciais específicos, eximindo os autores de responsabilidade por eventuais falhas decorrentes de operações indevidas em ambientes de produção reais.