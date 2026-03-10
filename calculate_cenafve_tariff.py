#!/usr/bin/env python3
"""
CENAFVE Tariff Calculator for PV Systems
=========================================

Calculates the feed-in tariff (CENAFVE) based on Slovak OKTE market prices.

Formula: CENAFVE_ročná = OKTEBL_ročná − 29,90 EUR/MWh

Where OKTEBL is the weighted average price from 09:00-17:00 (periods 36-68)
on the Slovak daily market (SEPS data).

Usage:
    python3 calculate_cenafve_tariff.py <path_to_xlsx_file>
"""

import sys
import openpyxl
from datetime import datetime
from collections import defaultdict


def calculate_cenafve(xlsx_file_path):
    """
    Calculate CENAFVE tariff from OKTE market data XLSX file.

    Args:
        xlsx_file_path: Path to XLSX file with OKTE data

    Returns:
        dict: Contains calculated prices and statistics
    """

    try:
        wb = openpyxl.load_workbook(xlsx_file_path)
        ws = wb['Výsledky']
    except FileNotFoundError:
        print(f"Chyba: Súbor '{xlsx_file_path}' nebol nájdený.")
        return None
    except KeyError:
        print("Chyba: Hárok 'Výsledky' nebol nájdený v XLSX súbore.")
        return None

    # Extract data: periods 36-68 are 09:00-17:00 (PV generation hours)
    # Column K: Price SK (EUR/MWh)
    monthly_data = defaultdict(lambda: {'total_price': 0, 'period_count': 0})

    for row in ws.iter_rows(min_row=2, values_only=True):
        date = row[0]  # Column A
        period_num = row[1]  # Column B
        price = row[10]  # Column K

        if date and period_num and price:
            # Filter for periods 36-68 (09:00-17:00)
            if 36 <= period_num <= 68:
                # Get month and year
                if isinstance(date, datetime):
                    month_key = date.strftime('%Y-%m')
                else:
                    continue

                monthly_data[month_key]['total_price'] += price
                monthly_data[month_key]['period_count'] += 1

    # Calculate overall average
    total_weighted_price = sum(data['total_price'] for data in monthly_data.values())
    total_periods = sum(data['period_count'] for data in monthly_data.values())

    if total_periods == 0:
        print("Chyba: Žiadne dáta v periódach 36-68 nebolo nájdené.")
        return None

    overall_avg_price = total_weighted_price / total_periods

    # Apply formula: CENAFVE = OKTEBL - 29.90
    fve_price_mwh = overall_avg_price - 29.90
    fve_price_kwh = fve_price_mwh / 1000

    return {
        'file': xlsx_file_path,
        'months': dict(monthly_data),
        'overall_avg_price_mwh': overall_avg_price,
        'legislative_deduction': 29.90,
        'fve_price_mwh': fve_price_mwh,
        'fve_price_kwh': fve_price_kwh,
        'total_periods': total_periods,
    }


def print_results(results):
    """Print calculation results in a formatted way."""

    if results is None:
        return

    print("=" * 80)
    print("VÝPOČET CENAFVE - TARIFY ZA DODÁVKU ELEKTRICKEJ ENERGIE DO SIETE")
    print("=" * 80)
    print()
    print(f"Zdrojový súbor: {results['file']}")
    print()

    print("ROZPIS PODĽA MESIACOV (Periody 09:00-17:00):")
    print("-" * 80)

    for month in sorted(results['months'].keys()):
        data = results['months'][month]
        avg_price = data['total_price'] / data['period_count']
        print(f"  {month}:")
        print(f"    Počet periód: {data['period_count']}")
        print(f"    Priemerná cena: {avg_price:8.2f} EUR/MWh")

    print()
    print("=" * 80)
    print("CELKOVÉ VÝSLEDKY")
    print("=" * 80)
    print(f"Celkový počet periód (09:00-17:00): {results['total_periods']}")
    print(f"Vážený priemer OKTE (OKTEBL_ročná): {results['overall_avg_price_mwh']:.2f} EUR/MWh")
    print()

    print("VZOREC:")
    print(f"  CENAFVE = OKTEBL - 29,90")
    print(f"  CENAFVE = {results['overall_avg_price_mwh']:.2f} - 29,90")
    print(f"  CENAFVE = {results['fve_price_mwh']:.2f} EUR/MWh")
    print()

    print("VÝSLEDKY:")
    print(f"  CENAFVE (EUR/MWh): {results['fve_price_mwh']:.2f}")
    print(f"  CENAFVE (EUR/kWh): {results['fve_price_kwh']:.6f}")
    print(f"  CENAFVE (EUR/kWh): {results['fve_price_kwh']:.4f} (zaokrúhlené)")
    print()

    if results['fve_price_kwh'] < 0:
        print("⚠️  POZOR: Negatívna cena!")
        print("   FVE by museli platiť za vloženie do siete.")
    else:
        print(f"✓ ODPORÚČANÁ TARIFA SPÔSOB v kalkulačke: {results['fve_price_kwh']:.4f} EUR/kWh")

    print()
    print("Táto hodnota sa môže zadať do poľa 'Tarifa za kúp (€/kWh)'")
    print("v časti 'Spotreba domácnosti' v kalkulačke.")
    print()


def main():
    """Main entry point."""

    if len(sys.argv) < 2:
        print("Použitie:")
        print(f"  python3 {sys.argv[0]} <cesta_k_xlsx_súboru>")
        print()
        print("Príklad:")
        print(f"  python3 {sys.argv[0]} Prehlad_DT_11-02-2026_11-03-2026.xlsx")
        print()
        sys.exit(1)

    xlsx_file = sys.argv[1]

    results = calculate_cenafve(xlsx_file)
    print_results(results)

    if results and results['fve_price_kwh'] >= 0:
        # Print in a format easy to copy to HTML
        print()
        print("PRE WEBOVÚ KALKULAČKU:")
        print(f"  value=\"{results['fve_price_kwh']:.4f}\"")


if __name__ == '__main__':
    main()
