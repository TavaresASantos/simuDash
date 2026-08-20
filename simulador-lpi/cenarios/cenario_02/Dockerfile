FROM ubuntu:22.04

RUN apt-get update && apt-get install -y bash sudo coreutils procps

COPY setup.sh /setup.sh
COPY validate.sh /validate.sh
RUN chmod +x /setup.sh /validate.sh

RUN /setup.sh

WORKDIR /root
# Dispara o processo em background e em seguida entrega o terminal
CMD ["/bin/bash", "-c", "/usr/bin/bad_process & exec /bin/bash"]