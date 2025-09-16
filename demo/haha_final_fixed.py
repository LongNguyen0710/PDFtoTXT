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

def get_text_with_positions_simple(page):
    """Sử dụng phương pháp simple text extraction kết hợp với position"""
    # Lấy text đơn giản
    simple_text = page.get_text()
    lines = simple_text.split('\n')
    
    # Lấy position từ dict method
    blocks = page.get_text("dict")["blocks"]
    position_map = {}
    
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
                    position_map[line_text] = line_bbox
    
    # Kết hợp simple text với positions
    elements = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Tìm position tương ứng
        bbox = None
        for text_key, pos in position_map.items():
            if line in text_key or text_key in line:
                bbox = pos
                break
        
        # Phân loại element
        element_type = "other"
        letter = None
        
        if line and line[0].isdigit() and '. ' in line:
            element_type = "question"
        elif len(line) > 1:
            # Nhận diện options với nhiều format
            if line[1] == "." and line[0] in ["A", "B", "C", "D"]:
                element_type = "option"
                letter = line[0]
            elif line[1] == "." and line[0] in ["a", "b", "c", "d"]:
                element_type = "option"
                letter = line[0].upper()
            elif line[1] == " " and line[0] in ["A", "B", "C", "D"]:
                element_type = "option"
                letter = line[0]
        
        elements.append({
            'text': line,
            'bbox': bbox,
            'y_position': bbox.y0 if bbox else 0,
            'type': element_type,
            'letter': letter
        })
    
    # Sắp xếp theo vị trí y
    elements.sort(key=lambda x: x['y_position'])
    return elements

def find_best_matching_option(yellow_rect, options):
    """Tìm option khớp nhất với yellow rectangle"""
    best_match = None
    best_score = 0
    
    for option in options:
        if not option['bbox']:
            continue
            
        option_bbox = option['bbox']
        
        # Tính toán overlap
        if yellow_rect.intersects(option_bbox):
            intersection = yellow_rect & option_bbox
            overlap_area = intersection.width * intersection.height
            
            # Tính tỷ lệ overlap
            yellow_area = yellow_rect.width * yellow_rect.height
            option_area = option_bbox.width * option_bbox.height
            
            overlap_ratio = overlap_area / min(yellow_area, option_area) if min(yellow_area, option_area) > 0 else 0
            
            if overlap_ratio > best_score:
                best_score = overlap_ratio
                best_match = option
        
        # Kiểm tra proximity
        else:
            yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
            option_center_y = (option_bbox.y0 + option_bbox.y1) / 2
            
            # Kiểm tra khoảng cách theo chiều dọc
            vertical_distance = abs(yellow_center_y - option_center_y)
            
            if vertical_distance < 20:
                # Kiểm tra overlap theo chiều ngang
                horizontal_gap = max(0, max(yellow_rect.x0 - option_bbox.x1, option_bbox.x0 - yellow_rect.x1))
                
                if horizontal_gap < 30:
                    proximity_score = max(0, 1 - vertical_distance / 20) * max(0, 1 - horizontal_gap / 30)
                    
                    if proximity_score > best_score:
                        best_score = proximity_score
                        best_match = option
    
    return best_match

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

def process_page_fixed(page):
    """Xử lý một trang với logic đã sửa"""
    # Lấy yellow rectangles
    yellow_rects = find_yellow_rectangles(page)
    
    # Lấy text elements bằng phương pháp cải tiến
    elements = get_text_with_positions_simple(page)
    
    # Tổ chức theo câu hỏi
    questions_data = organize_content_by_questions(elements)
    
    # Tìm đáp án cho từng câu hỏi
    for question_data in questions_data:
        question_data['answer'] = None
        
        if not question_data['options']:
            continue
            
        # Tìm yellow rect phù hợp cho câu hỏi này
        valid_options = [opt for opt in question_data['options'] if opt['bbox']]
        if not valid_options:
            continue
            
        question_start_y = min(opt['y_position'] for opt in valid_options) - 30
        question_end_y = max(opt['y_position'] for opt in valid_options) + 30
        
        # Tìm yellow rects trong khoảng của câu hỏi
        best_match = None
        best_score = 0
        
        for yellow_rect in yellow_rects:
            yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
            
            if question_start_y <= yellow_center_y <= question_end_y:
                match = find_best_matching_option(yellow_rect, valid_options)
                if match:
                    # Tính điểm dựa trên khoảng cách
                    distance = abs(yellow_center_y - match['y_position'])
                    score = max(0, 1 - distance / 30)
                    
                    if score > best_score:
                        best_score = score
                        best_match = match
        
        if best_match:
            question_data['answer'] = best_match['letter']
    
    return questions_data

# Đọc file PDF và xử lý
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

with open("output_final_fixed.txt", "w", encoding="utf-8") as out:
    # Bỏ qua trang đầu tiên (trang 0)
    for page_num in range(1, len(doc)):
        page = doc[page_num]
        
        # Xử lý trang
        questions_data = process_page_fixed(page)
        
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
print("Da xuat noi dung PDF ra file output_final_fixed.txt kem dap an")
