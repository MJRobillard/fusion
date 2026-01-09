"""FastAPI Application for AONP - Agent-Orchestrated Neutronics Platform"""
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from pathlib import Path
from typing import Optional
import yaml
import tempfile
import subprocess

from ..schemas.study import StudySpec
from ..core.bundler import create_run_bundle

# Initialize FastAPI app
app = FastAPI(
    title="AONP API",
    description="Agent-Orchestrated Neutronics Platform - Physics-Data Contract API",
    version="0.1.0"
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "AONP API",
        "version": "0.1.0",
        "status": "operational"
    }


@app.post("/validate")
async def validate_study(file: UploadFile = File(...)):
    """
    Validate a study YAML and return its canonical hash.
    
    This endpoint demonstrates hash stability:
    - Same input → Same hash (regardless of comments/formatting)
    - Different input → Different hash (sensitive to all parameters)
    
    Returns:
        - canonical_hash: SHA256 hex digest
        - study_name: Name from the specification
        - validation_status: "valid" or error details
    """
    try:
        # Read uploaded YAML
        content = await file.read()
        yaml_data = yaml.safe_load(content)
        
        # Validate against Pydantic schema
        study_spec = StudySpec(**yaml_data)
        
        # Compute canonical hash
        canonical_hash = study_spec.get_canonical_hash()
        
        return JSONResponse(
            status_code=200,
            content={
                "validation_status": "valid",
                "canonical_hash": canonical_hash,
                "study_name": study_spec.name,
                "nuclear_data_id": study_spec.nuclear_data_id,
                "message": "Study specification is valid and deterministic hash computed"
            }
        )
        
    except yaml.YAMLError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid YAML format: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"Validation failed: {str(e)}"
        )


@app.post("/run")
async def run_simulation(
    file: UploadFile = File(...),
    output_dir: Optional[str] = None
):
    """
    Trigger a simulation run.
    
    This endpoint:
    1. Validates the input YAML
    2. Creates a run bundle with provenance
    3. Executes the simulation (mock in v0)
    
    Returns:
        - run_id: Unique run identifier
        - input_hash: Canonical hash for provenance
        - run_directory: Path to run bundle
        - status: Execution status
    """
    try:
        # Read and validate YAML
        content = await file.read()
        yaml_data = yaml.safe_load(content)
        study_spec = StudySpec(**yaml_data)
        
        # Determine output directory
        if output_dir is None:
            output_dir = Path("./runs")
        else:
            output_dir = Path(output_dir)
        
        # Create run bundle
        run_dir, input_hash = create_run_bundle(
            study_spec,
            output_dir=output_dir
        )
        
        # Mock execution (v0)
        # In production, this would trigger actual OpenMC simulation
        mock_command = f"echo 'Mock OpenMC run for {run_dir.name}'"
        
        try:
            result = subprocess.run(
                mock_command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=10
            )
            execution_status = "completed (mock)"
            execution_output = result.stdout
        except Exception as e:
            execution_status = "failed"
            execution_output = str(e)
        
        return JSONResponse(
            status_code=200,
            content={
                "status": execution_status,
                "run_id": run_dir.name,
                "input_hash": input_hash,
                "run_directory": str(run_dir),
                "execution_output": execution_output,
                "message": "Run bundle created and simulation triggered"
            }
        )
        
    except yaml.YAMLError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid YAML format: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Run execution failed: {str(e)}"
        )


@app.get("/runs/{run_id}")
async def get_run_status(run_id: str):
    """
    Get status and results of a specific run.
    
    Args:
        run_id: Run identifier (e.g., run_abc123...)
        
    Returns:
        Run status, manifest, and available results
    """
    run_dir = Path("./runs") / run_id
    
    if not run_dir.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Run {run_id} not found"
        )
    
    # Check for manifest
    manifest_path = run_dir / "run_manifest.json"
    if not manifest_path.exists():
        raise HTTPException(
            status_code=500,
            detail=f"Run {run_id} has no manifest (corrupted bundle)"
        )
    
    # Read manifest
    import json
    with open(manifest_path, 'r') as f:
        manifest = json.load(f)
    
    # Check for results
    summary_path = run_dir / "summary.parquet"
    has_results = summary_path.exists()
    
    return {
        "run_id": run_id,
        "manifest": manifest,
        "has_results": has_results,
        "run_directory": str(run_dir)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

