# Methodology Documentation

## Overview

This document provides detailed technical documentation of the methodological approach used in the Rare Disease Population Model.

## Conceptual Framework

The model estimates disease prevalence through a multi-stage process:

1. **Healthcare Capacity Assessment**: Model diagnostic capability using HDI
2. **Case Generation**: Simulate new cases accounting for detection rates
3. **Survival Modeling**: Track individual patient lifecycles
4. **Population Dynamics**: Aggregate to population-level metrics

## 1. Human Development Index (HDI) Integration

### Rationale

The Human Development Index serves as a proxy for healthcare system capacity, which directly impacts:
- Availability of diagnostic testing
- Access to specialist care
- Disease awareness among healthcare providers
- Quality of medical records and registries

### HDI Projection Method

For each country-year combination, HDI is calculated as follows:

#### Pre-Discovery Period (year < discovery_year)
```
HDI = 0
```
*Rationale*: No diagnostic capacity existed before disease characterization.

#### Discovery to Reference Period (discovery_year ≤ year < 1990)
```
HDI = hdi_floor + (hdi_1990 - hdi_floor) × (year - discovery_year) / (1990 - discovery_year)
```
*Rationale*: Linear interpolation from minimal capacity to first measured HDI.

#### Historical Period (1990 ≤ year ≤ 2022)
```
HDI = hdi_observed[year]
```
*Rationale*: Use actual measured HDI values from UN data.

#### Future Projection (year > 2022)
```
growth_rate = (hdi_2022 / hdi_1990)^(1/32) - 1
HDI = hdi_2022 × (1 + growth_rate)^(year - 2022)
```
*Constraints*: `0 ≤ HDI ≤ 1`

*Rationale*: Country-specific growth rates account for historical trends.

### Missing Data Handling

Countries with missing HDI data use regional averages:
```
hdi_country = mean(hdi_region) if hdi_country is NaN
```

## 2. Zero-Inflated Poisson (ZIP) Case Generation

### Model Specification

The ZIP model accounts for two sources of zeros:

1. **Structural zeros**: Countries with insufficient healthcare to detect any cases
2. **Sampling zeros**: Countries where no cases occur by chance

### Mathematical Formulation

For country *c* in year *t* with birth population *N*:

**Zero-inflation probability**:
```
π(c,t) = 1 - HDI(c,t)
```

**Case generation process**:
```
If random() < π(c,t):
    cases = 0  # Structural zero
Else:
    λ = N × incidence_rate × (1 + HDI(c,t))
    cases ~ Poisson(λ)
```

### Interpretation

- **Detection multiplier**: `(1 + HDI)` ranges from 1.0 (HDI=0) to 2.0 (HDI=1)
- Low HDI → high probability of structural zero
- High HDI → better detection → higher effective case count

### Example

Consider a country with:
- Birth population: 1,000,000
- Incidence rate: 1/500,000 (0.000002)
- HDI: 0.7

```
Zero-inflation probability = 1 - 0.7 = 0.3 (30% chance of structural zero)

If not structural zero:
  λ = 1,000,000 × 0.000002 × (1 + 0.7) = 3.4
  cases ~ Poisson(3.4)
  Expected cases ≈ 3-4
```

## 3. Weibull Survival Distribution

### Model Specification

Individual patient lifespans follow a Weibull distribution:

```
f(t; k, λ) = (k/λ) × (t/λ)^(k-1) × exp(-(t/λ)^k)
```

Where:
- **k** (shape): Controls the hazard rate pattern
- **λ** (scale): Affects average survival time
- **t**: Time (age)

### Shape Parameter Interpretation

| k value | Interpretation | Hazard Pattern |
|---------|----------------|----------------|
| k < 1 | Infant mortality dominates | Decreasing hazard |
| k = 1 | Constant hazard (exponential) | Flat hazard |
| k > 1 | Aging effects dominate | Increasing hazard |

For most genetic diseases: `1 < k < 3`

### Scale Parameter

The scale parameter λ is related to mean survival:

```
mean_survival = λ × Γ(1 + 1/k)
median_survival = λ × (ln(2))^(1/k)
```

Where Γ is the gamma function.

### Implementation

