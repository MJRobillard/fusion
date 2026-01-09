"""Run Manifest Schema - The Provenance Record"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class RunManifest(BaseModel):
    """
    Immutable provenance record for a simulation run.
    
    This manifest serves as the "chain of custody" for all results,
    enabling perfect reproducibility and result verification.
    """
    # Provenance identifiers
    input_hash: str = Field(
        ..., 
        description="SHA256 hash of canonical StudySpec",
        pattern="^[a-f0-9]{64}$"
    )
    
    # Execution metadata
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="UTC timestamp of run initiation"
    )
    seed: int = Field(..., description="Random seed used (from settings)")
    
    # Version tracking
    schema_version: str = Field(
        "0.1.0",
        description="AONP schema version"
    )
    openmc_version: Optional[str] = Field(
        None,
        description="OpenMC version used for simulation"
    )
    
    # Run identification
    run_id: Optional[str] = Field(
        None,
        description="Unique run identifier (typically run_<hash>)"
    )

    model_config = {"extra": "forbid"}

