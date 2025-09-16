import re

def count_missing_answers(filename):
    """Đếm số câu hỏi thiếu đáp án và phân tích pattern"""
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Tìm tất cả các dòng "Dap an:"
    answer_lines = re.findall(r'Dap an: (.*)$', content, re.MULTILINE)
    
    total_questions = len(answer_lines)
    missing_answers = sum(1 for answer in answer_lines if answer.strip() == '')
    
    print(f"Tong so cau hoi: {total_questions}")
    print(f"So cau thieu dap an: {missing_answers}")
    print(f"So cau co dap an: {total_questions - missing_answers}")
    print(f"Ty le thanh cong: {((total_questions - missing_answers) / total_questions * 100):.1f}%")
    
    # Tìm các câu hỏi thiếu đáp án
    lines = content.split('\n')
    missing_question_numbers = []
    
    for i, line in enumerate(lines):
        if line.strip() == "Dap an:":
            # Tìm ngược lên để tìm số câu hỏi
            for j in range(i-1, max(0, i-20), -1):
                if lines[j].startswith("-- ") and ". " in lines[j]:
                    try:
                        question_text = lines[j][3:]  # Bỏ "-- "
                        question_num = question_text.split('.')[0]
                        if question_num.isdigit():
                            missing_question_numbers.append(int(question_num))
                        break
                    except:
                        pass
    
    print(f"\nCac cau hoi thieu dap an (20 cau dau):")
    for num in sorted(missing_question_numbers)[:20]:
        print(f"Cau {num}")
    
    # Phân tích pattern thiếu đáp án
    print(f"\nPhan tich pattern:")
    ranges = []
    if missing_question_numbers:
        missing_sorted = sorted(missing_question_numbers)
        start = missing_sorted[0]
        end = missing_sorted[0]
        
        for num in missing_sorted[1:]:
            if num == end + 1:
                end = num
            else:
                ranges.append((start, end))
                start = end = num
        ranges.append((start, end))
        
        print("Cac khoang cau hoi thieu dap an:")
        for start, end in ranges[:10]:  # Hiển thị 10 khoảng đầu
            if start == end:
                print(f"  Cau {start}")
            else:
                print(f"  Cau {start}-{end}")
    
    return missing_question_numbers

# Phân tích file output_complete.txt
missing_questions = count_missing_answers("output_complete.txt")
