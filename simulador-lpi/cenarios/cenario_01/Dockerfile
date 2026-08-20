FROM ubuntu:22.04

RUN apt-get update && apt-get install -y bash sudo coreutils

COPY setup.sh /setup.sh
COPY validate.sh /validate.sh
RUN chmod +x /setup.sh /validate.sh

# Roda a injeção do problema durante o build da imagem
RUN /setup.sh

WORKDIR /home/developer
USER developer

CMD ["/bin/bash"]
