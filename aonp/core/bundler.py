"""Bundler - Creates canonical run directories with provenance"""
from pathlib import Path
import json
from datetime import datetime
from typing import Optional

from ..schemas.study import StudySpec
from ..schemas.manifest import RunManifest


def create_run_bundle(
    study_spec: StudySpec,
    output_dir: Path = Path("./runs"),
    run_id_prefix: str = "run"
) -> tuple[Path, str]:
    """
    Create a canonical run bundle with deterministic hash-based naming.
    
    This function:
    1. Computes the canonical hash of the StudySpec
    2. Creates a run_<hash> directory
    3. Writes the canonical study_spec.json
    4. Generates and writes the run_manifest.json
    
    Args:
        study_spec: The complete study specification
        output_dir: Base directory for run bundles
        run_id_prefix: Prefix for run directory (default: "run")
        
    Returns:
        tuple: (run_directory_path, input_hash)
    """
    # Compute canonical hash
    input_hash = study_spec.get_canonical_hash()
    
    # Create run directory
    run_id = f"{run_id_prefix}_{input_hash[:16]}"  # Use first 16 chars for readability
    run_dir = output_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    
    # Write canonical study specification
    study_spec_path = run_dir / "study_spec.json"
    canonical_dict = study_spec.model_dump(mode='json')
    with open(study_spec_path, 'w', encoding='utf-8') as f:
        json.dump(
            canonical_dict,
            f,
            sort_keys=True,
            indent=2,
            ensure_ascii=True
        )
    
    # Create run manifest (provenance record)
    manifest = RunManifest(
        input_hash=input_hash,
        timestamp=datetime.utcnow(),
        seed=study_spec.settings.seed,
        run_id=run_id
    )
    
    # Write manifest
    manifest_path = run_dir / "run_manifest.json"
    with open(manifest_path, 'w', encoding='utf-8') as f:
        # Use model_dump_json for consistent datetime serialization
        f.write(manifest.model_dump_json(indent=2))
    
    print(f"[OK] Created run bundle: {run_dir}")
    print(f"  Input hash: {input_hash}")
    print(f"  Manifest: {manifest_path.name}")
    
    return run_dir, input_hash


def load_study_spec(spec_path: Path) -> StudySpec:
    """
    Load a StudySpec from a JSON file.
    
    Args:
        spec_path: Path to study_spec.json
        
    Returns:
        StudySpec: Validated study specification
    """
    with open(spec_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return StudySpec(**data)


def verify_bundle_integrity(run_dir: Path) -> bool:
    """
    Verify that a run bundle's hash matches its manifest.
    
    Args:
        run_dir: Path to run directory
        
    Returns:
        bool: True if integrity check passes
    """
    spec_path = run_dir / "study_spec.json"
    manifest_path = run_dir / "run_manifest.json"
    
    if not spec_path.exists() or not manifest_path.exists():
        return False
    
    # Load study spec and recompute hash
    study_spec = load_study_spec(spec_path)
    computed_hash = study_spec.get_canonical_hash()
    
    # Load manifest and compare
    with open(manifest_path, 'r', encoding='utf-8') as f:
        manifest_data = json.load(f)
    manifest = RunManifest(**manifest_data)
    
    return computed_hash == manifest.input_hash

