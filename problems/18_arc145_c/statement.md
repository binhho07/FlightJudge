# 18 · Split and Maximize

[arc145_c](https://atcoder.jp/contests/arc145/tasks/arc145_c) · 2000 ms · 1024 MB

Read N with 1 ≤ N ≤ 200000. For any permutation of 1 through 2N, partition its positions into two subsequences A and B of length N, preserving order within each. Its score is the maximum sum of A[i]·B[i] over i=1…N across all such partitions. Count permutations attaining the greatest score possible among all permutations. Print the count modulo 998244353.

All inputs are integers. Arrays follow their size or case header on the next line. For multiple cases print one answer per line.

## Example 1

Input

```
2
```

Output

```
16
```

## Example 2

Input

```
10000
```

Output

```
391163238
```
