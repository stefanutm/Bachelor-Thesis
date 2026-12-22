
# CUDA runtime with cuDNN
FROM nvidia/cuda:12.6.3-cudnn-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=UTC

WORKDIR /workspace

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-dev \
    git \
    curl \
    ca-certificates \
    build-essential \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Upgrade Python packaging tools
RUN python3 -m pip install --upgrade \
    pip setuptools wheel

# PyTorch CUDA build
RUN python3 -m pip install \
    torch torchvision torchaudio \
    --index-url https://download.pytorch.org/whl/cu126

# Data processing and ML
RUN python3 -m pip install \
    numpy \
    pandas \
    scipy \
    scikit-learn \
    pyarrow \
    xgboost \
    imbalanced-learn

# Deep learning and explainability
RUN python3 -m pip install \
    shap \
    captum \
    matplotlib \
    seaborn \
    tensorboard \
    mlflow

# Jupyter environment
RUN python3 -m pip install \
    jupyterlab \
    ipykernel

# Project dependencies
COPY requirements.txt /workspace/requirements.txt

RUN python3 -m pip install \
    -r /workspace/requirements.txt

COPY . /workspace

CMD ["python3", "-m", "jupyterlab", \
     "--ip=0.0.0.0", \
     "--no-browser", \
     "--allow-root"]
