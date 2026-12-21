# Generated tests

Built by `python3 testlab/build.py` from fixed seeds. Supplied files in problems/ are unchanged;
this folder holds only new data, with per-test provenance in each `provenance.json`.

- `04_gen_tiny_*`: tiny inputs, answers agreed by oracle.py, the C++ reference and an independent implementation.
- `05_gen_edge_*`: boundary and adversarial inputs, reference + independent implementation agree.
- `06_gen_stress_*`: maximum-size inputs, reference + independent implementation agree.
- On checker tasks every answer was accepted by checker.py instead of being compared.

| Task | tiny | edge | stress | comparison | rejected | ref > TL/2 (build machine, parallel load) |
|---|---|---|---|---|---|---|
| 01_abc293_e | 12 | 15 | 6 | tokens | 0 | 0 |
| 02_abc206_e | 10 | 11 | 5 | tokens | 0 | 0 |
| 03_CF1909D | 10 | 3 | 5 | tokens | 0 | 0 |
| 04_CF1794D | 14 | 10 | 4 | tokens | 0 | 0 |
| 05_abc208_e | 12 | 15 | 6 | tokens | 0 | 0 |
| 06_CF1744F | 9 | 7 | 3 | tokens | 0 | 0 |
| 07_CF803F | 12 | 8 | 2 | tokens | 0 | 0 |
| 08_abc384_f | 10 | 7 | 3 | tokens | 0 | 0 |
| 09_abc297_f | 11 | 11 | 5 | tokens | 0 | 0 |
| 10_abc226_f | 9 | 9 | 4 | tokens | 0 | 0 |
| 11_CF1646E | 11 | 15 | 5 | tokens | 0 | 0 |
| 12_CF1717E | 10 | 10 | 4 | tokens | 0 | 0 |
| 13_abc293_f | 7 | 3 | 3 | tokens | 0 | 0 |
| 14_CF1188B | 12 | 7 | 3 | tokens | 0 | 0 |
| 15_CF487C | 9 | 12 | 4 | checker.py | 0 | 0 |
| 16_CF1658D2 | 11 | 9 | 3 | checker.py | 0 | 0 |
| 17_abc227_g | 13 | 15 | 5 | tokens | 0 | 0 |
| 18_arc145_c | 3 | 10 | 3 | tokens | 0 | 0 |
| 19_abc240_g | 11 | 16 | 5 | tokens | 0 | 0 |
| 20_abc222_g | 6 | 4 | 2 | tokens | 0 | 0 |
| 21_arc202_c | 12 | 8 | 3 | tokens | 0 | 0 |

Total: 502 generated tests.
