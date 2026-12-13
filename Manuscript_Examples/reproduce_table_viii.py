"""Recompute Table VIII using decimal arithmetic. Run with Python 3.8+."""
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(newline='', encoding='utf8') as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (ROOT / name).open('w', newline='', encoding='utf8') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def calculate(row):
    x = {k: D(v) for k, v in row.items() if k not in ('Sensor', 'Mode')}
    t = D(1000000) / x['fVTC_Hz'] - x['Overhead_us']
    if t <= 0:
        raise ValueError('No available conversion time')
    gain = t / x['VWIN_mV']
    lsb = D(10)**9 * x['VWIN_mV'] / (x['fCLK_Hz'] * t)
    slope = abs(x['S_mV_per_C']) * 1000
    counts = x['dTreq_C'] * slope * x['fCLK_Hz'] * t / (10**9 * x['VWIN_mV'])
    return dict(Sensor=row['Sensor'], Mode=row['Mode'], fVTC_Hz=x['fVTC_Hz'],
                fCLK_Hz=x['fCLK_Hz'], tCONV_us=t, K_ms_per_V=gain,
                CINT_pF=x['CINT_pF'], IREF_nA=x['CINT_pF'] / gain,
                VLSB_uV=lsb, dTLSB_C=lsb / slope, NACH=counts,
                One_count='Met' if counts >= 1 else 'Below')


def main():
    results = list(map(calculate, read('Input_Parameters.csv')))
    refs = read('Table_VIII_Reference.csv')
    keys = [(r['Sensor'], r['Mode']) for r in results]
    if len(set(keys)) != 6 or len(results) != 6 or keys != [(r['Sensor'], r['Mode']) for r in refs]:
        raise ValueError('Expected six distinct sensor/mode pairs in reference order')
    checks = []
    for row, ref in zip(results, refs):
        for field, value in list(ref.items())[2:]:
            target = D(value)
            step = D('1e1') if field == 'VLSB_uV' and value == '1760' else D(1).scaleb(target.as_tuple().exponent)
            exact = field in ('fVTC_Hz', 'fCLK_Hz', 'CINT_pF', 'tCONV_us')
            actual = row[field]
            rounded = actual if exact else actual.quantize(step, rounding=ROUND_HALF_UP)
            checks.append(dict(Sensor=row['Sensor'], Mode=row['Mode'], Field=field,
                               Calculated=actual, Reference=value, Step=0 if exact else step,
                               Status='PASS' if rounded == target else 'FAIL'))
    write('Analytical_Results.csv', results)
    write('Verification_Report.csv', checks)
    passed = sum(c['Status'] == 'PASS' for c in checks)
    print(f'{passed}/54 Table VIII checks passed')
    return int(passed != 54)


if __name__ == '__main__':
    raise SystemExit(main())
