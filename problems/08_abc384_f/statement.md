# 08 · Double Sum 2

[abc384_f](https://atcoder.jp/contests/abc384/tasks/abc384_f) · 4000 ms · 1024 MB

Read N (1–200000) then N integers A[i] in [1,10^7]. For positive x, let f(x) be the value remaining after repeatedly halving x while it is even. Print the exact sum of f(A[i]+A[j]) over 1 ≤ i ≤ j ≤ N, including the diagonal.

All inputs are integers. Arrays follow their size or case header on the next line. For multiple cases print one answer per line.

## Example 1

Input

```
2
4 8
```

Output

```
5
```

## Example 2

Input

```
3
51 44 63
```

Output

```
384
```

## Example 3

Input

```
8
577752 258461 183221 889769 278633 577212 392309 326001
```

Output

```
20241214
```
