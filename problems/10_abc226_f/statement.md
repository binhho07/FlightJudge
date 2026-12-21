# 10 · Score of Permutations

[abc226_f](https://atcoder.jp/contests/abc226/tasks/abc226_f) · 2000 ms · 1024 MB

Read N K with 2 ≤ N ≤ 50 and 1 ≤ K ≤ 10000. For each permutation P of 1 through N, start with person i holding ball i. Each round, everyone simultaneously passes their current ball to person P[i], including self-passes. Let s be the first positive round when every ball is back with its original owner. Print the sum of s^K over all permutations modulo 998244353.

All inputs are integers. Arrays follow their size or case header on the next line. For multiple cases print one answer per line.

## Example 1

Input

```
2 2
```

Output

```
5
```

## Example 2

Input

```
3 3
```

Output

```
79
```

## Example 3

Input

```
50 10000
```

Output

```
77436607
```
