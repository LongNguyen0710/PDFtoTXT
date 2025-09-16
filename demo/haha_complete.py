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
    """Lấy tất cả text elements với vị trí, bao gồm câu hỏi và options (cả A,B,C và a,b,c)"""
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
                    letter = None
                    
                    if line_text and line_text[0].isdigit() and ". " in line_text:
                        element_type = "question"
                    elif line_text and len(line_text) > 1 and line_text[1] == ".":
                        # Kiểm tra cả uppercase và lowercase options
                        if line_text[0] in ["A", "B", "C", "D"]:
                            element_type = "option"
                            letter = line_text[0]
                        elif line_text[0] in ["a", "b", "c", "d"]:
                            element_type = "option"
                            letter = line_text[0].upper()  # Chuyển thành uppercase để thống nhất
                    
                    elements.append({
                        'text': line_text,
                        'bbox': line_bbox,
                        'y_position': min_y,
                        'type': element_type,
                        'letter': letter
                    })
    
    # Sắp xếp theo vị trí y (từ trên xuống dưới)
    elements.sort(key=lambda x: x['y_position'])
    return elements

def find_best_matching_option(yellow_rect, options):
    """Tìm option khớp nhất với yellow rectangle"""
    best_match = None
    best_score = 0
    
    for option in options:
        option_bbox = option['bbox']
        
        # Tính toán overlap chính xác
        if yellow_rect.intersects(option_bbox):
            intersection = yellow_rect & option_bbox
            overlap_area = intersection.width * intersection.height
            
            # Tính tỷ lệ overlap so với diện tích yellow rect
            yellow_area = yellow_rect.width * yellow_rect.height
            overlap_ratio = overlap_area / yellow_area if yellow_area > 0 else 0
            
            if overlap_ratio > best_score:
                best_score = overlap_ratio
                best_match = option
        
        # Kiểm tra proximity nếu không có overlap
        else:
            yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
            option_center_y = (option_bbox.y0 + option_bbox.y1) / 2
            
            # Chỉ xem xét nếu gần nhau theo chiều dọc
            if abs(yellow_center_y - option_center_y) < 15:
                # Kiểm tra overlap theo chiều ngang
                horizontal_overlap = not (yellow_rect.x1 < option_bbox.x0 or 
                                        yellow_rect.x0 > option_bbox.x1)
                
                if horizontal_overlap:
                    # Tính điểm dựa trên khoảng cách
                    distance = abs(yellow_center_y - option_center_y)
                    proximity_score = max(0, 1 - distance / 15)
                    
                    if proximity_score > best_score:
                        best_score = proximity_score
                        best_match = option
    
    return best_match

def organize_content_by_questions(elements):
    """Tổ chức content theo từng câu hỏi - xử lý cả hai format"""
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

def process_page_complete(page):
    """Xử lý một trang với logic hoàn chỉnh cho cả hai format câu hỏi"""
    # Lấy yellow rectangles
    yellow_rects = find_yellow_rectangles(page)
    
    # Lấy tất cả text elements
    elements = get_all_text_elements(page)
    
    # Tổ chức theo câu hỏi
    questions_data = organize_content_by_questions(elements)
    
    # Tìm đáp án cho từng câu hỏi
    for question_data in questions_data:
        question_data['answer'] = None
        
        # Tìm yellow rect gần nhất với các options của câu hỏi này
        for yellow_rect in yellow_rects:
            best_option = find_best_matching_option(yellow_rect, question_data['options'])
            
            if best_option:
                # Kiểm tra xem yellow rect này có thuộc về câu hỏi này không
                # bằng cách so sánh vị trí y
                if question_data['options']:
                    first_option_y = question_data['options'][0]['y_position']
                    last_option_y = question_data['options'][-1]['y_position']
                    yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
                    
                    # Nếu yellow rect nằm trong khoảng của các options (với tolerance lớn hơn)
                    if first_option_y - 30 <= yellow_center_y <= last_option_y + 30:
                        question_data['answer'] = best_option['letter']
                        break
    
    return questions_data

# Đọc file PDF và xử lý
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

with open("output_complete.txt", "w", encoding="utf-8") as out:
    # Bỏ qua trang đầu tiên (trang 0)
    for page_num in range(1, len(doc)):
        page = doc[page_num]
        
        # Xử lý trang
        questions_data = process_page_complete(page)
        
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
print("Da xuat noi dung PDF ra file output_complete.txt kem dap an")
