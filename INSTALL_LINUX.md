# Installing AONP on Linux/Ubuntu

OpenMC requires Linux (or macOS) due to its C++ dependencies. On Windows, use WSL or Docker.

## Option 1: Ubuntu/WSL (Recommended)

### Prerequisites
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install system dependencies
sudo apt install -y python3 python3-pip python3-venv git cmake g++ libhdf5-dev
```

### Install AONP (Core Only - No Simulations)

```bash
# Navigate to your project
cd ~/projects/fusion

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

# Note: OpenMC is NOT available via pip on most systems
# For simulations, use Option 3 (Conda) below
```

### Install AONP + OpenMC (Full Stack with Conda)

**Recommended if you need to run actual simulations:**

```bash
cd ~/projects/fusion
bash install_openmc_conda.sh
```

This will:
1. Install Miniconda if needed
2. Create a `aonp` conda environment
3. Install OpenMC from conda-forge (pre-built binaries)
4. Install other dependencies

### Run Acceptance Tests

```bash
python test_acceptance.py
```

### Quick Test

```bash
# Validate a study
python -c "
import yaml
from aonp.schemas.study import StudySpec

with open('aonp/examples/simple_pincell.yaml') as f:
    study = StudySpec(**yaml.safe_load(f))
    print(f'Hash: {study.get_canonical_hash()}')
"

# Create a run bundle
python -c "
import yaml
from aonp.schemas.study import StudySpec
from aonp.core.bundler import create_run_bundle

with open('aonp/examples/simple_pincell.yaml') as f:
    study = StudySpec(**yaml.safe_load(f))
    run_dir, hash = create_run_bundle(study)
    print(f'Created: {run_dir}')
"
```

### Start API Server

```bash
uvicorn aonp.api.main:app --reload --host 0.0.0.0 --port 8000

# Access from Windows browser: http://localhost:8000/docs
```

### Run a Full OpenMC Simulation

```bash
# First, download nuclear data (ENDF/B-VII.1)
# This is a one-time setup - adjust path as needed
mkdir -p ~/nuclear_data
cd ~/nuclear_data

# Download cross sections (this takes a while, ~2GB)
# Option A: Use OpenMC's built-in downloader
python -c "import openmc; openmc.data.download_endfb71()"

# Option B: Manual download
# wget https://anl.box.com/shared/static/9igk353zpy8fn9ttvtrqgzvw1vtejoz6.xz -O endfb71_hdf5.tar.xz
# tar -xf endfb71_hdf5.tar.xz

# Set environment variable
export OPENMC_CROSS_SECTIONS=~/nuclear_data/endfb-vii.1-hdf5/cross_sections.xml

# Add to ~/.bashrc for persistence
echo 'export OPENMC_CROSS_SECTIONS=~/nuclear_data/endfb-vii.1-hdf5/cross_sections.xml' >> ~/.bashrc

# Now run a simulation
cd ~/projects/fusion
python -m aonp.runner.entrypoint ./runs/run_<actual_hash_here>
```

## Option 2: Docker (Works on Windows, Linux, macOS)

Docker provides a complete isolated environment with all dependencies.

### Build Image

```bash
cd ~/projects/fusion
docker build -t aonp:v0.1 -f aonp/runner/Dockerfile .
```

### Run API Server

```bash
docker run -p 8000:8000 \
  -v $(pwd)/runs:/app/runs \
  aonp:v0.1
```

### Run Simulation

```bash
# First create a run bundle using the API or Python
# Then execute in container
docker run \
  -v $(pwd)/runs:/app/runs \
  -v $(pwd)/nuclear_data:/nuclear_data \
  aonp:v0.1 \
  python3 -m aonp.runner.entrypoint /app/runs/run_<hash>
```

## Option 3: Conda (Cross-Platform)

Conda has pre-built OpenMC packages for Linux and macOS:

```bash
# Install miniconda if needed
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh

# Create environment
conda create -n aonp python=3.10
conda activate aonp

# Install OpenMC from conda-forge
conda install -c conda-forge openmc

# Install other dependencies
pip install -r requirements.txt
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'openmc'"

OpenMC is not installed. Use one of the methods above.

### "OPENMC_CROSS_SECTIONS environment variable not set"

You need nuclear data. See nuclear data download section above.

### "ERROR: Run directory not found"

Make sure you're using the actual hash from a created run bundle:

```bash
# List available runs
ls -la runs/

# Use actual directory name
python -m aonp.runner.entrypoint ./runs/run_65a57c7283c7adb7
```

### API works but can't run simulations

The API can work without OpenMC installed - it only validates YAML and creates run bundles. To actually run simulations, you need OpenMC + nuclear data.

## Verification

Test your installation:

```bash
# Test OpenMC
python -c "import openmc; print(f'OpenMC version: {openmc.__version__}')"

# Test AONP
python test_acceptance.py

# Test full stack
python -c "
import yaml
from aonp.schemas.study import StudySpec
from aonp.core.bundler import create_run_bundle

with open('aonp/examples/simple_pincell.yaml') as f:
    study = StudySpec(**yaml.safe_load(f))
    run_dir, hash = create_run_bundle(study)
    print(f'✓ Created run bundle: {run_dir}')
    print(f'  Hash: {hash}')
    print(f'\\nTo run simulation:')
    print(f'  python -m aonp.runner.entrypoint {run_dir}')
"
```

## Platform Notes

- **Windows**: Use WSL2 or Docker (native Python won't work easily)
- **Linux**: Direct installation works great
- **macOS**: Works with Conda or from source
- **HPC Clusters**: Usually need to compile from source with specific MPI

---

For more details, see the [OpenMC installation guide](https://docs.openmc.org/en/stable/usersguide/install.html).

