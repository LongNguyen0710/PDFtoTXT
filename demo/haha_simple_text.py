import fitz  # PyMuPDF

def find_yellow_rectangles(page):
    """Tìm tất cả các hình chữ nhật màu vàng (highlight) trên trang"""
    yellow_rects = []
    drawings = page.get_drawings()
    
    for drawing in drawings:
        if 'fill' in drawing and drawing['fill']:
            fill_color = drawing['fill']
            if isinstance(fill_color, (list, tuple)) and len(fill_color) >= 3:
                r, g, b = fill_color[0], fill_color[1], fill_color[2]
                if abs(r - 1.0) < 0.1 and abs(g - 1.0) < 0.1 and b < 0.1:
                    if 'rect' in drawing:
                        yellow_rects.append(fitz.Rect(drawing['rect']))
    
    yellow_rects.sort(key=lambda rect: rect.y0)
    return yellow_rects

def extract_questions_and_options_simple(page):
    """Trích xuất câu hỏi và options bằng simple text extraction"""
    # Lấy text đơn giản
    simple_text = page.get_text()
    lines = [line.strip() for line in simple_text.split('\n') if line.strip()]
    
    questions_data = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        
        # Kiểm tra nếu là câu hỏi
        if line and line[0].isdigit() and '. ' in line:
            question_text = line
            options = []
            
            # Tìm options sau câu hỏi này
            j = i + 1
            while j < len(lines):
                next_line = lines[j]
                
                # Kiểm tra nếu là option
                if len(next_line) > 1:
                    # Format A. B. C.
                    if next_line[1] == '.' and next_line[0] in ['A', 'B', 'C', 'D']:
                        options.append({
                            'letter': next_line[0],
                            'text': next_line
                        })
                        j += 1
                    # Format a. b. c.
                    elif next_line[1] == '.' and next_line[0] in ['a', 'b', 'c', 'd']:
                        options.append({
                            'letter': next_line[0].upper(),
                            'text': next_line
                        })
                        j += 1
                    # Format A B C (chỉ có chữ cái)
                    elif len(next_line) == 1 and next_line[0] in ['A', 'B', 'C', 'D']:
                        options.append({
                            'letter': next_line[0],
                            'text': next_line
                        })
                        j += 1
                    # Format A (space) text
                    elif next_line[0] in ['A', 'B', 'C', 'D'] and (len(next_line) == 1 or next_line[1] == ' '):
                        options.append({
                            'letter': next_line[0],
                            'text': next_line
                        })
                        j += 1
                    # Nếu gặp câu hỏi tiếp theo thì dừng
                    elif next_line[0].isdigit() and '. ' in next_line:
                        break
                    else:
                        j += 1
                else:
                    j += 1
                    
                # Dừng nếu đã có đủ 3 options hoặc gặp câu hỏi mới
                if len(options) >= 3:
                    break
                if j < len(lines) and lines[j] and lines[j][0].isdigit() and '. ' in lines[j]:
                    break
            
            questions_data.append({
                'question': question_text,
                'options': options
            })
            
            i = j
        else:
            i += 1
    
    return questions_data

def match_highlights_to_questions(page, questions_data):
    """Ghép highlights với câu hỏi dựa trên thứ tự"""
    yellow_rects = find_yellow_rectangles(page)
    
    # Lấy tất cả text với positions để match
    blocks = page.get_text("dict")["blocks"]
    text_positions = {}
    
    for block in blocks:
        if "lines" in block:
            for line in block["lines"]:
                line_text = ""
                line_spans = []
                
                for span in line["spans"]:
                    text = span["text"].strip()
                    if text:
                        line_text += text + " "
                        line_spans.append(span)
                
                line_text = line_text.strip()
                
                if line_text and line_spans:
                    min_y = min(span["bbox"][1] for span in line_spans)
                    text_positions[line_text] = min_y
    
    # Ghép từng yellow rect với options
    for question_data in questions_data:
        question_data['answer'] = None
        
        if not question_data['options']:
            continue
        
        # Tìm vị trí y của câu hỏi và options
        question_y = text_positions.get(question_data['question'], 0)
        
        option_positions = []
        for option in question_data['options']:
            option_y = None
            # Tìm position của option
            for text_key, y_pos in text_positions.items():
                if option['text'] in text_key or text_key in option['text']:
                    option_y = y_pos
                    break
            
            if option_y:
                option_positions.append({
                    'letter': option['letter'],
                    'y_pos': option_y
                })
        
        if not option_positions:
            continue
            
        # Tìm yellow rect gần nhất với options
        option_start_y = min(opt['y_pos'] for opt in option_positions) - 30
        option_end_y = max(opt['y_pos'] for opt in option_positions) + 30
        
        best_match = None
        min_distance = float('inf')
        
        for yellow_rect in yellow_rects:
            yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
            
            if option_start_y <= yellow_center_y <= option_end_y:
                # Tìm option gần nhất với yellow rect
                for option_pos in option_positions:
                    distance = abs(yellow_center_y - option_pos['y_pos'])
                    if distance < min_distance:
                        min_distance = distance
                        best_match = option_pos['letter']
        
        if best_match and min_distance < 25:
            question_data['answer'] = best_match

def process_page_simple(page):
    """Xử lý trang bằng simple text extraction"""
    # Trích xuất câu hỏi và options
    questions_data = extract_questions_and_options_simple(page)
    
    # Ghép với highlights
    match_highlights_to_questions(page, questions_data)
    
    return questions_data

# Đọc file PDF và xử lý
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

with open("output_simple_text.txt", "w", encoding="utf-8") as out:
    # Bỏ qua trang đầu tiên (trang 0)
    for page_num in range(1, len(doc)):
        page = doc[page_num]
        
        # Xử lý trang
        questions_data = process_page_simple(page)
        
        # Xuất kết quả
        for question_data in questions_data:
            out.write(f"\n-- {question_data['question']}\n")
            
            for option in question_data['options']:
                out.write(option['text'] + "\n")
            
            if question_data.get('answer'):
                out.write(f"Dap an: {question_data['answer']}\n")
            else:
                out.write("Dap an: \n")

doc.close()
print("Da xuat noi dung PDF ra file output_simple_text.txt kem dap an")
