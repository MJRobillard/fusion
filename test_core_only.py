"""
Test AONP Core Functionality (No OpenMC Required)
This tests hashing, validation, and bundling without needing OpenMC installed.
"""

import yaml
from pathlib import Path
from aonp.schemas.study import StudySpec
from aonp.core.bundler import create_run_bundle, verify_bundle_integrity

def main():
    print("="*70)
    print(" AONP Core Functionality Test (No OpenMC Required)")
    print("="*70)
    
    # Test 1: Load and validate YAML
    print("\n[Test 1] Loading and validating study specification...")
    with open("aonp/examples/simple_pincell.yaml") as f:
        data = yaml.safe_load(f)
    
    study = StudySpec(**data)
    print(f"  [OK] Study loaded: {study.name}")
    print(f"  [OK] Materials: {list(study.materials.keys())}")
    print(f"  [OK] Batches: {study.settings.batches}")
    
    # Test 2: Compute hash
    print("\n[Test 2] Computing canonical hash...")
    hash1 = study.get_canonical_hash()
    print(f"  [OK] Hash: {hash1}")
    
    # Test 3: Hash stability
    print("\n[Test 3] Testing hash stability...")
    # Add comments and reformat
    yaml_with_comments = """
# Comment 1
name: "simple_pincell_v1"  # Comment 2
# Comment 3
description: "Single UO2 fuel pin cell for validation"
version: "0.1.0"
nuclear_data_id: "endfb71"

materials:
  fuel:
    name: "UO2 Fuel"
    density: 10.4
    temp: 900.0
    basis: "atom_frac"
    nuclides:
      U235: 0.03
      U238: 0.27
      O16: 0.70
  water:
    name: "Light Water"
    density: 1.0
    temp: 600.0
    basis: "atom_frac"
    nuclides:
      H1: 0.6667
      O16: 0.3333

geometry:
  geometry_script_path: "aonp/examples/pincell_geometry.py"

settings:
  batches: 120
  inactive_batches: 20
  particles: 10000
  seed: 42
"""
    data2 = yaml.safe_load(yaml_with_comments)
    study2 = StudySpec(**data2)
    hash2 = study2.get_canonical_hash()
    
    if hash1 == hash2:
        print(f"  [OK] Hash unchanged with comments: {hash2}")
    else:
        print(f"  [FAIL] Hash changed! {hash1} != {hash2}")
        return False
    
    # Test 4: Hash sensitivity
    print("\n[Test 4] Testing hash sensitivity...")
    data3 = yaml.safe_load(open("aonp/examples/simple_pincell.yaml"))
    data3["materials"]["fuel"]["density"] = 10.401
    study3 = StudySpec(**data3)
    hash3 = study3.get_canonical_hash()
    
    if hash1 != hash3:
        print(f"  [OK] Hash changed with density modification")
        print(f"       Original: {hash1}")
        print(f"       Modified: {hash3}")
    else:
        print(f"  [FAIL] Hash didn't change!")
        return False
    
    # Test 5: Create run bundle
    print("\n[Test 5] Creating run bundle...")
    run_dir, input_hash = create_run_bundle(
        study,
        output_dir=Path("./test_runs_core")
    )
    print(f"  [OK] Bundle created: {run_dir}")
    print(f"  [OK] Files:")
    for file in run_dir.iterdir():
        print(f"       - {file.name}")
    
    # Test 6: Verify bundle integrity
    print("\n[Test 6] Verifying bundle integrity...")
    if verify_bundle_integrity(run_dir):
        print(f"  [OK] Bundle integrity verified")
    else:
        print(f"  [FAIL] Bundle integrity check failed")
        return False
    
    # Summary
    print("\n" + "="*70)
    print(" ALL CORE TESTS PASSED!")
    print("="*70)
    print("\nThe AONP core is working correctly on your system.")
    print("\nWhat works without OpenMC:")
    print("  - YAML validation and parsing")
    print("  - Deterministic hashing")
    print("  - Run bundle creation")
    print("  - Provenance tracking")
    print("  - FastAPI endpoints")
    print("\nTo run actual neutronics simulations, install OpenMC on Linux/WSL:")
    print("  pip install openmc")
    print("\nOr use Docker for a complete environment.")
    
    return True

if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)

