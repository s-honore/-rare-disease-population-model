"""
Patient survival modeling using Weibull distribution.

This module simulates individual patient lifecycles, tracking:
- Birth year and country
- Lifespan drawn from survival distribution
- Age and survival status over time
"""

import numpy as np
import pandas as pd
import uuid
from typing import Dict, Any, Tuple
from tqdm import tqdm


class SurvivalModel:
    """
    Simulates patient survival using Weibull distribution.

    The Weibull distribution is commonly used in survival analysis:
    - Shape parameter (k): controls hazard rate pattern
    - Scale parameter (λ): affects average survival time
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the survival model.

        Parameters
        ----------
        config : dict
            Disease configuration dictionary
        """
        self.shape = config['survival']['shape']
        self.scale = config['survival']['scale']
        self.start_year = config['simulation']['start_year']
        self.end_year = config['simulation']['end_year']

    def simulate_lifecycle(self, simulated_df: pd.DataFrame) -> pd.DataFrame:
        """
        Simulate individual patient lifecycles from simulated case data.

        For each case:
        1. Draw a lifespan from Weibull distribution
        2. Create patient record with unique ID
        3. Track patient through time until death

        Parameters
        ----------
        simulated_df : pd.DataFrame
            Dataframe with simulated_cases column

        Returns
        -------
        pd.DataFrame
            Timeline dataframe with columns:
            - year: simulation year
            - patient_uuid: unique patient identifier
            - country: ISO2 country code
            - iso3: ISO3 country code
            - region: geographic region
            - age: patient age in this year
            - alive: boolean survival status
        """
        print("Simulating patient lifecycles...")

        # Extract new cases by country-year
        cases_dict = self._build_cases_dict(simulated_df)

        # Track all patients
        individuals_list = []

        # Timeline records (year × patient)
        timeline_rows = []

        # Simulate over time
        for current_year in tqdm(range(self.start_year, self.end_year + 1),
                                desc="Simulating years"):

            # Add new patients born this year
            for (country, region, year), (n_cases, iso3) in cases_dict.items():
                if year == current_year:
                    for _ in range(n_cases):
                        lifespan = self._draw_lifespan()
                        patient_id = str(uuid.uuid4())

                        individuals_list.append({
                            'patient_uuid': patient_id,
                            'country': country,
                            'iso3': iso3,
                            'region': region,
                            'birth_year': current_year,
                            'death_age': lifespan
                        })

            # Update all existing patients
            for person in individuals_list:
                if person['birth_year'] > current_year:
                    # Not yet born
                    continue

                age = current_year - person['birth_year']
                alive = (age < person['death_age'])

                timeline_rows.append({
                    'year': current_year,
                    'patient_uuid': person['patient_uuid'],
                    'country': person['country'],
                    'iso3': person['iso3'],
                    'region': person['region'],
                    'age': age,
                    'alive': alive
                })

        timeline_df = pd.DataFrame(timeline_rows)

        print(f"\n  Total unique patients: {len(individuals_list):,}")
        print(f"  Timeline records: {len(timeline_df):,}")

        # Summary statistics
        self._print_summary_stats(timeline_df)

        return timeline_df

    def _build_cases_dict(self, simulated_df: pd.DataFrame) -> Dict[Tuple, Tuple[int, str]]:
        """
        Build dictionary of new cases by (country, region, year).

        Parameters
        ----------
        simulated_df : pd.DataFrame
            Dataframe with simulated cases

        Returns
        -------
        dict
            Dictionary mapping (country, region, year) -> (n_cases, iso3)
        """
        cases_dict = {}

        # Only consider rows with cases
        cases_df = simulated_df.loc[simulated_df['simulated_cases'] > 0]

        for _, row in cases_df.iterrows():
            country = row['ISO2 Alpha-code']
            iso3 = row['ISO3 Alpha-code']
            region = row['region']
            year = int(row['Year'])
            n_cases = int(row['simulated_cases'])

            cases_dict[(country, region, year)] = (n_cases, iso3)

        return cases_dict

    def _draw_lifespan(self) -> float:
        """
        Draw a random lifespan from Weibull distribution.

        Returns
        -------
        float
            Lifespan in years
        """
        # NumPy's weibull function only takes shape parameter
        # We multiply by scale to incorporate scale parameter
        raw = np.random.weibull(self.shape)
        lifespan = self.scale * raw
        return lifespan

    def _print_summary_stats(self, timeline_df: pd.DataFrame) -> None:
        """
        Print summary statistics about the patient population.

        Parameters
        ----------
        timeline_df : pd.DataFrame
            Patient timeline dataframe
        """
        # Current year statistics (most recent year)
        current_year = timeline_df['year'].max()
        current_patients = timeline_df[
            (timeline_df['year'] == current_year) &
            (timeline_df['alive'] == True)
        ]

        print(f"\n  Patients alive in {current_year}: {len(current_patients):,}")

        # Regional breakdown
        regional_counts = current_patients.groupby('region').size()
        print("\n  Current patients by region:")
        for region, count in regional_counts.items():
            print(f"    {region}: {count:,}")

        # Age distribution
        print(f"\n  Age statistics (current patients):")
        print(f"    Mean age: {current_patients['age'].mean():.1f} years")
        print(f"    Median age: {current_patients['age'].median():.1f} years")
        print(f"    Age range: {current_patients['age'].min()}-{current_patients['age'].max()} years")


def calculate_survival_statistics(timeline_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate detailed survival statistics from timeline data.

    Parameters
    ----------
    timeline_df : pd.DataFrame
        Patient timeline dataframe

    Returns
    -------
    dict
        Dictionary with survival statistics
    """
    # Get unique patients and their lifespans
    patient_lifespans = timeline_df.groupby('patient_uuid').agg({
        'age': 'max',  # Maximum age reached
        'alive': 'last'  # Final status
    })

    # For deceased patients, their max age is their lifespan
    deceased = patient_lifespans[patient_lifespans['alive'] == False]

    stats = {
        'total_patients': len(patient_lifespans),
        'deceased_patients': len(deceased),
        'mean_lifespan': deceased['age'].mean() if len(deceased) > 0 else None,
        'median_lifespan': deceased['age'].median() if len(deceased) > 0 else None,
        'max_lifespan': deceased['age'].max() if len(deceased) > 0 else None,
        'min_lifespan': deceased['age'].min() if len(deceased) > 0 else None
    }

    return stats
