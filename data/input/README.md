# Input Data Directory

This directory should contain the required input datasets for the model to run.

## Required Files

### 1. UN Population Data (Historical)

**File**: `WPP2024_POP_F01_1_POPULATION_SINGLE_AGE_BOTH_SEXES.xlsx`

**Source**: [UN World Population Prospects 2024](https://population.un.org/wpp/Download/Standard/CSV/)

**Description**: Historical population data by single-year age groups (1950-2023) for all countries.

**Download Instructions**:
1. Visit https://population.un.org/wpp/Download/Standard/CSV/
2. Navigate to "Population" section
3. Download "Population by Age and Sex (annual)" in Excel format
4. Place file in this directory

**File size**: ~200 MB

---

### 2. UN Demographic Indicators (Future Projections)

**File**: `WPP2024_Demographic_Indicators_Medium.csv`

**Source**: [UN World Population Prospects 2024](https://population.un.org/wpp/Download/Standard/CSV/)

**Description**: Future demographic projections including births (2024-2100).

**Download Instructions**:
1. Visit https://population.un.org/wpp/Download/Standard/CSV/
2. Navigate to "Demographic Indicators" section
3. Download "Demographic Indicators (Medium variant)" in CSV format
4. Place file in this directory

**File size**: ~50 MB

---

### 3. Human Development Index (HDI) Data

**File**: `HDR23-24_Composite_indices_complete_time_series.csv`

**Source**: [UN Development Programme - Human Development Report](https://hdr.undp.org/data-center/documentation-and-downloads)

**Description**: HDI values for all countries (1990-2022).

**Download Instructions**:
1. Visit https://hdr.undp.org/data-center/documentation-and-downloads
2. Navigate to "Human Development Index (HDI)" section
3. Download "Complete time series" in CSV format
4. Place file in this directory

**File size**: ~5 MB

---

### 4. Country-Region Mapping

**File**: `iso_to_region.csv`

**Source**: Included in repository

**Description**: Mapping of ISO country codes to geographic regions.

**Format**: CSV with columns:
- `alpha-3`: ISO 3-letter country code
- `region`: Geographic region name

**Note**: This file should already be included in the repository. If missing, it can be obtained from [ISO country code datasets](https://github.com/lukes/ISO-3166-Countries-with-Regional-Codes).

---

## Data Preparation Checklist

Before running the model, ensure:

- [ ] All four required files are in this directory
- [ ] Files are unmodified from source (original format and encoding)
- [ ] Sufficient disk space (~4GB free)
- [ ] Files are not corrupted (verify file sizes match approximately)

## File Verification

After downloading, verify files exist:

```bash
ls -lh
```

Expected output should show:
```
WPP2024_POP_F01_1_POPULATION_SINGLE_AGE_BOTH_SEXES.xlsx  (~200 MB)
WPP2024_Demographic_Indicators_Medium.csv                (~50 MB)
HDR23-24_Composite_indices_complete_time_series.csv      (~5 MB)
iso_to_region.csv                                        (~10 KB)
```

## Troubleshooting

### File Not Found Errors

If you encounter errors about missing files:
1. Check file names match exactly (case-sensitive)
2. Ensure files are in `data/input/` directory
3. Verify files are not in subdirectories

### Encoding Issues

If you encounter encoding errors with CSV files:
- Try opening in a text editor and saving with UTF-8 encoding
- Original HDI file uses 'latin1' encoding (handled by the model)

### Download Issues

If UN websites are unavailable:
- Try accessing via institutional proxy
- Check for mirror sites
- Contact dataset maintainers for alternative access

## Updates

These datasets are updated annually. To use newer data:
1. Download latest versions from source websites
2. Rename files to match expected names (or update config)
3. Re-run the model

Latest dataset versions as of project creation:
- UN Population: 2024 revision
- HDI: 2023-2024 report

## License and Attribution

Please cite original data sources in any publications:

**UN Population Data**:
```
United Nations, Department of Economic and Social Affairs, Population Division (2024).
World Population Prospects 2024, Online Edition.
```

**HDI Data**:
```
UNDP (2024). Human Development Report 2023-2024.
United Nations Development Programme, New York.
```
