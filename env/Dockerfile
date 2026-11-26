FROM mambaorg/micromamba:1.5.8
# ps is needed by Nextflow to collect task metrics; the slim base image lacks it
USER root
RUN apt-get update && apt-get install -y --no-install-recommends procps && rm -rf /var/lib/apt/lists/*
USER $MAMBA_USER
COPY env/environment.yml /tmp/environment.yml
RUN micromamba install -y -n base -f /tmp/environment.yml && micromamba clean -a -y
ENV PATH=/opt/conda/bin:$PATH
# the docker profile runs as the host user (-u uid:gid), whose HOME is not writable
ENV NUMBA_CACHE_DIR=/tmp/numba_cache MPLCONFIGDIR=/tmp/matplotlib
# build: docker build -f env/Dockerfile -t ghcr.io/REPLACE_ME/sc-integrate:0.1.0 .
