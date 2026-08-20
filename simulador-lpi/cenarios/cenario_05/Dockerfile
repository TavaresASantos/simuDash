FROM ubuntu:22.04

RUN apt-get update && apt-get install -y bash sudo coreutils iproute2 iputils-ping

COPY setup.sh /setup.sh
COPY validate.sh /validate.sh
RUN chmod +x /setup.sh /validate.sh

RUN /setup.sh

WORKDIR /root
# 1. Remove a rota padrão no exato momento em que o laboratório é provisionado para o aluno
CMD ["/bin/bash", "-c", "ip route del default && exec /bin/bash"]