"""Runner Entrypoint - Main execution logic for OpenMC simulations"""
from pathlib import Path
import sys
import json
from typing import Optional

try:
    import openmc
except ImportError:
    openmc = None

from ..schemas.study import StudySpec
from ..schemas.manifest import RunManifest
from ..core.bundler import load_study_spec
from ..core.extractor import create_summary


def run_simulation(run_dir: Path) -> bool:
    """
    Execute OpenMC simulation from a prepared run bundle.
    
    This function:
    1. Loads the study specification from run bundle
    2. Sets up OpenMC materials, geometry, and settings
    3. Runs the simulation
    4. Extracts results to Parquet
    
    Args:
        run_dir: Path to run bundle (containing study_spec.json)
        
    Returns:
        bool: True if simulation completed successfully
    """
    if openmc is None:
        print("ERROR: OpenMC is not installed. Install with: pip install openmc")
        return False
    
    # Load study specification
    spec_path = run_dir / "study_spec.json"
    if not spec_path.exists():
        print(f"ERROR: No study_spec.json found in {run_dir}")
        return False
    
    study_spec = load_study_spec(spec_path)
    print(f"Loaded study: {study_spec.name}")
    print(f"Nuclear data: {study_spec.nuclear_data_id}")
    
    # Create OpenMC materials
    materials = openmc.Materials()
    for mat_name, mat_spec in study_spec.materials.items():
        mat = openmc.Material(name=mat_spec.name)
        mat.set_density('g/cm3', mat_spec.density)
        mat.temperature = mat_spec.temp
        
        # Add nuclides
        for nuclide, fraction in mat_spec.nuclides.items():
            if mat_spec.basis == "atom_frac":
                mat.add_nuclide(nuclide, fraction, 'ao')
            else:
                mat.add_nuclide(nuclide, fraction, 'wo')
        
        materials.append(mat)
    
    # Write materials.xml
    materials.export_to_xml(run_dir / "materials.xml")
    print(f"[OK] Created materials.xml with {len(materials)} materials")
    
    # Load geometry from script
    geometry_script = Path(study_spec.geometry.geometry_script_path)
    if not geometry_script.exists():
        print(f"ERROR: Geometry script not found: {geometry_script}")
        return False
    
    # Execute geometry script in context
    geometry_globals = {'openmc': openmc, 'materials': materials}
    with open(geometry_script, 'r') as f:
        exec(f.read(), geometry_globals)
    
    # Geometry should be defined in script
    if 'geometry' not in geometry_globals:
        print("ERROR: Geometry script must define 'geometry' variable")
        return False
    
    geometry = geometry_globals['geometry']
    geometry.export_to_xml(run_dir / "geometry.xml")
    print(f"[OK] Created geometry.xml")
    
    # Create settings
    settings = openmc.Settings()
    settings.batches = study_spec.settings.batches
    settings.particles = study_spec.settings.particles
    settings.seed = study_spec.settings.seed
    
    if study_spec.settings.inactive_batches is not None:
        settings.inactive = study_spec.settings.inactive_batches
    
    settings.export_to_xml(run_dir / "settings.xml")
    print(f"[OK] Created settings.xml")
    print(f"  Batches: {settings.batches}")
    print(f"  Particles: {settings.particles}")
    print(f"  Seed: {settings.seed}")
    
    # Run OpenMC
    print("\n" + "="*60)
    print("Starting OpenMC simulation...")
    print("="*60 + "\n")
    
    try:
        openmc.run(cwd=str(run_dir))
        print("\n" + "="*60)
        print("Simulation completed successfully")
        print("="*60 + "\n")
    except Exception as e:
        print(f"\nERROR: OpenMC simulation failed: {e}")
        return False
    
    # Extract results
    statepoint_files = list(run_dir.glob("statepoint.*.h5"))
    if not statepoint_files:
        print("ERROR: No statepoint file found")
        return False
    
    statepoint_path = statepoint_files[-1]  # Use most recent
    print(f"Extracting results from: {statepoint_path.name}")
    
    try:
        summary_path = create_summary(statepoint_path)
        print(f"[OK] Results extracted to: {summary_path.name}")
    except Exception as e:
        print(f"ERROR: Result extraction failed: {e}")
        return False
    
    return True


def main():
    """CLI entrypoint for runner"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="AONP Runner - Execute OpenMC simulation from run bundle"
    )
    parser.add_argument(
        "run_dir",
        type=Path,
        help="Path to run bundle directory"
    )
    
    args = parser.parse_args()
    
    if not args.run_dir.exists():
        print(f"ERROR: Run directory not found: {args.run_dir}")
        sys.exit(1)
    
    success = run_simulation(args.run_dir)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

