"""Study Specification Schema with Deterministic Hashing"""
from typing import Dict, Literal, Optional
from pydantic import BaseModel, Field
import hashlib
import json


class MaterialSpec(BaseModel):
    """Material specification with nuclide composition"""
    name: str = Field(..., description="Material identifier")
    density: float = Field(..., description="Material density (g/cm³)")
    temp: float = Field(..., description="Temperature (K)")
    nuclides: Dict[str, float] = Field(..., description="Nuclide composition")
    basis: Literal["atom_frac", "weight_frac"] = Field(
        "atom_frac", 
        description="Basis for nuclide fractions"
    )

    model_config = {"extra": "forbid"}


class GeometrySpec(BaseModel):
    """Geometry specification for v0 (script-based)"""
    geometry_script_path: str = Field(
        ..., 
        description="Path to Python script defining OpenMC geometry"
    )

    model_config = {"extra": "forbid"}


class SettingsSpec(BaseModel):
    """Monte Carlo simulation settings"""
    batches: int = Field(..., gt=0, description="Number of batches")
    particles: int = Field(..., gt=0, description="Particles per batch")
    seed: int = Field(..., description="Random number seed for reproducibility")
    inactive_batches: Optional[int] = Field(
        None, 
        ge=0, 
        description="Number of inactive (warmup) batches"
    )

    model_config = {"extra": "forbid"}


class StudySpec(BaseModel):
    """Complete study specification with deterministic hashing"""
    name: str = Field(..., description="Study name")
    description: Optional[str] = Field(None, description="Study description")
    version: str = Field("0.1.0", description="Study version")
    
    # Core specification
    materials: Dict[str, MaterialSpec] = Field(..., description="Material definitions")
    geometry: GeometrySpec = Field(..., description="Geometry specification")
    settings: SettingsSpec = Field(..., description="Simulation settings")
    nuclear_data_id: str = Field(
        ..., 
        description="Nuclear data library identifier (e.g., 'endfb71')"
    )

    model_config = {"extra": "forbid"}

    def get_canonical_hash(self) -> str:
        """
        Generate deterministic SHA256 hash of the study specification.
        
        This hash is the provenance anchor - it uniquely identifies the
        input configuration independent of formatting, comments, or field order.
        
        Returns:
            str: 64-character hexadecimal SHA256 digest
        """
        # Convert to dict and serialize with sorted keys, no whitespace
        canonical_json = json.dumps(
            self.model_dump(mode='json'),
            sort_keys=True,
            separators=(',', ':'),  # No whitespace
            ensure_ascii=True
        )
        
        # Compute SHA256 hash
        hash_obj = hashlib.sha256(canonical_json.encode('utf-8'))
        return hash_obj.hexdigest()

