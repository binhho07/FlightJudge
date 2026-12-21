# 06 · MEX vs MED

[CF1744F](https://codeforces.com/problemset/problem/1744/F) · 1000 ms · 256 MB

Read t (1–10000). Each case gives n followed by a permutation of 0 through n−1. Both n and the sum of n are at most 200000, with n ≥ 1. For each case count nonempty contiguous segments whose smallest missing nonnegative integer exceeds their lower median (rank ceil(length/2) in sorted order, starting at 1).

All inputs are integers. Arrays follow their size or case header on the next line. For multiple cases print one answer per line.

## Example 1

Input

```
8
1
0
2
1 0
3
1 0 2
4
0 2 1 3
5
3 1 0 2 4
6
2 0 4 1 3 5
8
3 7 2 6 0 1 5 4
4
2 0 1 3
```

Output

```
1
2
4
4
8
8
15
6
```
