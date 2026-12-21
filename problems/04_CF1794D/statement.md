# 04 · Counting Factorizations

[CF1794D](https://codeforces.com/problemset/problem/1794/D) · 4000 ms · 256 MB

Read n (1–2022), then 2n integers in [1,10^6]. For each positive integer m, take its prime factorization. For every distinct prime factor p with exponent e, insert both p and e into a multiset once, retaining all repetitions. For m=1 this multiset is empty. Print how many m give exactly the supplied multiset, modulo 998244353.

All inputs are integers. Arrays follow their size or case header on the next line. For multiple cases print one answer per line.

## Example 1

Input

```
2
1 3 2 3
```

Output

```
2
```

## Example 2

Input

```
2
2 2 3 5
```

Output

```
5
```

## Example 3

Input

```
1
1 4
```

Output

```
0
```
