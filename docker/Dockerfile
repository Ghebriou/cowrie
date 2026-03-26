FROM debian:13

ENV COWRIE_HOME=/cowrie

RUN apt update && apt install -y \
    python3 \
    python3-venv \
    python3-pip \
    git \
    build-essential \
    libssl-dev \
    libffi-dev \
    libpython3-dev \
    && rm -rf /var/lib/apt/lists/*

# create user
RUN useradd -m cowrie

WORKDIR ${COWRIE_HOME}

# copy your repo
COPY .. ${COWRIE_HOME}

RUN chown -R cowrie:cowrie ${COWRIE_HOME}

USER cowrie
WORKDIR ${COWRIE_HOME}

# create python environment
RUN python3 -m venv cowrie-env

ENV PATH=${COWRIE_HOME}/cowrie-env/bin:$PATH
ENV PYTHONPATH=${COWRIE_HOME}/src

# install requirements
RUN pip install --upgrade pip \
 && pip install -r requirements.txt \
 && pip install -r requirements-output.txt

# expose ssh honeypot port
EXPOSE 2222

# start cowrie
CMD ["twistd","-n","--umask=0022","--pidfile=","cowrie"]
