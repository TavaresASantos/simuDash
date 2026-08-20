FROM ubuntu:22.04

RUN apt-get update && apt-get install -y bash sudo coreutils findutils

COPY setup.sh /setup.sh
COPY validate.sh /validate.sh
RUN chmod +x /setup.sh /validate.sh

RUN /setup.sh

WORKDIR /root
CMD ["/bin/bash"]