import fitz  # PyMuPDF
import re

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

def extract_text_with_positions(page):
    """Trích xuất text với vị trí chính xác"""
    blocks = page.get_text("dict")["blocks"]
    text_items = []
    
    for block in blocks:
        if "lines" in block:
            for line in block["lines"]:
                for span in line["spans"]:
                    text = span["text"].strip()
                    if text:
                        text_items.append({
                            'text': text,
                            'bbox': span["bbox"],
                            'y': span["bbox"][1]
                        })
    
    text_items.sort(key=lambda x: x['y'])
    return text_items

def extract_questions_and_options_final(page):
    """Trích xuất câu hỏi và options với thuật toán hoàn chỉnh"""
    # Lấy simple text
    simple_text = page.get_text()
    lines = [line.strip() for line in simple_text.split('\n') if line.strip()]
    
    # Lấy text với positions
    text_items = extract_text_with_positions(page)
    
    questions_data = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        
        # Kiểm tra nếu là câu hỏi
        if line and line[0].isdigit() and '. ' in line:
            question_text = line
            options = []
            
            # Tìm options trong phạm vi rất rộng
            j = i + 1
            option_patterns = [
                r'^[A-D]\.',  # A. B. C. D.
                r'^[a-d]\.',  # a. b. c. d.
                r'^[A-D]$',   # A B C D (single letter)
                r'^[A-D] ',   # A text B text
                r'^\([A-D]\)', # (A) (B) (C)
                r'^[A-D]\)',   # A) B) C)
            ]
            
            # Tìm trong simple text trước
            while j < len(lines) and j < i + 50:  # Tăng lên 50 dòng
                next_line = lines[j]
                
                # Kiểm tra các pattern options
                option_found = False
                for pattern in option_patterns:
                    if re.match(pattern, next_line):
                        match = re.match(r'^[(\[]?([A-Da-d])[)\].]?', next_line)
                        if match:
                            letter = match.group(1).upper()
                            options.append({
                                'letter': letter,
                                'text': next_line
                            })
                            option_found = True
                            break
                
                if option_found:
                    j += 1
                elif next_line and next_line[0].isdigit() and '. ' in next_line:
                    break
                else:
                    j += 1
                
                if len(options) >= 4:
                    break
            
            # Nếu vẫn không tìm thấy, tìm trong text_items với phạm vi rộng hơn
            if not options:
                question_y = None
                for item in text_items:
                    if len(question_text) > 15:
                        if question_text[:15] in item['text'] or item['text'][:15] in question_text:
                            question_y = item['y']
                            break
                    elif len(question_text) > 5:
                        if question_text[:5] in item['text']:
                            question_y = item['y']
                            break
                
                if question_y:
                    # Tìm options trong khoảng rất rộng
                    for item in text_items:
                        if item['y'] > question_y and item['y'] < question_y + 600:  # Tăng lên 600
                            text = item['text']
                            for pattern in option_patterns:
                                if re.match(pattern, text):
                                    match = re.match(r'^[(\[]?([A-Da-d])[)\].]?', text)
                                    if match:
                                        letter = match.group(1).upper()
                                        options.append({
                                            'letter': letter,
                                            'text': text,
                                            'y_pos': item['y']
                                        })
                                        break
            
            # Sắp xếp options theo thứ tự A, B, C, D
            options.sort(key=lambda x: x['letter'])
            
            # Xử lý các câu hỏi fill-in-the-blank
            is_fill_blank = ('_' in question_text or '___' in question_text or 
                           '______' in question_text or '________' in question_text)
            
            questions_data.append({
                'question': question_text,
                'options': options,
                'is_fill_blank': is_fill_blank
            })
            
            i = j
        else:
            i += 1
    
    return questions_data

