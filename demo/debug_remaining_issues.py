import fitz  # PyMuPDF

def debug_specific_missing_questions(doc, target_questions=[130, 227, 276, 340]):
    """Debug các câu hỏi cụ thể còn thiếu đáp án"""
    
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
                        
                        # Tìm options
                        options_found = []
                        j = i + 1
                        while j < len(lines) and j < i + 15:  # Tìm trong 15 dòng tiếp theo
                            next_line = lines[j]
                            
                            # Các format options khác nhau
                            if len(next_line) > 1:
                                if next_line[1] == '.' and next_line[0] in ['A', 'B', 'C', 'D', 'a', 'b', 'c', 'd']:
                                    options_found.append(next_line)
                                elif next_line[0] in ['A', 'B', 'C', 'D'] and (len(next_line) == 1 or next_line[1] == ' '):
                                    options_found.append(next_line)
                            elif len(next_line) == 1 and next_line[0] in ['A', 'B', 'C', 'D']:
                                options_found.append(next_line)
                            
                            # Dừng nếu gặp câu hỏi tiếp theo
                            if next_line and next_line[0].isdigit() and '. ' in next_line:
                                break
                                
                            j += 1
                        
                        if options_found:
                            print(f"Options found: {len(options_found)}")
                            for opt in options_found:
                                print(f"  {opt}")
                        else:
                            print("NO OPTIONS FOUND!")
                            print("Raw text around question:")
                            for k in range(max(0, i-2), min(len(lines), i+10)):
                                marker = ">>>" if k == i else "   "
                                print(f"{marker} {lines[k]}")
                        
                        # Debug yellow rectangles
                        yellow_rects = []
                        drawings = page.get_drawings()
                        for drawing in drawings:
                            if 'fill' in drawing and drawing['fill']:
                                fill_color = drawing['fill']
                                if isinstance(fill_color, (list, tuple)) and len(fill_color) >= 3:
                                    r, g, b = fill_color[0], fill_color[1], fill_color[2]
                                    if abs(r - 1.0) < 0.1 and abs(g - 1.0) < 0.1 and b < 0.1:
                                        if 'rect' in drawing:
                                            yellow_rects.append(drawing['rect'])
                        
                        print(f"Yellow rectangles on page: {len(yellow_rects)}")
                        for idx, rect in enumerate(yellow_rects):
                            print(f"  Rect {idx}: {rect}")
                            
                except:
                    pass

# Test với PDF
doc = fitz.open("NganhangcauhoiToefaType1.pdf")
debug_specific_missing_questions(doc, [130, 227, 276, 340, 8, 25, 42])
doc.close()
