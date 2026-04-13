star = '*'
size = 5
for i in range(size):
    for j in range(size):
        if j == i or i + j == size - 1:
            print(star, end=' ')
        else:
            print('  ', end='')
    print()