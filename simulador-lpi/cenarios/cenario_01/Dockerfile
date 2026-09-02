# Use Ubuntu as a reliable base
FROM ubuntu:22.04

# Prevent interactive prompts during apt-get
ENV DEBIAN_FRONTEND=noninteractive

# Update package lists and install necessary LPI tools, including NANO
RUN apt-get update && apt-get install -y \
    nano \
    vim \
    htop \
    iproute2 \
    iputils-ping \
    procps \
    sudo \
    && rm -rf /var/lib/apt/lists/*

# Verify nano is installed
RUN which nano && nano --version

# Add a non-root user 'developer' for a more realistic environment
RUN useradd -ms /bin/bash developer \
    && echo "developer ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

# Copy setup and validate scripts
COPY setup.sh /setup.sh
COPY validate.sh /validate.sh
RUN chmod +x /setup.sh /validate.sh

# Run setup and switch to the 'developer' user, keeping the container alive
CMD /setup.sh && su - developer -c "tail -f /dev/null"