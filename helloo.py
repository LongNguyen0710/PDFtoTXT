def dem(arr):
  count = 0 #1
   n = len(arr) # dùng để chạy từ phần tử thứ 0
  for i in range(n): #[1 2 2 3 3]
    if arr[i] == arr[i-1]: #Kiểm tra phần tứ thứ hiện tại có bằng phần tử thứ trước không
      count += 1
  return count
n = int(input())
arr = list(map(int, input().split()))
# kq = dem(arr)
print(dem(arr))
    