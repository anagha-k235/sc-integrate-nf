FROM mambaorg/micromamba:1.5.8
COPY env/environment.yml /tmp/environment.yml
RUN micromamba install -y -n base -f /tmp/environment.yml && micromamba clean -a -y
ENV PATH=/opt/conda/bin:$PATH
# build: docker build -f env/Dockerfile -t ghcr.io/REPLACE_ME/sc-integrate:0.1.0 .
