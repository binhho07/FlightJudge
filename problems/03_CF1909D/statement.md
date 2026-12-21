# 03 · Split Plus K

[CF1909D](https://codeforces.com/problemset/problem/1909/D) · 1000 ms · 256 MB

Read t (1–10000). Each case gives n k followed by n integers. Each array value and k is in [1,10^12]. Each n is positive and total n ≤ 200000. In one move replace one occurrence of x by two positive integers y,z with y+z=x+k. Print the fewest moves needed to make all entries equal, or −1 if impossible.

All inputs are integers. Arrays follow their size or case header on the next line. For multiple cases print one answer per line.

## Example 1

Input

```
9
2 1
3 4
2 3
7 11
3 10
100 40 100
2 1
1 2
2 2
1 2
1 327869541
327869541
5 26250314066
439986238782 581370817372 409476934981 287439719777 737637983182
5 616753575719
321037808624 222034505841 214063039282 441536506916 464097941819
5 431813672576
393004301966 405902283416 900951084746 672201172466 518769038906
```

Output

```
3
1
4
-1
-1
0
3119
28999960732
-1
```
