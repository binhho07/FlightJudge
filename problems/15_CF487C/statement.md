# 15 · Prefix Product Sequence

[CF487C](https://codeforces.com/problemset/problem/487/C) · 1000 ms · 256 MB

Read n (1–100000). Find a permutation a of 1 through n such that the n products a[1]·…·a[i] reduced modulo n form a permutation of 0 through n−1. Print NO if impossible. Otherwise print YES followed by any valid permutation, one entry per line.

All inputs are integers. Arrays follow their size or case header on the next line. For multiple cases print one answer per line.

## Example 1

Input

```
7
```

Output

```
YES
1
4
3
6
5
2
7
```

## Example 2

Input

```
6
```

Output

```
NO
```
