import fitz  # PyMuPDF

def find_highlighted_text_by_drawings(page):
    """Tìm text được highlight thông qua các drawing objects (hình chữ nhật màu vàng)"""
    highlighted_rects = []
    
    # Lấy tất cả các drawing objects
    drawings = page.get_drawings()
    
    for drawing in drawings:
        # Kiểm tra nếu là hình chữ nhật có màu vàng
        if 'fill' in drawing and drawing['fill']:
            fill_color = drawing['fill']
            # Kiểm tra màu vàng chính xác (1.0, 1.0, 0.0)
            if isinstance(fill_color, (list, tuple)) and len(fill_color) >= 3:
                r, g, b = fill_color[0], fill_color[1], fill_color[2]
                # Màu vàng chính xác: R=1.0, G=1.0, B=0.0
                if abs(r - 1.0) < 0.1 and abs(g - 1.0) < 0.1 and b < 0.1:
                    if 'rect' in drawing:
                        highlighted_rects.append(drawing['rect'])
    
    return highlighted_rects

def get_text_with_positions(page):
    """Lấy text cùng với vị trí của chúng - bao gồm cả dòng hoàn chỉnh"""
    text_items = []
    blocks = page.get_text("dict")["blocks"]
    
    for block in blocks:
        if "lines" in block:
            for line in block["lines"]:
                # Xây dựng text và bbox của toàn bộ dòng
                line_text = ""
                line_spans = []
                
                for span in line["spans"]:
                    text = span["text"].strip()
                    if text:
                        line_text += text + " "
                        line_spans.append(span)
                
                line_text = line_text.strip()
                
                # Nếu là dòng option A, B, C, D
                if line_text and len(line_text) > 1 and line_text[0] in ["A", "B", "C", "D"] and line_text[1] == ".":
                    # Tính bbox của toàn bộ dòng
                    if line_spans:
                        min_x = min(span["bbox"][0] for span in line_spans)
                        min_y = min(span["bbox"][1] for span in line_spans)
                        max_x = max(span["bbox"][2] for span in line_spans)
                        max_y = max(span["bbox"][3] for span in line_spans)
                        
                        line_bbox = fitz.Rect(min_x, min_y, max_x, max_y)
                        
                        text_items.append({
                            'text': line_text,
                            'bbox': line_bbox,
                            'answer_letter': line_text[0]
                        })
    
    return text_items

def find_highlighted_answers_comprehensive(page, debug=False):
    """Tìm đáp án được highlight bằng nhiều phương pháp kết hợp"""
    highlighted_answers = []
    
    # Lấy các vùng highlight màu vàng
    highlighted_rects = find_highlighted_text_by_drawings(page)
    text_items = get_text_with_positions(page)
    
    if debug:
        print(f"Found {len(highlighted_rects)} yellow highlight rectangles")
        print(f"Found {len(text_items)} answer options")
    
    # Phương pháp 1: Exact intersection
    for highlight_rect in highlighted_rects:
        best_match = None
        best_overlap_area = 0
        
        for text_item in text_items:
            text_bbox = text_item['bbox']
            
            if text_bbox.intersects(highlight_rect):
                intersection = text_bbox & highlight_rect
                overlap_area = intersection.width * intersection.height
                
                if overlap_area > best_overlap_area:
                    best_overlap_area = overlap_area
                    best_match = text_item
        
        if best_match and best_overlap_area > 0:
            answer_letter = best_match['answer_letter']
            if answer_letter not in highlighted_answers:
                highlighted_answers.append(answer_letter)
                if debug:
                    print(f"Exact match: {answer_letter} - {best_match['text'][:30]}...")
    
    # Phương pháp 2: Proximity-based matching với tolerance
    if len(highlighted_answers) < len(highlighted_rects):
        for highlight_rect in highlighted_rects:
            closest_match = None
            min_distance = float('inf')
            
            for text_item in text_items:
                if text_item['answer_letter'] in highlighted_answers:
                    continue  # Skip already matched
                    
                text_bbox = text_item['bbox']
                
                # Tính khoảng cách giữa centers
                highlight_center_x = (highlight_rect.x0 + highlight_rect.x1) / 2
                highlight_center_y = (highlight_rect.y0 + highlight_rect.y1) / 2
                text_center_x = (text_bbox.x0 + text_bbox.x1) / 2
                text_center_y = (text_bbox.y0 + text_bbox.y1) / 2
                
                distance = ((highlight_center_x - text_center_x) ** 2 + 
                           (highlight_center_y - text_center_y) ** 2) ** 0.5
                
                # Chỉ xem xét nếu khoảng cách hợp lý (trong cùng dòng)
                if distance < 50 and abs(highlight_center_y - text_center_y) < 10:
                    if distance < min_distance:
                        min_distance = distance
                        closest_match = text_item
            
            if closest_match:
                answer_letter = closest_match['answer_letter']
                if answer_letter not in highlighted_answers:
                    highlighted_answers.append(answer_letter)
                    if debug:
                        print(f"Proximity match: {answer_letter} - {closest_match['text'][:30]}...")
    
    if debug:
        print(f"Total highlighted answers found: {len(highlighted_answers)}")
    
    return highlighted_answers

