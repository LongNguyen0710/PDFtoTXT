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
    
    # Sắp xếp theo vị trí y (từ trên xuống dưới)
    yellow_rects.sort(key=lambda rect: rect.y0)
    return yellow_rects

def get_all_text_elements(page):
    """Lấy tất cả text elements với vị trí, bao gồm câu hỏi và options"""
    elements = []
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
                
                if line_text and line_spans:
                    # Tính bbox của toàn bộ dòng
                    min_x = min(span["bbox"][0] for span in line_spans)
                    min_y = min(span["bbox"][1] for span in line_spans)
                    max_x = max(span["bbox"][2] for span in line_spans)
                    max_y = max(span["bbox"][3] for span in line_spans)
                    
                    line_bbox = fitz.Rect(min_x, min_y, max_x, max_y)
                    
                    # Phân loại element
                    element_type = "other"
                    if line_text and line_text[0].isdigit() and ". " in line_text:
                        element_type = "question"
                    elif line_text and len(line_text) > 1 and line_text[0] in ["A", "B", "C", "D"] and line_text[1] == ".":
                        element_type = "option"
                    
                    elements.append({
                        'text': line_text,
                        'bbox': line_bbox,
                        'y_position': min_y,
                        'type': element_type,
                        'letter': line_text[0] if element_type == "option" else None
                    })
    
    # Sắp xếp theo vị trí y (từ trên xuống dưới)
    elements.sort(key=lambda x: x['y_position'])
    return elements

def match_highlights_to_options_precise(yellow_rects, elements):
    """Ghép chính xác các highlight với options dựa trên vị trí"""
    highlighted_letters = []
    
    # Chỉ lấy các options
    options = [elem for elem in elements if elem['type'] == 'option']
    
    for yellow_rect in yellow_rects:
        best_match = None
        best_score = 0
        
        for option in options:
            option_bbox = option['bbox']
            
            # Kiểm tra overlap trực tiếp
            if yellow_rect.intersects(option_bbox):
                intersection = yellow_rect & option_bbox
                overlap_area = intersection.width * intersection.height
                option_area = option_bbox.width * option_bbox.height
                
                # Tính tỷ lệ overlap
                overlap_ratio = overlap_area / option_area if option_area > 0 else 0
                
                if overlap_ratio > best_score:
                    best_score = overlap_ratio
                    best_match = option
            
            # Nếu không có overlap trực tiếp, kiểm tra proximity với tolerance cao hơn
            else:
                yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
                option_center_y = (option_bbox.y0 + option_bbox.y1) / 2
                
                # Kiểm tra nếu cùng dòng (tolerance 20 pixels)
                if abs(yellow_center_y - option_center_y) < 20:
                    # Kiểm tra overlap theo chiều ngang với tolerance
                    horizontal_overlap = not (yellow_rect.x1 < option_bbox.x0 - 20 or 
                                            yellow_rect.x0 > option_bbox.x1 + 20)
                    
                    if horizontal_overlap:
                        # Tính điểm dựa trên khoảng cách
                        distance = abs(yellow_center_y - option_center_y)
                        score = max(0, 1 - distance / 20)  # Score giảm theo khoảng cách
                        
                        if score > best_score:
                            best_score = score
                            best_match = option
        
        if best_match and best_match['letter'] not in highlighted_letters:
            highlighted_letters.append(best_match['letter'])
    
    return highlighted_letters

def organize_content_by_questions(elements):
    """Tổ chức content theo từng câu hỏi"""
    questions_data = []
    current_question = None
    current_options = []
    
    for element in elements:
        if element['type'] == 'question':
            # Lưu câu hỏi trước đó nếu có
            if current_question is not None:
                questions_data.append({
                    'question': current_question,
                    'options': current_options.copy()
                })
            
            # Bắt đầu câu hỏi mới
            current_question = element['text']
            current_options = []
            
        elif element['type'] == 'option':
            current_options.append(element)
    
    # Lưu câu hỏi cuối cùng
    if current_question is not None:
        questions_data.append({
            'question': current_question,
            'options': current_options.copy()
        })
    
    return questions_data

def process_page_improved(page):
    """Xử lý một trang với logic cải tiến"""
    # Lấy yellow rectangles
    yellow_rects = find_yellow_rectangles(page)
    
    # Lấy tất cả text elements
    elements = get_all_text_elements(page)
    
    # Tìm highlighted letters
    highlighted_letters = match_highlights_to_options_precise(yellow_rects, elements)
    
    # Tổ chức theo câu hỏi
    questions_data = organize_content_by_questions(elements)
    
    # Gán đáp án cho từng câu hỏi
    for question_data in questions_data:
        question_data['answer'] = None
        
        # Tìm đáp án highlighted trong các options của câu hỏi này
        for option in question_data['options']:
            if option['letter'] in highlighted_letters:
                question_data['answer'] = option['letter']
                break
    
    return questions_data

# Đọc file PDF và xử lý
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

with open("output_corrected.txt", "w", encoding="utf-8") as out:
    # Bỏ qua trang đầu tiên (trang 0)
    for page_num in range(1, len(doc)):
        page = doc[page_num]
        
        # Xử lý trang
        questions_data = process_page_improved(page)
        
        # Xuất kết quả
        for question_data in questions_data:
            out.write(f"\n-- {question_data['question']}\n")
            
            for option in question_data['options']:
                out.write(option['text'] + "\n")
            
            if question_data['answer']:
                out.write(f"Dap an: {question_data['answer']}\n")
            else:
                out.write("Dap an: \n")

doc.close()
print("Da xuat noi dung PDF ra file output_corrected.txt kem dap an")
