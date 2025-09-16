import fitz  # PyMuPDF

def debug_pdf_text_extraction(doc, start_page=1, end_page=5):
    """Debug chi tiết cách text được trích xuất từ PDF"""
    
    for page_num in range(start_page, min(end_page + 1, len(doc))):
        page = doc[page_num]
        print(f"\n=== PAGE {page_num + 1} ===")
        
        # Method 1: get_text() - simple text extraction
        simple_text = page.get_text()
        lines = simple_text.split('\n')
        
        print(f"Simple text extraction - {len(lines)} lines:")
        question_count = 0
        option_count = 0
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
                
            # Đếm câu hỏi
            if line and line[0].isdigit() and '. ' in line:
                question_count += 1
                print(f"  Q{question_count}: {line[:60]}...")
                
                # Tìm options sau câu hỏi này
                options_found = []
                for j in range(i+1, min(i+10, len(lines))):
                    next_line = lines[j].strip()
                    if next_line and len(next_line) > 1:
                        if next_line[0] in ['A', 'B', 'C', 'D'] and next_line[1] in ['.', ')', ' ']:
                            options_found.append(next_line[:50] + '...' if len(next_line) > 50 else next_line)
                        elif next_line[0] in ['a', 'b', 'c', 'd'] and next_line[1] in ['.', ')', ' ']:
                            options_found.append(next_line[:50] + '...' if len(next_line) > 50 else next_line)
                        elif next_line[0].isdigit() and '. ' in next_line:
                            break  # Gặp câu hỏi tiếp theo
                
                if options_found:
                    print(f"    Options found: {len(options_found)}")
                    for opt in options_found:
                        print(f"      {opt}")
                else:
                    print(f"    NO OPTIONS FOUND!")
                    # Debug: in 5 dòng tiếp theo
                    print(f"    Next 5 lines:")
                    for j in range(i+1, min(i+6, len(lines))):
                        print(f"      '{lines[j].strip()}'")
        
        print(f"\nPage summary: {question_count} questions found")
        
        # Method 2: Detailed dict extraction
        print(f"\nDetailed dict extraction:")
        blocks = page.get_text("dict")["blocks"]
        
        all_text_elements = []
        for block in blocks:
            if "lines" in block:
                for line in block["lines"]:
                    line_text = ""
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if text:
                            line_text += text + " "
                    
                    line_text = line_text.strip()
                    if line_text:
                        all_text_elements.append(line_text)
        
        print(f"Dict extraction found {len(all_text_elements)} text elements")
        
        # So sánh hai phương pháp
        simple_elements = [line.strip() for line in lines if line.strip()]
        print(f"Comparison: Simple={len(simple_elements)}, Dict={len(all_text_elements)}")
        
        if len(all_text_elements) != len(simple_elements):
            print("DIFFERENCE DETECTED! Dict method may capture more text.")

# Test với PDF
doc = fitz.open("NganhangcauhoiToefaType1.pdf")
debug_pdf_text_extraction(doc, 1, 3)  # Debug trang 2-4
doc.close()
