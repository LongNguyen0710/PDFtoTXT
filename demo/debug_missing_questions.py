import fitz  # PyMuPDF

def debug_specific_question_range(doc, target_questions=[207, 208, 209, 210]):
    """Debug các câu hỏi cụ thể để tìm hiểu tại sao thiếu options"""
    
    for page_num in range(1, len(doc)):
        page = doc[page_num]
        blocks = page.get_text("dict")["blocks"]
        
        found_questions = []
        found_options = []
        
        # Thu thập tất cả text elements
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
                        
                        # Kiểm tra nếu là câu hỏi
                        if line_text and line_text[0].isdigit() and ". " in line_text:
                            # Trích xuất số câu hỏi
                            try:
                                question_num = int(line_text.split('.')[0])
                                if question_num in target_questions:
                                    found_questions.append({
                                        'number': question_num,
                                        'text': line_text,
                                        'y_pos': min_y,
                                        'page': page_num + 1
                                    })
                            except:
                                pass
                        
                        # Kiểm tra nếu là option
                        elif line_text and len(line_text) > 1 and line_text[0] in ["A", "B", "C", "D"] and line_text[1] == ".":
                            found_options.append({
                                'letter': line_text[0],
                                'text': line_text,
                                'y_pos': min_y,
                                'page': page_num + 1
                            })
        
        # In kết quả cho trang này nếu có câu hỏi target
        if found_questions:
            print(f"\n=== PAGE {page_num + 1} ===")
            for q in found_questions:
                print(f"Question {q['number']}: {q['text'][:60]}...")
                
                # Tìm options gần câu hỏi này
                nearby_options = []
                for opt in found_options:
                    if opt['page'] == q['page'] and opt['y_pos'] > q['y_pos'] and opt['y_pos'] < q['y_pos'] + 100:
                        nearby_options.append(opt)
                
                nearby_options.sort(key=lambda x: x['y_pos'])
                
                if nearby_options:
                    print(f"  Found {len(nearby_options)} options:")
                    for opt in nearby_options[:3]:  # Chỉ hiển thị 3 options đầu
                        print(f"    {opt['letter']}: {opt['text'][:50]}...")
                else:
                    print(f"  NO OPTIONS FOUND for question {q['number']}")
                    
                    # Debug thêm: in tất cả text gần câu hỏi
                    print(f"  All text near question {q['number']}:")
                    all_text_near = []
                    for block in blocks:
                        if "lines" in block:
                            for line in block["lines"]:
                                line_text = ""
                                for span in line["spans"]:
                                    text = span["text"].strip()
                                    if text:
                                        line_text += text + " "
                                
                                line_text = line_text.strip()
                                if line_text:
                                    line_y = min(span["bbox"][1] for span in line["spans"] if span["text"].strip())
                                    if q['y_pos'] < line_y < q['y_pos'] + 150:
                                        all_text_near.append({
                                            'text': line_text,
                                            'y_pos': line_y
                                        })
                    
                    all_text_near.sort(key=lambda x: x['y_pos'])
                    for text_item in all_text_near[:10]:  # Hiển thị 10 dòng đầu
                        print(f"    {text_item['text'][:60]}...")

# Test với PDF
doc = fitz.open("NganhangcauhoiToefaType1.pdf")
debug_specific_question_range(doc, [207, 208, 209, 210, 231, 232, 233])
doc.close()
