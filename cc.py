numbers = []
N = 0

while True:
    print("\nMenu")
    print("1. Nhập một số nguyên N (0<N<50).")
    print("2. Nhập một List gồm N số thực.")
    print("3. Tìm số lớn nhất trong mảng.")
    print("4. Tìm số nhỏ nhất trong mảng.")
    print("5. Tìm số dương chẵn lớn nhất trong mảng.")
    print("6. Tìm số âm lẻ nhỏ nhất trong mảng.")
    print("7. Tìm các số chính phương trong mảng.")
    print("8. Tính tổng mảng.")
    print("9. Tính trung bình cộng các phần tử mảng.")
    print("10. Tìm những phần tử lớn hơn trung bình cộng.")
    print("11. Sắp xếp mảng theo trật tự tăng dần.")
    print("12. Sắp xếp mảng theo trật tự giảm dần.")
    print("0. Thoát chương trình.")

    choice = input("Nhập lựa chọn của bạn (0-12): ")

    if choice == "1":
        N = int(input("Nhập N (0<N<50): "))
        while not(0 < N < 50):
            N = int(input("Giá trị không hợp lệ, nhập N (0<N<50): "))
        print(f"N là {N}")
        input("Nhấn Enter để tiếp tục...")
    elif choice == "2":
        if N == 0:
            print("Vui lòng nhập N trước!")
            continue
        numbers = [float(input("Nhập số thực thứ {}: ".format(i+1))) for i in range(N)]
        input("Nhấn Enter để tiếp tục...")
    elif choice == "3":
        if not numbers:
            print("Mảng rỗng!")
            continue
        print("Số lớn nhất trong mảng là:", max(numbers))
        input("Nhấn Enter để tiếp tục...")
    elif choice == "4":
        if not numbers:
            print("Mảng rỗng!")
            continue
        print("Số nhỏ nhất trong mảng là:", min(numbers))
        input("Nhấn Enter để tiếp tục...")
    elif choice == "5":
        even_numbers = [num for num in numbers if num % 2 == 0 and num > 0]
        if not even_numbers:
            print("Không có số dương chẵn nào trong mảng!")
            continue
        print("Số dương chẵn lớn nhất trong mảng là:", max(even_numbers))
        input("Nhấn Enter để tiếp tục...")
    elif choice == "6":
        odd_neg_numbers = [num for num in numbers if num % 2 != 0 and num < 0]
        if not odd_neg_numbers:
            print("Không có số âm lẻ nào trong mảng!")
            continue
        print("Số âm lẻ nhỏ nhất trong mảng là:", min(odd_neg_numbers))
        input("Nhấn Enter để tiếp tục...")
    elif choice == "7":
        squares = [num for num in numbers if num == int(num**0.5) ** 2]
        if not squares:
            print("Không có số chính phương nào trong mảng!")
            continue
        print("Các số chính phương trong mảng:", squares)
        input("Nhấn Enter để tiếp tục...")
    elif choice == "8":
        if not numbers:
            print("Mảng rỗng!")
            continue
        print("Tổng các số trong mảng là:", sum(numbers))
        input("Nhấn Enter để tiếp tục...")
    elif choice == "9":
        if not numbers:
            print("Mảng rỗng!")
            continue
        average = sum(numbers) / len(numbers)
        print("Trung bình cộng của mảng là:", average)
        input("Nhấn Enter để tiếp tục...")
    elif choice == "10":
        if not numbers:
            print("Mảng rỗng!")
            continue
        average = sum(numbers) / len(numbers)
        larger_than_average = [num for num in numbers if num > average]
        if not larger_than_average:
            print("Không có số nào lớn hơn trung bình cộng của mảng!")
            continue
        print("Các số lớn hơn trung bình cộng:", larger_than_average)
        input("Nhấn Enter để tiếp tục...")
    elif choice == "11":
        if not numbers:
            print("Mảng rỗng!")
            continue
        numbers.sort()
        print("Mảng sau khi sắp xếp tăng dần:", numbers)
        input("Nhấn Enter để tiếp tục...")
    elif choice == "12":
        if not numbers:
            print("Mảng rỗng!")
            continue
        numbers.sort(reverse=True)
        print("Mảng sau khi sắp xếp giảm dần:", numbers)
        input("Nhấn Enter để tiếp tục...")
    elif choice == "0":
        print("Đang thoát chương trình...")
        break
    else:
        print("Lựa chọn không hợp lệ, vui lòng nhập lại!")
