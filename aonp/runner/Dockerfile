# Dockerfile for AONP Runner with OpenMC
# This container provides a complete environment for neutronics simulations

FROM ubuntu:22.04

# Prevent interactive prompts during build
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    git \
    cmake \
    g++ \
    libhdf5-dev \
    libpng-dev \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Install OpenMC
RUN pip3 install openmc

# Download nuclear data (ENDF/B-VII.1 example)
# In production, mount this as a volume for better management
RUN mkdir -p /nuclear_data
ENV OPENMC_CROSS_SECTIONS=/nuclear_data/cross_sections.xml

# Copy AONP code
COPY aonp/ /app/aonp/

# Set Python path
ENV PYTHONPATH=/app:$PYTHONPATH

# Default command runs the API server
CMD ["python3", "-m", "uvicorn", "aonp.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

# To run a simulation instead:
# docker run -v ./runs:/app/runs aonp python3 -m aonp.runner.entrypoint /app/runs/run_<hash>

