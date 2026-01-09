"""Extractor - Post-processing OpenMC results to Parquet"""
from pathlib import Path
from typing import Optional
import pandas as pd


def create_summary(
    statepoint_path: str | Path,
    output_path: Optional[str | Path] = None
) -> Path:
    """
    Extract key results from OpenMC statepoint and save to compact Parquet.
    
    This function:
    1. Loads an OpenMC statepoint file
    2. Extracts k-effective (value and uncertainty)
    3. Extracts batch information
    4. Saves to a compact summary.parquet file
    
    Args:
        statepoint_path: Path to OpenMC statepoint.*.h5 file
        output_path: Path for output parquet file (default: same dir as statepoint)
        
    Returns:
        Path: Path to created summary.parquet file
    """
    try:
        import openmc
    except ImportError:
        raise ImportError(
            "OpenMC is required for result extraction. "
            "Install with: pip install openmc"
        )
    
    statepoint_path = Path(statepoint_path)
    
    if not statepoint_path.exists():
        raise FileNotFoundError(f"Statepoint file not found: {statepoint_path}")
    
    # Load statepoint
    sp = openmc.StatePoint(str(statepoint_path))
    
    # Extract k-effective
    k_eff = sp.keff
    
    # Create summary data structure
    summary_data = {
        'metric': ['k_effective'],
        'value': [k_eff.nominal_value],
        'std_dev': [k_eff.std_dev],
        'n_batches': [sp.n_batches],
        'n_inactive': [sp.n_inactive] if hasattr(sp, 'n_inactive') else [0],
        'n_particles': [sp.n_particles] if hasattr(sp, 'n_particles') else [None]
    }
    
    # Create DataFrame
    df = pd.DataFrame(summary_data)
    
    # Determine output path
    if output_path is None:
        output_path = statepoint_path.parent / "summary.parquet"
    else:
        output_path = Path(output_path)
    
    # Write to Parquet with compression
    df.to_parquet(
        output_path,
        engine='pyarrow',
        compression='snappy',
        index=False
    )
    
    print(f"[OK] Extracted results to: {output_path}")
    print(f"  k-eff: {k_eff.nominal_value:.6f} +/- {k_eff.std_dev:.6f}")
    print(f"  Batches: {sp.n_batches}")
    
    return output_path


def load_summary(summary_path: str | Path) -> pd.DataFrame:
    """
    Load a summary parquet file.
    
    Args:
        summary_path: Path to summary.parquet
        
    Returns:
        DataFrame: Summary data
    """
    return pd.read_parquet(summary_path)


def extract_tallies(
    statepoint_path: str | Path,
    output_dir: Optional[str | Path] = None
) -> dict[str, Path]:
    """
    Extract all tallies from statepoint to separate Parquet files.
    
    Args:
        statepoint_path: Path to OpenMC statepoint file
        output_dir: Directory for output files (default: same as statepoint)
        
    Returns:
        dict: Mapping of tally IDs to output paths
    """
    try:
        import openmc
    except ImportError:
        raise ImportError("OpenMC is required for tally extraction")
    
    statepoint_path = Path(statepoint_path)
    sp = openmc.StatePoint(str(statepoint_path))
    
    if output_dir is None:
        output_dir = statepoint_path.parent
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    
    tally_files = {}
    
    for tally_id, tally in sp.tallies.items():
        # Convert tally to DataFrame
        df = tally.get_pandas_dataframe()
        
        # Save to Parquet
        output_path = output_dir / f"tally_{tally_id}.parquet"
        df.to_parquet(output_path, compression='snappy')
        
        tally_files[str(tally_id)] = output_path
    
    print(f"[OK] Extracted {len(tally_files)} tallies to: {output_dir}")
    
    return tally_files

