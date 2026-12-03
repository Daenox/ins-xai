a = list(map(int, input().split()))
k = 0
for x in a:
    if x > 10:
        k += 1
print(k)
