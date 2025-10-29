"""
Utility functions for rare disease population modeling.

This module provides helper functions for configuration loading,
data validation, and common operations used across the model.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import numpy as np


def load_config(config_path: str) -> Dict[str, Any]:
    """
    Load disease configuration from YAML file.

    Parameters
    ----------
    config_path : str
        Path to the YAML configuration file

    Returns
    -------
    dict
        Configuration dictionary with disease parameters

    Raises
    ------
    FileNotFoundError
        If the configuration file does not exist
    yaml.YAMLError
        If the YAML file is malformed
    """
    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    # Validate required fields
    _validate_config(config)

    return config


def _validate_config(config: Dict[str, Any]) -> None:
    """
    Validate that required configuration fields are present.

    Parameters
    ----------
    config : dict
        Configuration dictionary to validate

    Raises
    ------
    ValueError
        If required fields are missing or invalid
    """
    required_sections = ['disease', 'survival', 'detection', 'simulation']
    for section in required_sections:
        if section not in config:
            raise ValueError(f"Missing required configuration section: {section}")

    # Validate disease section
    disease = config['disease']
    if 'incidence_rate' not in disease:
        raise ValueError("Missing required field: disease.incidence_rate")
    if disease['incidence_rate'] <= 0:
        raise ValueError("disease.incidence_rate must be positive")

    # Validate survival section
    survival = config['survival']
    if 'shape' not in survival or 'scale' not in survival:
        raise ValueError("Missing required survival parameters: shape and scale")
    if survival['shape'] <= 0 or survival['scale'] <= 0:
        raise ValueError("Survival parameters must be positive")

    # Validate simulation section
    sim = config['simulation']
    if 'start_year' not in sim or 'end_year' not in sim:
        raise ValueError("Missing required simulation parameters: start_year and end_year")
    if sim['start_year'] >= sim['end_year']:
        raise ValueError("start_year must be less than end_year")


def create_output_dir(config: Dict[str, Any]) -> Path:
    """
    Create output directory if it doesn't exist.

    Parameters
    ----------
    config : dict
        Configuration dictionary containing output.output_dir

    Returns
    -------
    Path
        Path object for the output directory
    """
    output_dir = Path(config.get('output', {}).get('output_dir', './data/output'))
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def set_random_seed(seed: Optional[int]) -> None:
    """
    Set random seed for reproducibility.

    Parameters
    ----------
    seed : int or None
        Random seed value. If None, no seed is set.
    """
    if seed is not None:
        np.random.seed(seed)
        print(f"Random seed set to: {seed}")


def get_project_root() -> Path:
    """
    Get the project root directory.

    Returns
    -------
    Path
        Path to the project root directory
    """
    return Path(__file__).parent.parent


def format_number(num: int) -> str:
    """
    Format large numbers with thousand separators.

    Parameters
    ----------
    num : int
        Number to format

    Returns
    -------
    str
        Formatted number string
    """
    return f"{num:,}"
