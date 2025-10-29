"""
Main script for running the rare disease population model.

This script orchestrates the complete modeling pipeline:
1. Load configuration and data
2. Simulate disease cases
3. Model patient survival
4. Generate visualizations
5. Export results
"""

import sys
import argparse
from pathlib import Path
import pandas as pd

# Import model components
from utils import load_config, create_output_dir, set_random_seed
from data_loader import PopulationDataLoader
from case_simulation import CaseSimulator, analyze_case_distribution
from survival_model import SurvivalModel, calculate_survival_statistics
from hdi_projection import create_hdi_discovery_figure, plot_detection_probability
from visualization import create_summary_dashboard


def run_model(config_path: str, data_dir: str = "./data/input") -> pd.DataFrame:
    """
    Run the complete rare disease population model.

    Parameters
    ----------
    config_path : str
        Path to disease configuration YAML file
    data_dir : str
        Directory containing input data files

    Returns
    -------
    pd.DataFrame
        Timeline dataframe with patient-level results
    """
    print("=" * 70)
    print("RARE DISEASE POPULATION MODEL")
    print("=" * 70)

    # 1. Load configuration
    print("\n[1/6] Loading configuration...")
    config = load_config(config_path)
    disease_name = config['disease']['name']
    print(f"  Disease: {disease_name}")
    print(f"  Incidence rate: {config['disease']['incidence_rate']}")
    print(f"  Discovery year: {config['disease'].get('discovery_year', 'N/A')}")

    # Set random seed for reproducibility
    seed = config['simulation'].get('random_seed')
    set_random_seed(seed)

    # Create output directory
    output_dir = create_output_dir(config)
    print(f"  Output directory: {output_dir}")

    # 2. Load population and HDI data
    print("\n[2/6] Loading population and HDI data...")
    loader = PopulationDataLoader(data_dir=data_dir)
    population_df = loader.load_all_data()

    # 3. Simulate disease cases
    print("\n[3/6] Simulating disease cases...")
    simulator = CaseSimulator(config)
    simulated_df = simulator.simulate_cases(population_df)

    # Analyze case distribution
    case_analysis = analyze_case_distribution(simulated_df)
    print(f"\n  Case analysis:")
    print(f"    Total cases: {case_analysis['total_cases']:,}")
    print(f"    Zero-case years: {case_analysis['zero_case_years']:,} ({case_analysis['proportion_zero']:.1%})")

    # 4. Simulate patient survival
    print("\n[4/6] Simulating patient lifecycles...")
    survival = SurvivalModel(config)
    timeline_df = survival.simulate_lifecycle(simulated_df)

    # Calculate survival statistics
    survival_stats = calculate_survival_statistics(timeline_df)
    print(f"\n  Survival statistics (deceased patients):")
    if survival_stats['deceased_patients'] > 0:
        print(f"    Mean lifespan: {survival_stats['mean_lifespan']:.1f} years")
        print(f"    Median lifespan: {survival_stats['median_lifespan']:.1f} years")

    # 5. Generate visualizations
    print("\n[5/6] Generating visualizations...")
    if config.get('output', {}).get('generate_plots', True):
        # HDI trends with discovery marker
        if config['disease'].get('discovery_year'):
            create_hdi_discovery_figure(
                population_df,
                config['disease']['discovery_year'],
                output_dir=output_dir
            )

        # Detection probability curve
        plot_detection_probability(
            population_df['projected_hdi'],
            output_dir=output_dir
        )

        # Summary dashboard
        create_summary_dashboard(timeline_df, config, output_dir=output_dir)

    # 6. Export results
    print("\n[6/6] Exporting results...")
    if config.get('output', {}).get('export_timeline', True):
        timeline_path = output_dir / "patient_timeline.csv"
        timeline_df.to_csv(timeline_path, index=False)
        print(f"  Timeline saved: {timeline_path}")

    if config.get('output', {}).get('export_summary', True):
        # Create summary statistics
        summary = create_summary_statistics(timeline_df, config, case_analysis, survival_stats)
        summary_path = output_dir / "model_summary.csv"
        summary.to_csv(summary_path, index=False)
        print(f"  Summary saved: {summary_path}")

    print("\n" + "=" * 70)
    print("MODEL COMPLETE!")
    print("=" * 70)

    return timeline_df


def create_summary_statistics(timeline_df: pd.DataFrame,
                              config: dict,
                              case_analysis: dict,
                              survival_stats: dict) -> pd.DataFrame:
    """
    Create summary statistics table.

    Parameters
    ----------
    timeline_df : pd.DataFrame
        Patient timeline dataframe
    config : dict
        Disease configuration
    case_analysis : dict
        Case simulation analysis
    survival_stats : dict
        Survival statistics

    Returns
    -------
    pd.DataFrame
        Summary statistics
    """
    current_year = timeline_df['year'].max()
    current_patients = timeline_df[
        (timeline_df['year'] == current_year) &
        (timeline_df['alive'] == True)
    ]

    regional_counts = current_patients.groupby('region').size()

    summary_data = {
        'Metric': [
            'Disease Name',
            'Incidence Rate',
            'Discovery Year',
            'Simulation Period',
            'Total Cases Simulated',
            'Total Unique Patients',
            f'Patients Alive ({current_year})',
            'Mean Lifespan (deceased)',
            'Median Lifespan (deceased)',
        ],
        'Value': [
            config['disease']['name'],
            config['disease']['incidence_rate'],
            config['disease'].get('discovery_year', 'N/A'),
            f"{config['simulation']['start_year']}-{config['simulation']['end_year']}",
            case_analysis['total_cases'],
            survival_stats['total_patients'],
            len(current_patients),
            f"{survival_stats['mean_lifespan']:.1f}" if survival_stats['mean_lifespan'] else 'N/A',
            f"{survival_stats['median_lifespan']:.1f}" if survival_stats['median_lifespan'] else 'N/A',
        ]
    }

    # Add regional breakdown
    for region, count in regional_counts.items():
        summary_data['Metric'].append(f'  {region}')
        summary_data['Value'].append(count)

    return pd.DataFrame(summary_data)


def main():
    """Main entry point for command-line execution."""
    parser = argparse.ArgumentParser(
        description='Run rare disease population model',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run with Lowe syndrome configuration
  python main.py --config ../config/lowe_syndrome_example.yaml

  # Run with custom data directory
  python main.py --config ../config/lowe_syndrome_example.yaml --data-dir /path/to/data
        """
    )

    parser.add_argument(
        '--config',
        type=str,
        required=True,
        help='Path to disease configuration YAML file'
    )

    parser.add_argument(
        '--data-dir',
        type=str,
        default='./data/input',
        help='Directory containing input data files (default: ./data/input)'
    )

    args = parser.parse_args()

    # Run the model
    try:
        timeline_df = run_model(args.config, args.data_dir)
        return 0
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
