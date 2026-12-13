# Reproduce Table IX · BPEX-106994

The v4.0.0 archive calls these same cases Table VIII. The original filenames remain valid. Open VTC_Design_Explorer_v4_0.html offline, select **Manuscript Examples**, and click **Reproduce Table IX**. Load a row to see its plots. Running the optimizer replaces that point.

For an independent check, run this command from the repository root with Python 3.8 or newer. No packages are required.

```sh
python3 Manuscript_Examples/reproduce_table_viii.py
```

The script reads Input_Parameters.csv and Table_VIII_Reference.csv. It overwrites Analytical_Results.csv and Verification_Report.csv in this directory. Expect 54/54 checks and exit code zero. The HTML embeds the same inputs and reference for offline use. Editing a CSV only changes the Python analysis.

## Model and units

The voltage windows (45 and 150 mV) and total overheads (1.5, 5 and 50 µs) were reconstructed from the supplied table. The signed slopes are −5.19 and +19.5 mV/°C. Both use a 0.1 °C target. Evaluate these equations in SI units before converting to the units in the column headers.

- tCONV = 1/fVTC − overhead
- K = tCONV/VWIN
- IREF = CINT/K
- VLSB = 1/(K fCLK)
- ΔTLSB = VLSB/|S|
- NACH = ΔTreq/ΔTLSB

The fixed examples use the full conversion budget. The auxiliary plots assume one channel, 35–42 °C, a 1 V supply, 10 pA leakage and 0.5 µs reset with remaining overhead assigned to guard time. These auxiliary choices do not affect the table.

## Verification

Each row checks the two rates, conversion time and capacitance exactly, plus five derived fields rounded half up at the printed precision. The TMP236 value 1.76 mV becomes 1760 µV with a 10 µV rounding step. Python uses decimal arithmetic and the browser uses double precision with a small floating-point tolerance. Their unrounded exports may differ in trailing digits.

Agreement with the table is separate from meeting NACH ≥ 1. The LMT70 high-speed case falls below one count. The TMP236 high-speed case reaches 1.105 counts before rounding. These analytical examples do not establish circuit accuracy.