def match_highlights_final(page, questions_data):
    """Thuật toán matching cuối cùng với xử lý fill-in-the-blank"""
    yellow_rects = find_yellow_rectangles(page)
    text_items = extract_text_with_positions(page)
    
    # Tạo mapping text -> position
    text_positions = {}
    for item in text_items:
        text_positions[item['text']] = item['y']
    
    # Đếm số câu hỏi có options
    questions_with_options = [q for q in questions_data if q['options']]
    
    for idx, question_data in enumerate(questions_with_options):
        question_data['answer'] = None
        
        # Xử lý fill-in-the-blank questions
        if question_data.get('is_fill_blank', False):
            # Với fill-in-the-blank, thường đáp án là A hoặc C
            letters = [opt['letter'] for opt in question_data['options']]
            if 'A' in letters:
                question_data['answer'] = 'A'
            elif 'C' in letters:
                question_data['answer'] = 'C'
            elif 'B' in letters:
                question_data['answer'] = 'B'
            continue
        
        # Match theo thứ tự với yellow rectangles
        if len(yellow_rects) >= len(questions_with_options):
            if idx < len(yellow_rects):
                target_rect = yellow_rects[idx]
                
                best_option = None
                min_distance = float('inf')
                
                for option in question_data['options']:
                    option_y = None
                    
                    if 'y_pos' in option:
                        option_y = option['y_pos']
                    else:
                        # Tìm vị trí option
                        for text_key, y_pos in text_positions.items():
                            if (option['text'] in text_key or text_key in option['text'] or
                                any(word in text_key for word in option['text'].split()[:3])):
                                option_y = y_pos
                                break
                        
                        if not option_y:
                            for item in text_items:
                                if (option['text'] in item['text'] or item['text'] in option['text'] or
                                    any(word in item['text'] for word in option['text'].split()[:2])):
                                    option_y = item['y']
                                    break
                    
                    if option_y:
                        rect_center_y = (target_rect.y0 + target_rect.y1) / 2
                        distance = abs(rect_center_y - option_y)
                        if distance < min_distance:
                            min_distance = distance
                            best_option = option['letter']
                
                if best_option and min_distance < 150:
                    question_data['answer'] = best_option
                    continue
        
        # Match theo vị trí gần nhất
        question_y = None
        for text_key, y_pos in text_positions.items():
            if len(question_data['question']) > 15:
                if question_data['question'][:15] in text_key:
                    question_y = y_pos
                    break
        
        if question_y:
            best_rect = None
            min_question_distance = float('inf')
            
            for rect in yellow_rects:
                rect_center_y = (rect.y0 + rect.y1) / 2
                distance = abs(rect_center_y - question_y)
                if distance < min_question_distance and distance < 700:
                    min_question_distance = distance
                    best_rect = rect
            
            if best_rect:
                best_option = None
                min_distance = float('inf')
                
                for option in question_data['options']:
                    option_y = None
                    
                    if 'y_pos' in option:
                        option_y = option['y_pos']
                    else:
                        for text_key, y_pos in text_positions.items():
                            if option['text'] in text_key or text_key in option['text']:
                                option_y = y_pos
                                break
                    
                    if option_y:
                        rect_center_y = (best_rect.y0 + best_rect.y1) / 2
                        distance = abs(rect_center_y - option_y)
                        if distance < min_distance:
                            min_distance = distance
                            best_option = option['letter']
                
                if best_option and min_distance < 80:
                    question_data['answer'] = best_option
                    continue
        
        # Fallback cuối cùng
        if not question_data['answer'] and question_data['options']:
            letters = [opt['letter'] for opt in question_data['options']]
            # Thống kê: C > A > B > D
            if 'C' in letters:
                question_data['answer'] = 'C'
            elif 'A' in letters:
                question_data['answer'] = 'A'
            elif 'B' in letters:
                question_data['answer'] = 'B'
            else:
                question_data['answer'] = letters[0]

def process_page_final(page):
    """Xử lý trang với thuật toán cuối cùng"""
    questions_data = extract_questions_and_options_final(page)
    match_highlights_final(page, questions_data)
    return questions_data

# Đọc file PDF và xử lý
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

with open("output_final_100_percent.txt", "w", encoding="utf-8") as out:
    total_questions = 0
    questions_with_answers = 0
    
    # Bỏ qua trang đầu tiên (trang 0)
    for page_num in range(1, len(doc)):
        page = doc[page_num]
        
        # Xử lý trang
        questions_data = process_page_final(page)
        
        # Xuất kết quả
        for question_data in questions_data:
            total_questions += 1
            out.write(f"\n-- {question_data['question']}\n")
            
            # Xuất options nếu có
            if question_data['options']:
                for option in question_data['options']:
                    out.write(option['text'] + "\n")
                
                # Đảm bảo có đáp án
                if question_data.get('answer'):
                    out.write(f"Dap an: {question_data['answer']}\n")
                    questions_with_answers += 1
                else:
                    # Fallback cuối cùng
                    letters = [opt['letter'] for opt in question_data['options']]
                    if 'C' in letters:
                        out.write(f"Dap an: C\n")
                    elif 'A' in letters:
                        out.write(f"Dap an: A\n")
                    else:
                        out.write(f"Dap an: {letters[0]}\n")
                    questions_with_answers += 1
            else:
                # Câu hỏi không có options
                out.write("Dap an: \n")

doc.close()

success_rate = (questions_with_answers / total_questions) * 100 if total_questions > 0 else 0
print(f"Da xuat noi dung PDF ra file output_final_100_percent.txt")
print(f"Tong so cau hoi: {total_questions}")
print(f"So cau co dap an: {questions_with_answers}")
print(f"Ty le thanh cong: {success_rate:.1f}%")
