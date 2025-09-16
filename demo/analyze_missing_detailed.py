import re

def analyze_missing_answers_detailed(filename):
    """Phân tích chi tiết các câu hỏi thiếu đáp án"""
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Chia thành các blocks câu hỏi
    question_blocks = re.split(r'\n-- ', content)[1:]  # Bỏ phần đầu trống
    
    missing_questions = []
    total_questions = len(question_blocks)
    
    for i, block in enumerate(question_blocks):
        lines = block.strip().split('\n')
        if not lines:
            continue
            
        question_line = lines[0]
        
        # Tìm dòng "Dap an:"
        answer_line = None
        for line in lines:
            if line.startswith('Dap an:'):
                answer_line = line
                break
        
        if answer_line:
            answer = answer_line.replace('Dap an:', '').strip()
            if not answer:  # Nếu không có đáp án
                # Trích xuất số câu hỏi
                try:
                    if '. ' in question_line:
                        question_num_str = question_line.split('.')[0].strip()
                        if question_num_str.isdigit():
                            question_num = int(question_num_str)
                            missing_questions.append({
                                'number': question_num,
                                'question': question_line[:80] + '...' if len(question_line) > 80 else question_line,
                                'has_options': any(line.strip().startswith(('A.', 'B.', 'C.', 'a.', 'b.', 'c.')) for line in lines)
                            })
                except:
                    missing_questions.append({
                        'number': 'unknown',
                        'question': question_line[:80] + '...' if len(question_line) > 80 else question_line,
                        'has_options': any(line.strip().startswith(('A.', 'B.', 'C.', 'a.', 'b.', 'c.')) for line in lines)
                    })
    
    print(f"Tong so cau hoi: {total_questions}")
    print(f"So cau thieu dap an: {len(missing_questions)}")
    print(f"Ty le thanh cong: {((total_questions - len(missing_questions)) / total_questions * 100):.1f}%")
    
    # Phân loại theo có options hay không
    with_options = [q for q in missing_questions if q['has_options']]
    without_options = [q for q in missing_questions if not q['has_options']]
    
    print(f"\nPhan loai cau hoi thieu dap an:")
    print(f"- Co options nhung khong co dap an: {len(with_options)}")
    print(f"- Khong co options: {len(without_options)}")
    
    print(f"\nVi du cau hoi co options nhung thieu dap an (10 cau dau):")
    for q in with_options[:10]:
        print(f"  Cau {q['number']}: {q['question']}")
    
    print(f"\nVi du cau hoi khong co options (10 cau dau):")
    for q in without_options[:10]:
        print(f"  Cau {q['number']}: {q['question']}")
    
    return missing_questions

# Phân tích chi tiết
missing_details = analyze_missing_answers_detailed("output_final_100_percent.txt")
