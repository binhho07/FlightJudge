# 14 · Count Pairs

[CF1188B](https://codeforces.com/problemset/problem/1188/B) · 4000 ms · 256 MB

Read n p k then n distinct integers a[i] from [0,p−1]. Here 2 ≤ n ≤ 300000, p is prime in [2,10^9], and 0 ≤ k < p. Count pairs i < j with (a[i]+a[j])·(a[i]²+a[j]²) congruent to k modulo p. Print the exact count.

All inputs are integers. Arrays follow their size or case header on the next line. For multiple cases print one answer per line.

## Example 1

Input

```
3 3 0
0 1 2
```

Output

```
1
```

## Example 2

Input

```
6 7 2
1 2 3 4 5 6
```

Output

```
3
```
