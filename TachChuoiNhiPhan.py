def char_to_bin(character):
    return bin(ord(character))[2:].zfill(8)

def string_to_bin(s):
    return ''.join(char_to_bin(c) for c in s)

def decompose_string(bin_string, codes):
    if not bin_string:
        return []

    for code in codes:
        if bin_string.startswith(code):
            remainder = decompose_string(bin_string[len(code):], codes)
            if remainder is not None:
                return [code] + remainder
    return None

def validate_binary_input(s):
    return all(c in ['0', '1'] for c in s)


def main():
    while True:
        print("1. Nhập chuỗi ký tự")
        print("2. Nhập chuỗi nhị phân")
        choice = input("Chọn một lựa chọn (1/2): ")

        while choice not in ["1", "2"]:
            print("Lựa chọn không hợp lệ. Vui lòng nhập lại!")
            choice = input("Chọn một lựa chọn (1/2): ")

        if choice == "1":
            input_string = input("Nhập chuỗi ký tự (hoặc 'back' để quay lại): ")
            if input_string == 'back':
                continue

            bin_string = string_to_bin(input_string)
            print("Dãy nhị phân của chuỗi là:", bin_string)

            codes_input = input("Nhập bộ mã có các từ mã (hoặc 'back' để quay lại): ")
            if codes_input == 'back':
                continue

            codes = [code for code in codes_input.split() if len(code) >= 2 and validate_binary_input(code)]
            while not codes:
                print("Bộ mã không hợp lệ. Vui lòng nhập lại!")
                codes_input = input("Nhập bộ mã có các từ mã (hoặc 'back' để quay lại): ")
                if codes_input == 'back':
                    break
                codes = [code for code in codes_input.split() if len(code) >= 2 and validate_binary_input(code)]

            codes.sort(key=len, reverse=True)
            result = decompose_string(bin_string, codes)
            if result:
                print("\nKết quả:")
                print("Chuỗi ký tự:", input_string)
                print("Chuỗi nhị phân:", bin_string)
                print("Bộ mã có các từ mã:", " ".join(codes))
                print("Ta có thể tách được thành:", "-".join(result))
                print("--------------------------------------------------------")
                
            else:
                print("\nKết quả:")
                print("Chuỗi ký tự:", input_string)
                print("Chuỗi nhị phân:", bin_string)
                print("Bộ mã có các từ mã:", " ".join(codes))
                print("Không thể tách được chuỗi nhị phân dựa trên bộ mã đã cho.")
                print("--------------------------------------------------------")
                

        elif choice == "2":
            bin_string = input("Nhập chuỗi nhị phân (hoặc 'back' để quay lại): ")
            if bin_string == 'back':
                continue

            while not validate_binary_input(bin_string):
                print("Chuỗi nhị phân không hợp lệ. Vui lòng nhập lại!")
                bin_string = input("Nhập chuỗi nhị phân (hoặc 'back' để quay lại): ")
                if bin_string == 'back':
                    break

            codes_input = input("Nhập bộ mã có các từ mã (hoặc 'back' để quay lại): ")
            if codes_input == 'back':
                continue

            codes = [code for code in codes_input.split() if len(code) >= 2 and validate_binary_input(code)]
            while not codes:
                print("Bộ mã không hợp lệ. Vui lòng nhập lại!")
                codes_input = input("Nhập bộ mã có các từ mã (hoặc 'back' để quay lại): ")
                if codes_input == 'back':
                    break
                codes = [code for code in codes_input.split() if len(code) >= 2 and validate_binary_input(code)]

            codes.sort(key=len, reverse=True)
            result = decompose_string(bin_string, codes)
            if result:
                print("\nKết quả:")
                print("Chuỗi nhị phân:", bin_string)
                print("Bộ mã có các từ mã: ", " ".join(codes))
                print("Ta có thể tách được thành:", "-".join(result))
                print("--------------------------------------------------------")
            else:
                print("\nKết quả:")
                print("Chuỗi nhị phân:", bin_string)
                print("Bộ mã có các từ mã:", " ".join(codes))
                print("Không thể tách được chuỗi nhị phân dựa trên bộ mã đã cho.")
                print("--------------------------------------------------------")


if __name__ == "__main__":
    main()
