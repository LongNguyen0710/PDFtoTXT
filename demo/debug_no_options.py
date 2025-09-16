import fitz  # PyMuPDF

def debug_no_options_questions(doc, target_questions=[267, 285, 33, 101, 134]):
    """Debug các câu hỏi không có options"""
    
    for page_num in range(1, len(doc)):
        page = doc[page_num]
        
        # Simple text extraction
        simple_text = page.get_text()
        lines = [line.strip() for line in simple_text.split('\n') if line.strip()]
        
        # Tìm câu hỏi target
        for i, line in enumerate(lines):
            if line and line[0].isdigit() and '. ' in line:
                try:
                    question_num = int(line.split('.')[0])
                    if question_num in target_questions:
                        print(f"\n=== QUESTION {question_num} on PAGE {page_num + 1} ===")
                        print(f"Question: {line}")
                        
                        # In 20 dòng xung quanh
                        print("\nContext (20 lines around):")
                        for k in range(max(0, i-10), min(len(lines), i+10)):
                            marker = ">>>" if k == i else "   "
                            print(f"{marker} {lines[k]}")
                            
                        # Kiểm tra có phải fill-in-the-blank không
                        if '_' in line or '___' in line or '______' in line:
                            print("=> FILL-IN-THE-BLANK question detected")
                            
                        # Kiểm tra có phải multiple choice ẩn không
                        has_abc = False
                        for j in range(i+1, min(len(lines), i+15)):
                            next_line = lines[j]
                            if any(pattern in next_line for pattern in ['A.', 'B.', 'C.', 'a.', 'b.', 'c.', 'A)', 'B)', 'C)']):
                                has_abc = True
                                print(f"Found hidden options: {next_line}")
                            if next_line and next_line[0].isdigit() and '. ' in next_line:
                                break
                        
                        if not has_abc:
                            print("=> NO OPTIONS found - likely fill-in or passage question")
                            
                except:
                    pass

# Test với PDF
doc = fitz.open("NganhangcauhoiToefaType1.pdf")
debug_no_options_questions(doc, [267, 285, 33, 101, 134, 180, 206, 305, 319, 331])
doc.close()