For each new case:
```python
raw_sample = numpy.random.weibull(shape)
lifespan = scale × raw_sample
```

Each patient assigned:
- Unique identifier (UUID)
- Birth year
- Death age (from Weibull draw)
- Country and region

## 4. Population Dynamics

### Timeline Construction

For each simulation year *t*:

1. **Generate new cases** using ZIP model
2. **Update all patients**:
   ```python
   for each patient:
       age = current_year - birth_year
       alive = (age < death_age)
   ```
3. **Record state**: (year, patient_id, age, alive)

### Prevalence Calculation

**Point prevalence** at year *t*:
```
prevalence(t) = count(patients where alive=True and year=t)
```

**Age-stratified prevalence**:
```
prevalence(t, age_group) = count(patients where alive=True and year=t and age ∈ age_group)
```

## 5. Uncertainty and Sensitivity

### Sources of Uncertainty

1. **Parameter uncertainty**: Incidence rate, survival parameters
2. **Model uncertainty**: Functional form assumptions
3. **Data uncertainty**: Population counts, HDI measurements
4. **Stochastic uncertainty**: Random sampling variation

### Sensitivity Analysis Recommendations

Test model sensitivity to:
- Incidence rate (±50%)
- Survival shape and scale (±20%)
- HDI floor value (0.1 to 0.3)
- Discovery year (±5 years)

### Validation Approaches

1. **Internal validation**:
   - Compare prevalence trends across regions
   - Check consistency with demographic patterns

2. **External validation**:
   - Compare with patient registries (where available)
   - Benchmark against published prevalence estimates
   - Validate with clinical expert knowledge

3. **Cross-validation**:
   - Fit model to early time period
   - Predict later period
   - Compare predicted vs. observed

## 6. Assumptions and Limitations

### Key Assumptions

1. **HDI as proxy**: HDI adequately represents healthcare capacity for rare disease diagnosis
2. **Constant incidence**: Birth incidence rate remains stable over time
3. **Independence**: Cases occur independently across countries
4. **Homogeneity**: All patients within a country have same detection probability
5. **Survival independence**: Survival distribution same across all countries

### Limitations

1. **Underreporting**: Model cannot capture unreported cases in low-HDI countries
2. **Diagnostic delays**: Model assumes diagnosis at birth (may miss late diagnoses)
3. **Migration**: Does not account for patient migration between countries
4. **Treatment effects**: Survival distribution assumes no effective treatments
5. **Genetic drift**: Does not model changes in genetic prevalence over time

### Recommended Use Cases

✅ **Appropriate for**:
- Global burden of disease estimation
- Regional prevalence comparison
- Long-term trends assessment
- Healthcare planning and resource allocation

❌ **Not appropriate for**:
- Precise country-level prevalence (especially low HDI)
- Short-term forecasting
- Clinical trial recruitment estimates
- Individual patient risk assessment

## 7. Extensions and Future Work

### Potential Enhancements

1. **Treatment modeling**: Incorporate survival improvements from therapies
2. **Diagnostic delays**: Model time from birth to diagnosis
3. **Genetic carrier modeling**: Track carrier prevalence for recessive diseases
4. **Migration flows**: Account for patient movement between countries
5. **Healthcare access tiers**: More granular than HDI (urban/rural, income levels)
6. **Bayesian framework**: Quantify parameter uncertainty
7. **Spatial correlation**: Model regional disease clusters

### Data Requirements for Extensions

- Treatment access and efficacy data
- Diagnostic pathway information
- Migration statistics
- Sub-national healthcare indicators
- Genetic testing availability metrics

## References

1. **Zero-Inflated Poisson Models**:
   - Lambert, D. (1992). "Zero-inflated Poisson regression, with an application to defects in manufacturing." Technometrics, 34(1), 1-14.

2. **Weibull Survival Analysis**:
   - Weibull, W. (1951). "A statistical distribution function of wide applicability." Journal of Applied Mechanics, 18(3), 293-297.

3. **Human Development Index**:
   - UNDP (2024). Human Development Report 2023-2024. United Nations Development Programme.

4. **Disease Prevalence Modeling**:
   - Genetic and Rare Diseases Information Center (GARD), NIH.