def has_yellow_highlight_in_span(span, debug=False):
    """Kiểm tra xem span có được tô màu vàng không - chỉ dùng background color thực sự"""
    text = span.get('text', '').strip()
    
    # Chỉ kiểm tra background color thực sự, bỏ qua flags
    if 'bgcolor' in span and span['bgcolor'] is not None and span['bgcolor'] != 0:
        bgcolor = span['bgcolor']
        if isinstance(bgcolor, int):
            # Chuyển đổi từ int sang RGB
            r = (bgcolor >> 16) & 0xFF
            g = (bgcolor >> 8) & 0xFF  
            b = bgcolor & 0xFF
            # Normalize to 0-1 range
            r, g, b = r/255.0, g/255.0, b/255.0
            
            if debug and text and len(text) > 1 and text[0] in ["A", "B", "C", "D"]:
                print(f"  Background RGB: ({r:.2f}, {g:.2f}, {b:.2f})")
            
            # Kiểm tra màu vàng (R và G cao, B thấp)
            if r > 0.7 and g > 0.7 and b < 0.5:
                return True
    
    return False

def extract_questions_and_answers(page):
    """Trích xuất tất cả câu hỏi và đáp án từ một trang"""
    questions = []
    current_question = None
    current_options = []
    
    blocks = page.get_text("dict")["blocks"]
    
    for block in blocks:
        if "lines" in block:
            for line in block["lines"]:
                line_text = ""
                is_highlighted_line = False
                
                # Xây dựng text của dòng và kiểm tra highlight
                for span in line["spans"]:
                    text = span["text"].strip()
                    if not text:
                        continue
                    line_text += text + " "
                    
                    # Kiểm tra xem dòng này có được highlight không
                    if has_yellow_highlight_in_span(span):
                        is_highlighted_line = True

                line_text = line_text.strip()
                if not line_text:
                    continue

                # Nếu là câu hỏi (bắt đầu bằng số)
                if line_text and line_text[0].isdigit() and ". " in line_text:
                    # Lưu câu hỏi trước đó nếu có
                    if current_question and current_options:
                        questions.append({
                            'question': current_question,
                            'options': current_options.copy(),
                            'highlighted_answer': None  # Sẽ được cập nhật sau
                        })
                    
                    # Bắt đầu câu hỏi mới
                    current_question = line_text
                    current_options = []

                # Nếu là phương án A, B, C, D
                elif line_text and len(line_text) > 1 and line_text[0] in ["A", "B", "C", "D"] and line_text[1] == ".":
                    current_options.append(line_text)
                    
                    # Nếu dòng này được highlight, lưu đáp án
                    if is_highlighted_line and current_question:
                        # Cập nhật đáp án cho câu hỏi hiện tại
                        if questions and questions[-1]['question'] != current_question:
                            # Câu hỏi mới chưa được thêm vào danh sách
                            pass
                        elif questions:
                            # Cập nhật câu hỏi cuối cùng
                            questions[-1]['highlighted_answer'] = line_text[0]
    
    # Lưu câu hỏi cuối cùng
    if current_question and current_options:
        questions.append({
            'question': current_question,
            'options': current_options.copy(),
            'highlighted_answer': None
        })
    
    return questions

def process_page_improved(page, debug=False):
    """Xử lý một trang với logic cải tiến"""
    # Phương pháp 1: Sử dụng position-based detection
    highlighted_answers_by_position = find_highlighted_answers_comprehensive(page, debug)
    
    # Phương pháp 2: Trích xuất câu hỏi và kiểm tra highlight trực tiếp
    questions = extract_questions_and_answers(page)
    
    # Kết hợp kết quả từ cả hai phương pháp
    for i, question in enumerate(questions):
        if question['highlighted_answer'] is None:
            # Thử sử dụng kết quả từ position-based detection
            if i < len(highlighted_answers_by_position):
                question['highlighted_answer'] = highlighted_answers_by_position[i]
    
    if debug:
        print(f"Page processed: {len(questions)} questions, {len(highlighted_answers_by_position)} position-based answers")
    
    return questions

# Đọc file PDF
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

with open("output_fixed.txt", "w", encoding="utf-8") as out:
    # Bỏ qua trang đầu tiên (trang 0)
    for page_num in range(1, len(doc)):
        page = doc[page_num]
        
        # Xử lý trang với logic cải tiến
        questions = process_page_improved(page, debug=False)
        
        # Xuất kết quả
        for question in questions:
            out.write(f"\n-- {question['question']}\n")
            
            for option in question['options']:
                out.write(option + "\n")
            
            if question['highlighted_answer']:
                out.write(f"Dap an: {question['highlighted_answer']}\n")
            else:
                out.write("Dap an: \n")

doc.close()
print("Da xuat noi dung PDF ra file output_fixed.txt kem dap an")
