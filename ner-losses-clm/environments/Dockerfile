# Use this same recipe with Docker or ch-image; no BuildKit-only instructions.
ARG BASE_IMAGE=pytorch/pytorch:2.5.1-cuda12.4-cudnn9-devel
FROM ${BASE_IMAGE}
ARG BASE_IMAGE
ARG UV_VERSION=0.13.7

ENV PATH=/opt/conda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONNOUSERSITE=1 \
    UV_NO_CACHE=1 \
    UV_PYTHON_DOWNLOADS=never \
    UV_LINK_MODE=copy \
    TOKENIZERS_PARALLELISM=false \
    HF_HOME=/cache/huggingface

RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates git build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/ner-losses-clm-env
COPY Dockerfile requirements.txt capture_environment.py smoke_test.py download_requirements.sh ./

# Resolve against the CUDA-enabled PyTorch already supplied by the base image.
# Record actual installed versions, not machine-specific Conda file:// paths.
RUN python -m pip install "uv==${UV_VERSION}" \
    && python capture_environment.py --output base-environment.json \
        --constraints base-constraints.txt --protect-base --base-image "${BASE_IMAGE}" \
    && uv pip install --python /opt/conda/bin/python \
        --constraint base-constraints.txt --requirement requirements.txt \
    && uv pip check --python /opt/conda/bin/python \
    && python smoke_test.py --output build-smoke.json \
    && python capture_environment.py --output build-environment.json \
        --constraints installed-constraints.txt --base-image "${BASE_IMAGE}" \
    && mkdir -p /workspace /data /results /cache /wheels

WORKDIR /workspace
CMD ["bash"]
