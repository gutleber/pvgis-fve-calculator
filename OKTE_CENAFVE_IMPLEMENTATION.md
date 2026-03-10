# CENAFVE Tariff Integration - Implementation Guide

## Overview

The FVE (Photovoltaic) calculator now includes a **market-based feed-in tariff** calculated according to Slovak legislation using OKTE (Slovak daily market) prices.

## Legislative Foundation

**Law Reference:** Výpočet ceny za dodávku elektrickej energie do siete

### Formula

```
CENAFVE_ročná = OKTEBL_ročná − 29,90 EUR/MWh
```

Where:

- **CENAFVE_ročná** = Annual fee-in tariff for grid injection of renewable energy
- **OKTEBL_ročná** = Annual weighted average of Slovak daily market prices
- **29,90 EUR/MWh** = Legislative deduction per MWh
- **Calculation period** = 09:00 - 17:00 (market periods 36-68) for solar generation hours

### Weighted Average Formula

```
OKTEBL_ročná = Σ(OKTEBL_m × Qm) / ΣQm
```

Where:
- **OKTEBL_m** = Average daily market price for month m (09:00-17:00 only)
- **Qm** = Total electricity volume delivered in month m

## Current Implementation (Feb-Mar 2026)

### Calculated Values

Based on XLSX data: `Prehlad_DT_11-02-2026_11-03-2026.xlsx`

| Metric | Value |
|--------|-------|
| **OKTE Average (Feb 2026)** | 95.68 EUR/MWh |
| **OKTE Average (Mar 2026)** | 57.38 EUR/MWh |
| **Overall Weighted Average** | 82.14 EUR/MWh |
| **Legislative Deduction** | -29.90 EUR/MWh |
| **CENAFVE Result** | 52.24 EUR/MWh |
| **CENAFVE (€/kWh)** | **0.0522 €/kWh** |

### Integration in Calculator

The calculator has been updated with:

1. **Input Field:**
   - Field: `feedInTariff`
   - Default value: `0.0522` EUR/kWh
   - Label: "Tarifa za kúp (€/kWh) - CENAFVE podľa OKTE"

2. **Consumption Coverage Calculation:**
   - Calculates realistic savings based on actual consumption coverage
   - Accounts for excess production sold to grid at CENAFVE rate
   - Separates:
     - Energy offset from consumption (saves at buy price)
     - Excess energy sold (earns at CENAFVE tariff)

3. **Financial Metrics:**
   - Annual savings from grid offset
   - Annual revenue from excess feed-in
   - Net income considering both sources
   - 25-year ROI including all feed-in revenue

## Updating the Tariff

### Automatic Calculation Script

A Python utility is provided to automatically calculate CENAFVE from new OKTE data files:

```bash
python3 calculate_cenafve_tariff.py <path_to_xlsx_file>
```

**Example:**
```bash
python3 calculate_cenafve_tariff.py Prehlad_DT_01-04-2026_30-04-2026.xlsx
```

**Output:**
- Detailed breakdown by month
- Weighted average calculation
- CENAFVE in both EUR/MWh and EUR/kWh
- Ready-to-copy HTML value format

### Manual Update Steps

1. Obtain latest OKTE data from SEPS (Slovenská elektrizačná prevádzkovateľská spoločnosť)
2. Run the calculation script
3. Copy the `value="X.XXXX"` output
4. Update in `pvgis_calculator_site.html`:
   ```html
   <input type="number" id="feedInTariff" value="0.0522" ...>
                                                 ^^^^^^
                                              Update this
   ```

## File Structure

```
/home/gutleber/fve/
├── pvgis_calculator_site.html          # Main calculator with CENAFVE integration
├── calculate_cenafve_tariff.py         # Utility to calculate tariff from XLSX
├── Prehlad_DT_11-02-2026_11-03-2026.xlsx  # OKTE market data
└── OKTE_CENAFVE_IMPLEMENTATION.md      # This file
```

## Calculator Usage

### Input Section: "🏠 Spotreba domácnosti"

Three input fields:
1. **Ročná spotreba (kWh/rok)** - Annual household consumption
   - Default: 8000 kWh (as requested)
   - Adjustable based on actual consumption

2. **Tarifa za kúp (€/kWh)** - Feed-in tariff
   - Current: 0.0522 EUR/kWh (CENAFVE calculated)
   - Updates based on OKTE market data

3. *(Inherited from previous implementation)*
   - System cost, electricity price, yearly production, etc.

### Output Section: "🏠 Pokrytie spotreby"

Displays:
- **Coverage percentage** - What % of consumption is met by PV
- **Covered consumption** - kWh offset from grid (saves money)
- **Supplemental consumption** - Still needs to buy from grid
- **Excess production** - Can be sold to grid (earns money)
- **Financial breakdown:**
  - Savings from consumption offset
  - Cost of supplemental grid purchase
  - Revenue from feed-in sales
  - Net first-year income

## Example Scenario

**Input:**
- Annual consumption: 8,000 kWh
- Annual PV production: 10,300 kWh
- Electricity buy price: 0.202 €/kWh
- Feed-in tariff (CENAFVE): 0.0522 €/kWh

**Output (Year 1):**
- Coverage: 128.75% (surplus system)
- Covered consumption: 8,000 kWh → Saves €1,616
- Excess production: 2,300 kWh → Earns €120
- Net annual income: €1,731 (after maintenance)

## Technical Notes

### Calculation Accuracy

The calculation is based on:
- **Exact OKTE data** from Slovak daily market
- **Correct time periods** (36-68 = 09:00-17:00)
- **Weighted averaging** by volume (if available)
- **Current legislation** (29.90 EUR/MWh deduction)

### Limitations

- CENAFVE can become **negative** if OKTE prices drop below 29.90 EUR/MWh
- In such cases, FVE operators pay to inject excess energy
- The calculator will show this condition and adjust calculations accordingly
- Consider battery storage or grid pricing dynamics in such scenarios

### Future Enhancements

Possible improvements:
1. **Automatic XLSX parsing** on calculator load
2. **Month-specific tariffs** instead of annual average
3. **Season-adjusted calculations** (winter vs. summer)
4. **Policy change alerts** for legislative adjustments
5. **Historical tariff tracking** for trend analysis

## Data Sources

- **OKTE Data:** SEPS (Slovak Electricity Operator)
  - Website: https://www.seps.sk/
  - Daily market results: https://www.okte.sk/

## Legislation References

- Act on Energy from Renewable Sources
- Decree on Support for Energy from Renewable Sources
- SEPS Methodology for CENAFVE Calculation

## Support

For questions or tariff updates, reference:
1. Run `python3 calculate_cenafve_tariff.py --help` for script usage
2. Check SEPS website for latest OKTE data
3. Review calculator documentation in HTML file
4. Verify legislative requirements for any changes

---

**Last Updated:** March 2026
**Version:** 2.0 (with CENAFVE integration)
**Status:** Production Ready
