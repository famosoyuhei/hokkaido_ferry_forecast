#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One-off diagnostic: compare predicted vs actual wind/wave for false-positive
ferry rows in an accuracy-export.json payload (read from stdin).

Usage: cat accuracy-export.json | python3 debug_fp_weather_compare.py
"""
import json
import sys


def main():
    payload = json.load(sys.stdin)
    rows = payload.get('datasets', {}).get('ferry_details', [])
    fps = [r for r in rows if r.get('false_positive')]

    print(f'Total ferry_details rows: {len(rows)}')
    print(f'False positive rows: {len(fps)}')
    print()
    header = f"{'date':<12}{'route':<22}{'service_no':<12}{'pred_risk':<10}{'pred_wind':<11}{'act_wind':<10}{'pred_wave':<11}{'act_wave':<10}"
    print(header)
    for r in fps:
        print(
            f"{r.get('date', ''):<12}"
            f"{r.get('route', ''):<22}"
            f"{r.get('service_no', ''):<12}"
            f"{r.get('predicted_risk', ''):<10}"
            f"{str(r.get('predicted_wind', '')):<11}"
            f"{str(r.get('actual_wind', '')):<10}"
            f"{str(r.get('predicted_wave', '')):<11}"
            f"{str(r.get('actual_wave', '')):<10}"
        )


if __name__ == '__main__':
    main()
