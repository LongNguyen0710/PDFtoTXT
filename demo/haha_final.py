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
                # Kiểm tra màu vàng chính xác
                if abs(r - 1.0) < 0.1 and abs(g - 1.0) < 0.1 and b < 0.1:
                    if 'rect' in drawing:
                        yellow_rects.append(fitz.Rect(drawing['rect']))
    
    return yellow_rects

def get_all_options_with_positions(page):
    """Lấy tất cả các option A, B, C với vị trí của chúng"""
    options = []
    blocks = page.get_text("dict")["blocks"]
    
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
                
                # Kiểm tra nếu là option A, B, C, D
                if line_text and len(line_text) > 1 and line_text[0] in ["A", "B", "C", "D"] and line_text[1] == ".":
                    if line_spans:
                        # Tính bbox của toàn bộ dòng
                        min_x = min(span["bbox"][0] for span in line_spans)
                        min_y = min(span["bbox"][1] for span in line_spans)
                        max_x = max(span["bbox"][2] for span in line_spans)
                        max_y = max(span["bbox"][3] for span in line_spans)
                        
                        line_bbox = fitz.Rect(min_x, min_y, max_x, max_y)
                        
                        options.append({
                            'letter': line_text[0],
                            'text': line_text,
                            'bbox': line_bbox,
                            'y_position': min_y  # Để sắp xếp theo thứ tự
                        })
    
    # Sắp xếp theo vị trí y (từ trên xuống dưới)
    options.sort(key=lambda x: x['y_position'])
    return options

def match_highlights_to_options(yellow_rects, options):
    """Ghép các highlight với các option dựa trên vị trí"""
    highlighted_answers = []
    
    for yellow_rect in yellow_rects:
        best_match = None
        best_overlap = 0
        
        for option in options:
            option_bbox = option['bbox']
            
            # Kiểm tra overlap
            if yellow_rect.intersects(option_bbox):
                intersection = yellow_rect & option_bbox
                overlap_area = intersection.width * intersection.height
                
                if overlap_area > best_overlap:
                    best_overlap = overlap_area
                    best_match = option
            
            # Nếu không có overlap trực tiếp, kiểm tra proximity
            elif best_match is None:
                # Tính khoảng cách giữa centers
                yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
                option_center_y = (option_bbox.y0 + option_bbox.y1) / 2
                
                # Nếu yellow rect và option gần nhau theo chiều dọc (cùng dòng)
                if abs(yellow_center_y - option_center_y) < 15:
                    # Kiểm tra overlap theo chiều ngang với tolerance
                    if (yellow_rect.x0 <= option_bbox.x1 + 10 and 
                        yellow_rect.x1 >= option_bbox.x0 - 10):
                        best_match = option
        
        if best_match and best_match['letter'] not in highlighted_answers:
            highlighted_answers.append(best_match['letter'])
    
    return highlighted_answers

def extract_questions_from_page(page):
    """Trích xuất tất cả câu hỏi từ trang"""
    questions = []
    blocks = page.get_text("dict")["blocks"]
    
    for block in blocks:
        if "lines" in block:
            for line in block["lines"]:
                line_text = ""
                for span in line["spans"]:
                    text = span["text"].strip()
                    if text:
                        line_text += text + " "
                
                line_text = line_text.strip()
                
                # Kiểm tra nếu là câu hỏi (bắt đầu bằng số)
                if line_text and line_text[0].isdigit() and ". " in line_text:
                    questions.append(line_text)
    
    return questions

def process_page_with_positioning(page):
    """Xử lý một trang sử dụng positioning logic"""
    # Lấy các yellow rectangles
    yellow_rects = find_yellow_rectangles(page)
    
    # Lấy tất cả options với vị trí
    options = get_all_options_with_positions(page)
    
    # Lấy tất cả câu hỏi
    questions = extract_questions_from_page(page)
    
    # Ghép highlights với options
    highlighted_answers = match_highlights_to_options(yellow_rects, options)
    
    # Tổ chức kết quả theo câu hỏi
    result = []
    options_per_question = 3  # Thường là A, B, C
    
    for i, question in enumerate(questions):
        start_idx = i * options_per_question
        end_idx = start_idx + options_per_question
        
        question_options = options[start_idx:end_idx] if start_idx < len(options) else []
        
        # Tìm đáp án highlight cho câu hỏi này
        question_answer = None
        for option in question_options:
            if option['letter'] in highlighted_answers:
                question_answer = option['letter']
                break
        
        result.append({
            'question': question,
            'options': [opt['text'] for opt in question_options],
            'answer': question_answer
        })
    
    # Xử lý trường hợp có options thừa (không thuộc câu hỏi nào)
    remaining_options = options[len(questions) * options_per_question:]
    if remaining_options:
        for option in remaining_options:
            if option['letter'] in highlighted_answers:
                # Thêm vào câu hỏi cuối cùng nếu có
                if result:
                    if result[-1]['answer'] is None:
                        result[-1]['answer'] = option['letter']
    
    return result

# Đọc file PDF và xử lý
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

with open("output_final.txt", "w", encoding="utf-8") as out:
    # Bỏ qua trang đầu tiên (trang 0)
    for page_num in range(1, len(doc)):
        page = doc[page_num]
        
        # Xử lý trang
        page_results = process_page_with_positioning(page)
        
        # Xuất kết quả
        for result in page_results:
            out.write(f"\n-- {result['question']}\n")
            
            for option in result['options']:
                out.write(option + "\n")
            
            if result['answer']:
                out.write(f"Dap an: {result['answer']}\n")
            else:
                out.write("Dap an: \n")

doc.close()
print("Da xuat noi dung PDF ra file output_final.txt kem dap an")
