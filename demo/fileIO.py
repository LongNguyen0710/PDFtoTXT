# with open("data.txt", "w") as file:
#     file.write("Hung\n")
#     file.write("HungPhan")

# with open("data.txt", "w") as file:
#     file.write("a\n")
#     file.write("b\n")

# with open("data.txt", "a") as file:
#     file.write("c\n")
#     file.write("d\n")
#     file.write("e")

# with open("data.txt", "r") as file:
#     data = file.read()
#     print(data)

colors = ["red", "green", "blue", "yellow"]
print(colors)
try:
    colors.remove("green")
except:
    print("not exist")
print(colors)

colors.pop()
print(colors)

colors.insert(0, "black")
print(colors)

colors.insert(1, "purple")
print(colors)

print(colors[1])

#tìm vị trí của red bằng index nhưng chỉ tìm được vị trí đầu tiên
colors = ['black', 'purple', 'red', 'blue', 'red','black', 'purple', 'red', 'blue', 'red','black', 'purple', 'red', 'blue', 'red']
print(colors)
try:
    print(colors.index("red"))
except:
    print("not exist")

# tìm tất cả vị trí của phần tử có tên là red 
red_index = []
for i in range(len(colors)):
    if colors[i] == 'red':
        red_index.append(i)
print("Chữ 'red' xuất hiện ở những vị trí trong mảng là:", end=' ')
print(red_index)

# tìm số lần xuất hiện của red
print("Số lần xuất hiện từ 'red' ở trong colors " + str(colors.count('red')))


# print("")
a = [1,2,10,4,5,0,6]
a.sort()
print(a)

a[5] = 'abc'
print(a)