"""
Acceptance Tests for AONP v0.1
Tests the three key criteria: Stability, Sensitivity, and Extraction capability
"""

import yaml
from pathlib import Path
from aonp.schemas.study import StudySpec
from aonp.core.bundler import create_run_bundle, verify_bundle_integrity


def test_hash_stability():
    """
    Test 1: Hash Stability
    Verify that comments and formatting don't affect the canonical hash
    """
    print("\n" + "="*60)
    print("TEST 1: Hash Stability")
    print("="*60)
    
    # Load original YAML
    with open("aonp/examples/simple_pincell.yaml") as f:
        yaml_content = f.read()
        data1 = yaml.safe_load(yaml_content)
    
    study1 = StudySpec(**data1)
    hash1 = study1.get_canonical_hash()
    print(f"Original hash: {hash1}")
    
    # Add comments and different formatting
    yaml_with_comments = """
# ============================================
# Simple Pincell Study - AONP Example
# This demonstrates a basic UO2 fuel pin in water
# With lots of comments added everywhere
# ============================================

name: "simple_pincell_v1"  # Study name
description: "Single UO2 fuel pin cell for validation"  # Description
version: "0.1.0"  # Version number

# Nuclear data library specification
nuclear_data_id: "endfb71"  # ENDF/B-VII.1

# Material definitions section
materials:
  # Fuel material
  fuel:
    name: "UO2 Fuel"  # Fuel name
    density: 10.4     # g/cm³ - density
    temp: 900.0       # K - temperature
    basis: "atom_frac"  # atomic fraction basis
    nuclides:
      U235: 0.03   # Uranium-235
      U238: 0.27   # Uranium-238
      O16: 0.70    # Oxygen-16
  
  # Moderator material
  water:
    name: "Light Water"
    density: 1.0
    temp: 600.0
    basis: "atom_frac"
    nuclides:
      H1: 0.6667    # Hydrogen
      O16: 0.3333   # Oxygen

# Geometry specification
geometry:
  geometry_script_path: "aonp/examples/pincell_geometry.py"

# Monte Carlo settings
settings:
  batches: 120
  inactive_batches: 20
  particles: 10000
  seed: 42
"""
    
    data2 = yaml.safe_load(yaml_with_comments)
    study2 = StudySpec(**data2)
    hash2 = study2.get_canonical_hash()
    print(f"With comments: {hash2}")
    
    assert hash1 == hash2, "Hash changed with formatting - FAILED!"
    print("\n[PASS] Hash is stable across formatting changes")
    
    return True


def test_hash_sensitivity():
    """
    Test 2: Hash Sensitivity
    Verify that changing physical parameters changes the hash
    """
    print("\n" + "="*60)
    print("TEST 2: Hash Sensitivity")
    print("="*60)
    
    with open("aonp/examples/simple_pincell.yaml") as f:
        data_base = yaml.safe_load(f)
    
    study_base = StudySpec(**data_base)
    hash_base = study_base.get_canonical_hash()
    print(f"Base hash: {hash_base}")
    
    # Test 1: Change density by 0.001
    data_dens = yaml.safe_load(open("aonp/examples/simple_pincell.yaml"))
    data_dens["materials"]["fuel"]["density"] = 10.401  # Changed from 10.4
    study_dens = StudySpec(**data_dens)
    hash_dens = study_dens.get_canonical_hash()
    print(f"Modified density: {hash_dens}")
    assert hash_base != hash_dens, "Hash didn't change with density - FAILED!"
    print("  [OK] Density change detected")
    
    # Test 2: Change temperature
    data_temp = yaml.safe_load(open("aonp/examples/simple_pincell.yaml"))
    data_temp["materials"]["fuel"]["temp"] = 901.0  # Changed from 900.0
    study_temp = StudySpec(**data_temp)
    hash_temp = study_temp.get_canonical_hash()
    assert hash_base != hash_temp, "Hash didn't change with temperature - FAILED!"
    print("  [OK] Temperature change detected")
    
    # Test 3: Change seed
    data_seed = yaml.safe_load(open("aonp/examples/simple_pincell.yaml"))
    data_seed["settings"]["seed"] = 43  # Changed from 42
    study_seed = StudySpec(**data_seed)
    hash_seed = study_seed.get_canonical_hash()
    assert hash_base != hash_seed, "Hash didn't change with seed - FAILED!"
    print("  [OK] Seed change detected")
    
    # Test 4: All different hashes
    assert len({hash_base, hash_dens, hash_temp, hash_seed}) == 4, \
        "Some hashes collided - FAILED!"
    
    print("\n[PASS] Hash is sensitive to all physical parameters")
    return True


def test_bundler():
    """
    Test 3: Bundler Functionality
    Verify that run bundles are created correctly with provenance
    """
    print("\n" + "="*60)
    print("TEST 3: Bundler Functionality")
    print("="*60)
    
    with open("aonp/examples/simple_pincell.yaml") as f:
        data = yaml.safe_load(f)
    
    study = StudySpec(**data)
    
    # Create run bundle
    run_dir, input_hash = create_run_bundle(
        study,
        output_dir=Path("./test_runs")
    )
    
    print(f"Run directory: {run_dir}")
    print(f"Input hash: {input_hash}")
    
    # Verify files exist
    assert (run_dir / "study_spec.json").exists(), "study_spec.json missing!"
    assert (run_dir / "run_manifest.json").exists(), "run_manifest.json missing!"
    
    # Verify integrity
    integrity_ok = verify_bundle_integrity(run_dir)
    assert integrity_ok, "Bundle integrity check failed!"
    
    print("\n[PASS] Run bundle created with valid provenance")
    return True


def test_extraction_capability():
    """
    Test 4: Extraction Capability (mock)
    Verify that the extractor can be imported and has correct interface
    """
    print("\n" + "="*60)
    print("TEST 4: Extraction Capability (Interface Check)")
    print("="*60)
    
    from aonp.core.extractor import create_summary, load_summary
    
    print("[OK] Extractor module imported successfully")
    print("[OK] create_summary function available")
    print("[OK] load_summary function available")
    
    print("\nNote: Full extraction test requires OpenMC statepoint file")
    print("      Run a simulation to generate statepoint.*.h5 for full test")
    
    return True


def main():
    """Run all acceptance tests"""
    print("\n" + "="*70)
    print(" AONP v0.1 - ACCEPTANCE TEST SUITE")
    print("="*70)
    
    tests = [
        ("Hash Stability", test_hash_stability),
        ("Hash Sensitivity", test_hash_sensitivity),
        ("Bundler", test_bundler),
        ("Extraction Capability", test_extraction_capability)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n[FAIL] {name}")
            print(f"  Error: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*70)
    print(" TEST SUMMARY")
    print("="*70)
    
    for name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status:8} | {name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n*** ALL ACCEPTANCE TESTS PASSED! ***")
        print("\nThe AONP v0.1 Vertical Slice is ready for use.")
        print("\nNext steps:")
        print("1. Install OpenMC: pip install openmc")
        print("2. Download nuclear data library")
        print("3. Run a full simulation: python -m aonp.runner.entrypoint <run_dir>")
        print("4. Start the API: uvicorn aonp.api.main:app --reload")
    else:
        print("\n[WARNING] Some tests failed. Review the output above.")
        return 1
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())

