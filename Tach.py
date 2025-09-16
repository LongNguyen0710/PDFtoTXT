def generate_prefix_code(s):
    codes = set()
    i = 0

    while i < len(s):
        added = False
        for length in [4, 3, 2]:
            if i + length <= len(s):
                code = s[i:i+length]
                if code not in codes:
                    codes.add(code)
                    i += length
                    added = True
                    break
        if not added:
            raise ValueError("Cannot generate a prefix code for the provided string")

    return sorted(codes)

def split_string_using_codes(s, codes):
    i = 0
    result = []

    while i < len(s):
        matched = False
        for code in codes:
            if s[i:].startswith(code):
                result.append(code)
                i += len(code)
                matched = True
                break
        if not matched:
            raise ValueError("Cannot split string using the given codes")

    return "-".join(result)

s = "1000101001011101101"
codes = generate_prefix_code(s)
split_string = split_string_using_codes(s, codes)

print("Bộ mã có các từ mã là:", ", ".join(codes))
print("Dãy nhị phân sau khi được tách là", split_string)
