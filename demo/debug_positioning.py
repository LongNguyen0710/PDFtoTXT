import fitz  # PyMuPDF

def debug_first_few_questions(doc, page_num=1):
    """Debug chi tiết vài câu hỏi đầu tiên để hiểu positioning"""
    page = doc[page_num]
    print(f"\n=== DEBUG PAGE {page_num + 1} ===")
    
    # Lấy yellow rectangles
    drawings = page.get_drawings()
    yellow_rects = []
    for drawing in drawings:
        if 'fill' in drawing and drawing['fill']:
            fill_color = drawing['fill']
            if isinstance(fill_color, (list, tuple)) and len(fill_color) >= 3:
                r, g, b = fill_color[0], fill_color[1], fill_color[2]
                if abs(r - 1.0) < 0.1 and abs(g - 1.0) < 0.1 and b < 0.1:
                    if 'rect' in drawing:
                        yellow_rects.append(fitz.Rect(drawing['rect']))
    
    yellow_rects.sort(key=lambda rect: rect.y0)
    print(f"Found {len(yellow_rects)} yellow rectangles:")
    for i, rect in enumerate(yellow_rects):
        print(f"  Rect {i}: {rect}")
    
    # Lấy text elements
    blocks = page.get_text("dict")["blocks"]
    questions = []
    options = []
    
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
                    min_x = min(span["bbox"][0] for span in line_spans)
                    min_y = min(span["bbox"][1] for span in line_spans)
                    max_x = max(span["bbox"][2] for span in line_spans)
                    max_y = max(span["bbox"][3] for span in line_spans)
                    
                    line_bbox = fitz.Rect(min_x, min_y, max_x, max_y)
                    
                    if line_text and line_text[0].isdigit() and ". " in line_text:
                        questions.append({
                            'text': line_text,
                            'bbox': line_bbox,
                            'y_pos': min_y
                        })
                    elif line_text and len(line_text) > 1 and line_text[0] in ["A", "B", "C", "D"] and line_text[1] == ".":
                        options.append({
                            'letter': line_text[0],
                            'text': line_text,
                            'bbox': line_bbox,
                            'y_pos': min_y
                        })
    
    questions.sort(key=lambda x: x['y_pos'])
    options.sort(key=lambda x: x['y_pos'])
    
    print(f"\nFound {len(questions)} questions and {len(options)} options")
    
    # Debug first few questions
    for q_idx in range(min(3, len(questions))):
        question = questions[q_idx]
        print(f"\nQuestion {q_idx}: {question['text'][:50]}...")
        print(f"  Question bbox: {question['bbox']}")
        
        # Find options for this question (next 3 options after this question)
        question_options = []
        for opt in options:
            if opt['y_pos'] > question['y_pos']:
                question_options.append(opt)
                if len(question_options) >= 3:
                    break
        
        print(f"  Options for this question:")
        for opt in question_options:
            print(f"    {opt['letter']}: {opt['text'][:30]}...")
            print(f"      Option bbox: {opt['bbox']}")
            
            # Check which yellow rect matches this option
            for rect_idx, yellow_rect in enumerate(yellow_rects):
                if yellow_rect.intersects(opt['bbox']):
                    intersection = yellow_rect & opt['bbox']
                    overlap_area = intersection.width * intersection.height
                    print(f"      MATCHES Yellow Rect {rect_idx} - Overlap: {overlap_area:.2f}")
                else:
                    # Check proximity
                    yellow_center_y = (yellow_rect.y0 + yellow_rect.y1) / 2
                    option_center_y = (opt['bbox'].y0 + opt['bbox'].y1) / 2
                    distance = abs(yellow_center_y - option_center_y)
                    if distance < 20:
                        print(f"      NEAR Yellow Rect {rect_idx} - Distance: {distance:.2f}")

# Test với PDF
doc = fitz.open("NganhangcauhoiToefaType1.pdf")
debug_first_few_questions(doc, 1)  # Debug trang 2
doc.close()
