#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One-off diagnostic: how often does "calm wind, high wave" lead to
CANCELLED vs OPERATED, across the whole reliable accuracy history
(2026-04-05 onward)? Reads an accuracy-export.json payload from stdin.

Usage: cat accuracy-export.json | python3 debug_calm_wind_high_wave.py
"""
import json
import sys


def main():
    payload = json.load(sys.stdin)
    rows = payload.get('datasets', {}).get('ferry_details', [])

    reliable = [r for r in rows if (r.get('date') or '') >= '2026-04-05']
    with_actual = [
        r for r in reliable
        if r.get('actual_wind') is not None and r.get('actual_wave') is not None
    ]

    calm_wind = [r for r in with_actual if r['actual_wind'] < 8]

    print(f'Total ferry_details rows (>=2026-04-05): {len(reliable)}')
    print(f'Rows with both actual_wind/actual_wave: {len(with_actual)}')
    print(f'Rows with actual_wind < 8 m/s: {len(calm_wind)}')
    print()

    buckets = [
        ('wave < 1.5', lambda w: w < 1.5),
        ('1.5 <= wave < 2.0', lambda w: 1.5 <= w < 2.0),
        ('2.0 <= wave < 2.5', lambda w: 2.0 <= w < 2.5),
        ('2.5 <= wave < 3.0', lambda w: 2.5 <= w < 3.0),
        ('wave >= 3.0', lambda w: w >= 3.0),
    ]

    print(f"{'wave bucket':<20}{'total':<8}{'cancelled':<12}{'cancel %':<10}")
    for label, pred in buckets:
        bucket_rows = [r for r in calm_wind if pred(r['actual_wave'])]
        total = len(bucket_rows)
        if total == 0:
            print(f"{label:<20}{0:<8}{0:<12}{'n/a':<10}")
            continue
        cancelled = sum(1 for r in bucket_rows if r.get('actual_status') == 'CANCELLED')
        pct = cancelled / total * 100
        print(f"{label:<20}{total:<8}{cancelled:<12}{pct:<10.1f}")

    print()
    print('Calm-wind (<8 m/s) CANCELLED rows, by date:')
    print(f"{'date':<12}{'route':<22}{'service_no':<12}{'act_wind':<10}{'act_wave':<10}")
    cancelled_calm = [r for r in calm_wind if r.get('actual_status') == 'CANCELLED']
    seen_dates = set()
    for r in cancelled_calm:
        seen_dates.add(r.get('date'))
        print(
            f"{r.get('date', ''):<12}"
            f"{r.get('route', ''):<22}"
            f"{r.get('service_no', ''):<12}"
            f"{str(r.get('actual_wind', '')):<10}"
            f"{str(r.get('actual_wave', '')):<10}"
        )
    print()
    print(f'Distinct dates with a calm-wind CANCELLED sailing: {sorted(seen_dates)}')


if __name__ == '__main__':
    main()
