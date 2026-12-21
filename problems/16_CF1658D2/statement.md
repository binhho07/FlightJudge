# 16 · 388535 (Hard Version)

[CF1658D2](https://codeforces.com/problemset/problem/1658/D2) · 1000 ms · 256 MB

Read t (1–100000). Each case gives l r, then r−l+1 distinct integers a. All values are in [0,131071] and l ≤ r. Total array length ≤ 131072. Print any nonnegative x per case such that applying bitwise XOR with x to each entry gives a permutation of all integers from l through r. A solution exists.

All inputs are integers. Arrays follow their size or case header on the next line. For multiple cases print one answer per line.

## Example 1

Input

```
3
4 7
3 2 1 0
4 7
4 7 6 5
1 3
0 2 1
```

Output

```
4
0
3
```
