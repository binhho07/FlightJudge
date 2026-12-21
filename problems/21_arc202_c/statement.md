# 21 · Repunits

[arc202_c](https://atcoder.jp/contests/arc202/tasks/arc202_c) · 2000 ms · 1024 MB

Read N (1–200000) then N integers A[i] in [1,200000]. Let R(d) be the decimal integer consisting of d copies of digit 1. For each k from 1 to N print the least common multiple of R(A[1]), …, R(A[k]) reduced modulo 998244353 on its own line.

All inputs are integers. Arrays follow their size or case header on the next line. For multiple cases print one answer per line.

## Example 1

Input

```
3
2 4 6
```

Output

```
11
1111
11222211
```

## Example 2

Input

```
1
200000
```

Output

```
202819780
```

## Example 3

Input

```
10
47718 21994 98917 104184 160670 190107 125377 29127 7017 177076
```

Output

```
429620650
844699313
355160870
608402385
858856681
605347397
566966598
429324494
370941155
567238109
```
