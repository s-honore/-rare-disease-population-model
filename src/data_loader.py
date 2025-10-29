"""
Data loading and preparation for rare disease population modeling.

This module handles loading and preprocessing of:
- UN Population data (births by country and year)
- Human Development Index (HDI) data
- Country-region mappings
- Future population projections
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Tuple, Optional


class PopulationDataLoader:
    """
    Loader for population and HDI data required for disease modeling.
    """

    def __init__(self, data_dir: str = "./data/input"):
        """
        Initialize the data loader.

        Parameters
        ----------
        data_dir : str
            Directory containing input data files
        """
        self.data_dir = Path(data_dir)
        self.population_df = None
        self.hdi_growth_rates = None

    def load_all_data(self) -> pd.DataFrame:
        """
        Load and merge all required datasets.

        Returns
        -------
        pd.DataFrame
            Combined dataframe with population, HDI, and region data

        Raises
        ------
        FileNotFoundError
            If required data files are missing
        """
        print("Loading population data...")
        self._load_historical_population()

        print("Loading region mappings...")
        self._load_region_mappings()

        print("Loading HDI data...")
        self._load_hdi_data()

        print("Loading future population projections...")
        self._load_future_population()

        print("Calculating HDI growth rates...")
        self._calculate_hdi_growth_rates()

        print("Projecting HDI values...")
        self._project_hdi()

        print("Data loading complete!")
        return self.population_df

    def _load_historical_population(self) -> None:
        """
        Load UN historical population data (1950-2023).
        """
        pop_file = self.data_dir / "WPP2024_POP_F01_1_POPULATION_SINGLE_AGE_BOTH_SEXES.xlsx"

        if not pop_file.exists():
            raise FileNotFoundError(
                f"Population data not found: {pop_file}\n"
                "Please download from: https://population.un.org/wpp/Download/Standard/CSV/"
            )

        # Load data, skipping header rows
        self.population_df = pd.read_excel(pop_file, header=16)

        # Filter to country-level data only
        self.population_df = self.population_df.loc[
            self.population_df['Type'] == 'Country/Area'
        ].reset_index(drop=True)

        print(f"  Loaded {self.population_df['ISO3 Alpha-code'].nunique()} countries")
        print(f"  Years: {self.population_df['Year'].min()}-{self.population_df['Year'].max()}")

    def _load_region_mappings(self) -> None:
        """
        Load country-to-region mapping data.
        """
        region_file = self.data_dir / "iso_to_region.csv"

        if not region_file.exists():
            raise FileNotFoundError(f"Region mapping file not found: {region_file}")

        iso_to_reg = pd.read_csv(region_file)

        # Merge with population data
        self.population_df = self.population_df.merge(
            iso_to_reg[['alpha-3', 'region']],
            left_on='ISO3 Alpha-code',
            right_on='alpha-3',
            how='left'
        )

    def _load_hdi_data(self) -> None:
        """
        Load Human Development Index (HDI) data.
        """
        hdi_file = self.data_dir / "HDR23-24_Composite_indices_complete_time_series.csv"

        if not hdi_file.exists():
            raise FileNotFoundError(
                f"HDI data not found: {hdi_file}\n"
                "Please download from: https://hdr.undp.org/data-center/documentation-and-downloads"
            )

        hdi = pd.read_csv(hdi_file, encoding='latin1')

        # Get HDI columns (1990-2022)
        hdi_cols = [f'hdi_{year}' for year in range(1990, 2023)]
        hdi = hdi[['iso3'] + hdi_cols]

        # Merge with population data
        self.population_df = self.population_df.merge(
            hdi, left_on='ISO3 Alpha-code', right_on='iso3', how='left'
        )

        # Fill missing HDI values with regional averages
        self._fill_missing_hdi(hdi_cols)

    def _fill_missing_hdi(self, hdi_cols: list) -> None:
        """
        Fill missing HDI values using regional averages.

        Parameters
        ----------
        hdi_cols : list
            List of HDI column names
        """
        for col in hdi_cols:
            # Calculate regional averages
            regional_means = self.population_df.groupby('region')[col].mean()

            # Fill missing values by region
            for region in self.population_df['region'].dropna().unique():
                region_mask = self.population_df['region'] == region
                region_mean = regional_means[region]
                self.population_df.loc[region_mask, col] = \
                    self.population_df.loc[region_mask, col].fillna(region_mean)

    def _load_future_population(self) -> None:
        """
        Load future population projections (2024+).
        """
        future_file = self.data_dir / "WPP2024_Demographic_Indicators_Medium.csv"

        if not future_file.exists():
            raise FileNotFoundError(f"Future population data not found: {future_file}")

        # Load and filter future data
        future_pop = pd.read_csv(future_file)
        future_pop = future_pop[["ISO3_code", "ISO2_code", "Time", "Births"]]
        future_pop = future_pop.loc[future_pop['Time'] > 2023]

        # Rename columns to match historical data
        future_pop = future_pop.rename(columns={
            'ISO3_code': 'ISO3 Alpha-code',
            'ISO2_code': 'ISO2 Alpha-code',
            'Time': 'Year',
            'Births': 0  # Column name for births (age 0)
        })

        # Concatenate with historical data
        self.population_df = pd.concat(
            [self.population_df, future_pop],
            ignore_index=True
        )

        # Sort by country and year
        self.population_df = self.population_df.sort_values(
            ['ISO3 Alpha-code', 'Year']
        )

        # Forward-fill static columns
        static_cols = ['Variant', 'Region, subregion, country or area *', 'Notes',
                      'Location code', 'SDMX code**', 'Type', 'region']
        self.population_df[static_cols] = \
            self.population_df.groupby('ISO3 Alpha-code')[static_cols].ffill()

        print(f"  Extended to year: {self.population_df['Year'].max()}")

    def _calculate_hdi_growth_rates(self) -> None:
        """
        Calculate average annual HDI growth rates for each country (1990-2022).
        """
        growth_rates = {}

        for _, row in self.population_df.drop_duplicates('ISO3 Alpha-code').iterrows():
            country = row['ISO3 Alpha-code']

            hdi_1990 = row.get('hdi_1990')
            hdi_2022 = row.get('hdi_2022')

            if pd.notna(hdi_1990) and pd.notna(hdi_2022) and hdi_1990 > 0:
                # Calculate compound annual growth rate
                years = 2022 - 1990
                growth_rate = (hdi_2022 / hdi_1990) ** (1 / years) - 1
                growth_rates[country] = growth_rate
            else:
                # Use default if missing data
                growth_rates[country] = 0.005  # 0.5% default

        self.hdi_growth_rates = growth_rates

    def _project_hdi(self) -> None:
        """
        Project HDI values for all years using interpolation and extrapolation.
        """
        self.population_df['projected_hdi'] = self.population_df.apply(
            lambda row: self._get_effective_hdi(row),
            axis=1
        )

    def _get_effective_hdi(self, row: pd.Series,
                          hdi_floor: float = 0.15,
                          pre_discovery_year: int = 1956,
                          reference_year: int = 1992) -> float:
        """
        Calculate effective HDI for a given country-year.

        Logic:
        1) Before disease discovery => 0 (no diagnostic capacity)
        2) Between discovery and reference year => linear interpolation
        3) 1990-2022 => use historical data
        4) Post-2022 => project forward with growth rate

        Parameters
        ----------
        row : pd.Series
            Row from population dataframe
        hdi_floor : float
            Minimum HDI value for any detection
        pre_discovery_year : int
            Year before which HDI is set to 0
        reference_year : int
            First year with reliable HDI data

        Returns
        -------
        float
            Effective HDI value (0 to 1)
        """
        year = int(row['Year'])

        # Case 1: Before disease discovery
        if year < pre_discovery_year:
            return 0.0

        # Case 2: Between discovery and reference year (linear interpolation)
        if pre_discovery_year <= year < reference_year:
            total_years = reference_year - pre_discovery_year
            years_from_discovery = year - pre_discovery_year
            first_hdi = row.get('hdi_1990', 0.5)
            return hdi_floor + (first_hdi - hdi_floor) * (years_from_discovery / total_years)

        # Case 3: Historical HDI data (1990-2022)
        if 1990 <= year <= 2022:
            hdi_col = f'hdi_{year}'
            return row.get(hdi_col, 0.5)

        # Case 4: Future projections
        if year > 2022:
            base_hdi = row.get('hdi_2022', 0.5)
            country_code = row['ISO3 Alpha-code']
            growth_rate = self.hdi_growth_rates.get(country_code, 0.005)

            years_forward = year - 2022
            projected_hdi = base_hdi * (1 + growth_rate) ** years_forward

            # Cap at 1.0 and floor
            return min(1.0, max(hdi_floor, projected_hdi))

        return 0.5  # Fallback
