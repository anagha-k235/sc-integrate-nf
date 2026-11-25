
FROM continuumio/miniconda3:latest

WORKDIR /opt/sc-integrate-nf

# Install the project environment
COPY env/environment.yml /tmp/environment.yml

RUN conda env create -f /tmp/environment.yml && \
    conda clean -afy

# Make the environment available to pipeline scripts
ENV PATH="/opt/conda/envs/sc-integrate/bin:${PATH}"
ENV PYTHONUNBUFFERED=1

# Copy the workflow and its supporting files
COPY main.nf nextflow.config ./
COPY bin/ ./bin/
COPY modules/ ./modules/
COPY subworkflows/ ./subworkflows/
COPY conf/ ./conf/
COPY assets/ ./assets/

RUN chmod +x bin/*.py

# Nextflow launches the workflow; the container supplies Python dependencies
