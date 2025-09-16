def string_to_binary(s):
    return ''.join(format(ord(char), '08b') for char in s)

def find_code_set(binary_str):
    code_set = set()
    i = 0
    count_2, count_4, count_3 = 0, 0, 0

    while i < len(binary_str) and (count_2 < 2 or count_4 < 2 or count_3 < 1):
        if count_2 < 2 and i + 2 <= len(binary_str) and binary_str[i:i+2] not in code_set:
            code_set.add(binary_str[i:i+2])
            count_2 += 1
            i += 2
            continue

        if count_4 < 2 and i + 4 <= len(binary_str) and binary_str[i:i+4] not in code_set:
            code_set.add(binary_str[i:i+4])
            count_4 += 1
            i += 4
            continue

        if count_3 < 1 and i + 3 <= len(binary_str) and binary_str[i:i+3] not in code_set:
            code_set.add(binary_str[i:i+3])
            count_3 += 1
            i += 3
            continue

        i += 1

    return sorted(code_set, key=lambda x: len(x))

def split_binary(binary_str, code_set):
    i = 0
    split_list = []
    while i < len(binary_str):
        matched = False
        for code in sorted(code_set, key=lambda x: len(x), reverse=True):
            if binary_str.startswith(code, i):
                split_list.append(code)
                i += len(code)
                matched = True
                break
        if not matched:
            i += 1

    return split_list

input_str = input("Nhập vào các ký tự: ")
binary_representation = string_to_binary(input_str)

print("Dãy nhị phân của chuỗi:", binary_representation)

code_set = find_code_set(binary_representation)
split_list = split_binary(binary_representation, code_set)

print("Bộ mã có thể tách được là:", ' '.join(code_set))
print("Dãy nhị phân sau khi tách là:", '-'.join(split_list))
