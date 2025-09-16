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

def get_all_text_elements_enhanced(page):
    """Lấy tất cả text elements với nhiều format khác nhau"""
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
                    
                    # Phân loại element với nhiều pattern
                    element_type = "other"
                    letter = None
                    
                    # Nhận diện câu hỏi
                    if line_text and line_text[0].isdigit() and ". " in line_text:
                        element_type = "question"
                    
                    # Nhận diện options với nhiều format
                    elif len(line_text) > 1:
                        # Format 1: A. B. C. (uppercase với dấu chấm)
                        if line_text[1] == "." and line_text[0] in ["A", "B", "C", "D"]:
                            element_type = "option"
                            letter = line_text[0]
                        # Format 2: a. b. c. (lowercase với dấu chấm)
                        elif line_text[1] == "." and line_text[0] in ["a", "b", "c", "d"]:
                            element_type = "option"
                            letter = line_text[0].upper()
                        # Format 3: A) B) C) (với dấu ngoặc đơn)
                        elif line_text[1] == ")" and line_text[0] in ["A", "B", "C", "D"]:
                            element_type = "option"
                            letter = line_text[0]
                        # Format 4: (A) (B) (C) (trong ngoặc đơn)
                        elif line_text.startswith("(") and len(line_text) > 2 and line_text[2] == ")" and line_text[1] in ["A", "B", "C", "D"]:
                            element_type = "option"
                            letter = line_text[1]
                        # Format 5: Chỉ có chữ cái đơn A B C (không có dấu chấm)
                        elif len(line_text) == 1 and line_text[0] in ["A", "B", "C", "D"]:
                            element_type = "option"
                            letter = line_text[0]
                        # Format 6: Bắt đầu bằng A B C theo sau bởi khoảng trắng
                        elif line_text[0] in ["A", "B", "C", "D"] and (len(line_text) == 1 or line_text[1] == " "):
                            element_type = "option"
                            letter = line_text[0]
                    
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

def find_best_matching_option_enhanced(yellow_rect, options):
    """Tìm option khớp nhất với yellow rectangle - cải tiến"""
    best_match = None
    best_score = 0
    
    for option in options:
        option_bbox = option['bbox']
        
        # Phương pháp 1: Overlap trực tiếp
        if yellow_rect.intersects(option_bbox):
            intersection = yellow_rect & option_bbox
            overlap_area = intersection.width * intersection.height
            
            # Tính tỷ lệ overlap so với cả hai diện tích
            yellow_area = yellow_rect.width * yellow_rect.height
            option_area = option_bbox.width * option_bbox.height
            
            overlap_ratio_yellow = overlap_area / yellow_area if yellow_area > 0 else 0
            overlap_ratio_option = overlap_area / option_area if option_area > 0 else 0
            
            # Lấy tỷ lệ cao hơn
            overlap_score = max(overlap_ratio_yellow, overlap_ratio_option)
            
            if overlap_score > best_score:
                best_score = overlap_score
                best_match = option
        
        # Phương pháp 2: Proximity với tolerance cao
        else:
            yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
            option_center_y = (option_bbox.y0 + option_bbox.y1) / 2
            
            # Kiểm tra khoảng cách theo chiều dọc
            vertical_distance = abs(yellow_center_y - option_center_y)
            
            if vertical_distance < 25:  # Tăng tolerance
                # Kiểm tra overlap theo chiều ngang với tolerance
                horizontal_gap = max(0, max(yellow_rect.x0 - option_bbox.x1, option_bbox.x0 - yellow_rect.x1))
                
                if horizontal_gap < 50:  # Cho phép gap lớn hơn
                    # Tính điểm dựa trên khoảng cách
                    proximity_score = max(0, 1 - vertical_distance / 25) * max(0, 1 - horizontal_gap / 50)
                    
                    if proximity_score > best_score:
                        best_score = proximity_score
                        best_match = option
    
    return best_match

def organize_content_by_questions_enhanced(elements):
    """Tổ chức content theo từng câu hỏi - cải tiến"""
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

def process_page_optimized(page):
    """Xử lý một trang với logic tối ưu"""
    # Lấy yellow rectangles
    yellow_rects = find_yellow_rectangles(page)
    
    # Lấy tất cả text elements với detection cải tiến
    elements = get_all_text_elements_enhanced(page)
    
    # Tổ chức theo câu hỏi
    questions_data = organize_content_by_questions_enhanced(elements)
    
    # Tìm đáp án cho từng câu hỏi với thuật toán cải tiến
    for question_data in questions_data:
        question_data['answer'] = None
        
        if not question_data['options']:
            continue
            
        # Tìm yellow rect phù hợp nhất cho câu hỏi này
        question_start_y = min(opt['y_position'] for opt in question_data['options']) - 50
        question_end_y = max(opt['y_position'] for opt in question_data['options']) + 50
        
        # Lọc yellow rects trong khoảng của câu hỏi
        relevant_rects = []
        for yellow_rect in yellow_rects:
            yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
            if question_start_y <= yellow_center_y <= question_end_y:
                relevant_rects.append(yellow_rect)
        
        # Tìm match tốt nhất trong các rects liên quan
        best_overall_match = None
        best_overall_score = 0
        
        for yellow_rect in relevant_rects:
            match = find_best_matching_option_enhanced(yellow_rect, question_data['options'])
            if match:
                # Tính điểm tổng thể dựa trên nhiều yếu tố
                yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
                option_center_y = (match['bbox'].y0 + match['bbox'].y1) / 2
                distance_score = max(0, 1 - abs(yellow_center_y - option_center_y) / 25)
                
                if distance_score > best_overall_score:
                    best_overall_score = distance_score
                    best_overall_match = match
        
        if best_overall_match:
            question_data['answer'] = best_overall_match['letter']
    
    return questions_data

# Đọc file PDF và xử lý
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

with open("output_optimized.txt", "w", encoding="utf-8") as out:
    # Bỏ qua trang đầu tiên (trang 0)
    for page_num in range(1, len(doc)):
        page = doc[page_num]
        
        # Xử lý trang
        questions_data = process_page_optimized(page)
        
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
print("Da xuat noi dung PDF ra file output_optimized.txt kem dap an")
