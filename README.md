# Rare Disease Population Model

A generalizable framework for estimating global prevalence and population dynamics of rare genetic diseases based on birth data, healthcare infrastructure, and survival characteristics.

## Overview

This model provides a methodologically rigorous approach to estimate:
- Historical and projected disease prevalence across countries and regions
- Impact of healthcare system capacity (HDI) on detection rates
- Patient lifecycle simulation incorporating survival distributions
- Geographic and temporal disease burden

### Key Features

- **Generalizable**: Easily adaptable to any rare disease with configurable parameters
- **Data-driven**: Uses UN population data and Human Development Index
- **Methodologically sound**: Implements Zero-Inflated Poisson for case generation and Weibull survival modeling
- **Reproducible**: Configuration-based approach with random seed control
- **Well-documented**: Comprehensive documentation and example notebooks

## Methodology

### 1. HDI-Based Detection Model

The model uses the Human Development Index (HDI) as a proxy for healthcare system capacity, affecting disease detection rates:

- **Pre-discovery era**: No cases before disease characterization/gene discovery
- **Historical period**: Linear interpolation from discovery to modern HDI data
- **Current period**: Actual HDI data (1990-2022)
- **Future projections**: Country-specific growth rates extrapolated

### 2. Zero-Inflated Poisson (ZIP) Case Generation

Accounts for:
- **Structural zeros**: Countries with insufficient healthcare infrastructure
- **Sampling zeros**: Random variation in case occurrence
- **Detection probability**: Increases with HDI

```
P(cases = 0) = (1 - HDI)                     # Structural zero
P(cases = k) = Poisson(λ × (1 + HDI))        # Detection-adjusted rate
```

### 3. Weibull Survival Distribution

Individual patient lifespans modeled using Weibull distribution:
- **Shape parameter (k)**: Controls hazard rate pattern
- **Scale parameter (λ)**: Affects average survival time

Each patient tracked individually through time with unique identifier.

## Installation

### Prerequisites

- Python 3.8 or higher
- ~4GB disk space for input datasets

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/rare-disease-population-model.git
cd rare-disease-population-model
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Download required datasets and place in `data/input/`:
   - [UN Population Data](https://population.un.org/wpp/Download/Standard/CSV/)
     - File: `WPP2024_POP_F01_1_POPULATION_SINGLE_AGE_BOTH_SEXES.xlsx`
   - [HDI Data](https://hdr.undp.org/data-center/documentation-and-downloads)
     - File: `HDR23-24_Composite_indices_complete_time_series.csv`
   - [UN Demographic Indicators](https://population.un.org/wpp/Download/Standard/CSV/)
     - File: `WPP2024_Demographic_Indicators_Medium.csv`
   - Country-region mapping: `iso_to_region.csv` (included in repository)

## Usage

### Quick Start

Run the model with the example Lowe Syndrome configuration:

```bash
cd src
python main.py --config ../config/lowe_syndrome_example.yaml
```

### Custom Disease

1. Copy the template configuration:
```bash
cp config/disease_template.yaml config/my_disease.yaml
```

2. Edit `config/my_disease.yaml` with your disease parameters:
```yaml
disease:
  name: "My Disease"
  discovery_year: 1980
  incidence_rate: 0.00001  # 1 in 100,000

survival:
  shape: 2.0
  scale: 50.0
```

3. Run the model:
```bash
cd src
python main.py --config ../config/my_disease.yaml
```

### Jupyter Notebooks

Explore the methodology interactively:

```bash
jupyter notebook notebooks/01_methodology_overview.ipynb
```

## Configuration Parameters

### Disease Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `name` | Disease name | "Lowe Syndrome" |
| `discovery_year` | Year disease characterized | 1952 |
| `incidence_rate` | Cases per live birth | 0.000002 (1 in 500k) |
| `inheritance_pattern` | Genetic inheritance | "X-linked" |
| `affects_sex` | Primary affected sex | "male" |

### Survival Parameters

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| `shape` | Weibull shape (hazard pattern) | 1.0-3.0 |
| `scale` | Weibull scale (avg survival) | 20-80 years |

### Detection Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `hdi_floor` | Min HDI for detection | 0.15 |
| `hdi_impact` | Use HDI for detection probability | true |

## Output Files

The model generates:

### Data Files
- `patient_timeline.csv`: Complete patient-level timeline (year × patient)
- `model_summary.csv`: Summary statistics and key metrics

### Visualizations
- `hdi_trends.html/png`: HDI trends by region over time
- `detection_probability.html/png`: HDI impact on detection
- `survival_curves.html/png`: Weibull survival curves
- `prevalence_over_time.html/png`: Total prevalence trajectory
- `regional_prevalence_[year].html/png`: Regional distribution
- `age_distribution_[year].html/png`: Age distribution of patients

## Project Structure

```
rare-disease-population-model/
├── README.md
├── LICENSE
├── requirements.txt
├── config/
│   ├── disease_template.yaml
│   └── lowe_syndrome_example.yaml
├── src/
│   ├── __init__.py
│   ├── main.py                  # Main execution script
│   ├── utils.py                 # Configuration and helpers
│   ├── data_loader.py          # Population and HDI data loading
│   ├── case_simulation.py      # ZIP case generation
│   ├── survival_model.py       # Weibull survival modeling
│   ├── hdi_projection.py       # HDI projection and analysis
│   └── visualization.py        # Plotting functions
├── notebooks/
│   ├── 01_methodology_overview.ipynb
│   └── 02_example_lowe_syndrome.ipynb
├── data/
│   ├── input/                  # UN and HDI data files
│   └── output/                 # Model results
└── docs/
    ├── methodology.md          # Detailed methodology
    ├── parameters.md           # Parameter guide
    └── validation.md           # Validation approaches
```

## Validation

See `docs/validation.md` for approaches to validate model outputs:
- Comparison with patient registries
- Sensitivity analysis on key parameters
- Cross-validation with published prevalence estimates
- Uncertainty quantification

## Citation

If you use this model in your research, please cite:

```bibtex
@software{rare_disease_model,
  title = {Rare Disease Population Model: A Framework for Estimating Global Disease Burden},
  author = {Your Name},
  year = {2025},
  url = {https://github.com/yourusername/rare-disease-population-model}
}
```

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request with clear description

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Acknowledgments

- UN Population Division for demographic data
- UN Development Programme for HDI data
- Scientific community for disease-specific parameter estimates

## Contact

For questions or collaborations:
- Open an issue on GitHub
- Email: your.email@example.com

## Disclaimer

This model is intended for research and educational purposes. Prevalence estimates should be interpreted with appropriate uncertainty and validated against real-world data where available.
