# WIND: Wastewater INfluent Dynamics

WIND simulates wastewater influent flow from three components: base wastewater flow (BWF), direct runoff, and infiltration. After these components are summed, the total flow is routed through the sewer system to represent attenuation and delay.

Rainfall is expressed in millimetres per input interval, time in seconds, and discharge in cubic metres per second.

## Folder structure

```text
input/
    example.csv
output/
    output.csv
wind_model/
    __init__.py
    bwf.py
    direct_runoff.py
    infiltration.py
    routing.py
README.md
WIND_modular.ipynb
```

`WIND_modular.ipynb` contains the settings, parameters, simulation steps, and output export. The `wind_model` folder contains the process calculations.

## Running the model

Open `WIND_modular.ipynb` in a Python notebook environment with NumPy and pandas available.

The notebook follows five sections:

1. Imports and user settings.
2. Model parameters.
3. Input reading and validation.
4. Component simulation and routing.
5. Output saving.

Set the input filename, interval duration, model options, and parameters, then select **Run All Cells**. Each run replaces `output/output.csv`.

Input and output paths are relative to the notebook folder.

## Input data

The input CSV uses the following column order:

| Column | Content | Units |
|---|---|---|
| First | `Date` | Date or timestamp |
| Second | Rainfall depth per input interval | mm |
| Third, when seasonal correction is enabled | Seasonal correction factor | Dimensionless |

The timestamp column must be named `Date`. Rainfall and seasonal factors are read by column position, regardless of their headings.

`DT_S` specifies the duration of each input interval:

- Hourly data: `DT_S = 3600`.
- Daily data: `DT_S = 86400`.

The interval must match the rainfall data resolution. Rainfall is not resampled. Empty rainfall cells, negative rainfall, and invalid timestamps raise an error.

### Missing rainfall intervals

Missing timestamp intervals are reported and skipped. Model states do not advance through the missing elapsed time. The next available record advances storage, rainfall memory, and routing by one `DT_S`.

Missing rainfall is neither estimated nor assumed to be zero. Gaps can therefore affect subsequent simulated flows.

## Model settings

| Setting | Description |
|---|---|
| `BWF_MODE` | Selects constant or population-based BWF |
| `SEWER_SYSTEM` | Selects `SSS` or `CSS`; direct runoff is excluded for `SSS` |
| `INFILTRATION_METHOD` | Selects `reservoir` or `exponential` |
| `USE_SEASONAL` | Enables seasonal correction of infiltration |
| `ROUTING_ENABLED` | Controls whether sewer routing is applied |

### Base wastewater flow

Constant mode uses a specified BWF value in m³/s.

Population mode combines domestic wastewater production, calculated from population and per-capita production, with industrial wastewater. Calendar-based household and industrial patterns are applied in population mode. Constant mode has no temporal multipliers.

The constant BWF value and population-based parameters are independent settings.

### Direct runoff

Direct runoff is calculated from rainfall depth and a runoff gain. It is included for combined sewer systems (`CSS`) and excluded for separate sewer systems (`SSS`).

### Infiltration

The reservoir method stores rainfall and calculates infiltration release and loss from available storage.

The exponential method represents rainfall memory that decreases over time while accumulating new rainfall.

Separate parameter dictionaries are provided for the two methods, including their associated direct-runoff gain, seasonal exponent, and routing residence time.

### Seasonal correction

Seasonal correction adjusts infiltration using the supplied seasonal factor and the exponent `alpha`.

When enabled, the third input column must contain finite, nonnegative seasonal factors. A factor of 1.00 leaves infiltration unchanged. Seasonal factors are supplied as inputs; the notebook does not estimate them.

### Sewer routing

After BWF, direct runoff, and infiltration are summed, the total flow is routed through a linear sewer reservoir. The residence-time parameter controls attenuation and delay. Initial routed discharge equals the first total inflow.

## Parameter units

| Parameter | Meaning | Units |
|---|---|---|
| `BWF` | Constant base wastewater flow | m³/s |
| `POPULATION` | Population served | persons |
| `PER_CAPITA` | Domestic wastewater production per person | m³/person/day |
| `INDUSTRIAL_DAILY` | Industrial wastewater production | m³/day |
| `Kinf` | Infiltration depth-to-volume gain | m³/mm |
| `Kdirect` | Direct-runoff depth-to-volume gain | m³/mm |
| `a_inf` | Reservoir release fraction per interval | Dimensionless |
| `a_loss` | Reservoir loss fraction per interval | Dimensionless |
| `threshold_mm` | Reservoir infiltration threshold | mm |
| `kd` | Exponential decay rate | s⁻¹ |
| `alpha` | Seasonal correction exponent | Dimensionless |
| `KR_s` | Routing residence time | s |
| `INITIAL_STORAGE_MM` | Initial reservoir storage or rainfall memory | mm |

Reservoir fractions must be nonnegative and satisfy **`a_inf + a_loss ≤ 1.00`**.

Parameter values depend on the application and temporal resolution. Reservoir fractions apply once per input interval. Changing the interval duration or model assumptions may require recalibration.

## Output

`output/output.csv` contains:

| Column | Description |
|---|---|
| `Date` | Input timestamp |
| `dt_s` | Interval duration in seconds |
| `Rainfall_mm` | Rainfall depth per interval |
| `Q_BWF_m3_s` | Base wastewater flow |
| `Q_direct_m3_s` | Direct runoff |
| `Q_infiltration_m3_s` | Infiltration |
| `Q_before_routing_m3_s` | Sum of the three components |
| `Q_discharge_m3_s` | Final simulated discharge |

Output retains the input time resolution.
