import fitz  # PyMuPDF

def debug_specific_pages(doc, start_page=1, end_page=5):
    """Debug chi tiết các trang cụ thể để tìm pattern highlight"""
    for page_num in range(start_page, min(end_page + 1, len(doc))):
        page = doc[page_num]
        print(f"\n=== DEBUG PAGE {page_num + 1} ===")
        
        # 1. Kiểm tra drawings
        drawings = page.get_drawings()
        print(f"Drawings found: {len(drawings)}")
        yellow_rects = []
        for i, drawing in enumerate(drawings):
            if 'fill' in drawing and drawing['fill']:
                fill_color = drawing['fill']
                if isinstance(fill_color, (list, tuple)) and len(fill_color) >= 3:
                    r, g, b = fill_color[0], fill_color[1], fill_color[2]
                    if abs(r - 1.0) < 0.1 and abs(g - 1.0) < 0.1 and b < 0.1:
                        yellow_rects.append(drawing['rect'])
                        print(f"  Yellow rect {i}: {drawing['rect']}")
        
        # 2. Kiểm tra annotations
        annotations = list(page.annots())
        print(f"Annotations found: {len(annotations)}")
        for i, annot in enumerate(annotations):
            print(f"  Annotation {i}: type={annot.type}, rect={annot.rect}")
        
        # 3. Phân tích text với thuộc tính chi tiết
        blocks = page.get_text("dict")["blocks"]
        question_count = 0
        options_found = []
        
        for block in blocks:
            if "lines" in block:
                for line in block["lines"]:
                    line_text = ""
                    line_has_bgcolor = False
                    line_bgcolor_info = []
                    
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if text:
                            line_text += text + " "
                            
                            # Kiểm tra background color chi tiết
                            if 'bgcolor' in span and span['bgcolor'] is not None and span['bgcolor'] != 0:
                                bgcolor = span['bgcolor']
                                if isinstance(bgcolor, int):
                                    r = (bgcolor >> 16) & 0xFF
                                    g = (bgcolor >> 8) & 0xFF  
                                    b = bgcolor & 0xFF
                                    r, g, b = r/255.0, g/255.0, b/255.0
                                    line_bgcolor_info.append(f"RGB({r:.2f},{g:.2f},{b:.2f})")
                                    if r > 0.7 and g > 0.7 and b < 0.5:
                                        line_has_bgcolor = True
                    
                    line_text = line_text.strip()
                    
                    # Nếu là câu hỏi
                    if line_text and line_text[0].isdigit() and ". " in line_text:
                        question_count += 1
                        print(f"\nQuestion {question_count}: {line_text[:50]}...")
                    
                    # Nếu là option A, B, C, D
                    elif line_text and len(line_text) > 1 and line_text[0] in ["A", "B", "C", "D"] and line_text[1] == ".":
                        option_info = {
                            'letter': line_text[0],
                            'text': line_text[:50],
                            'has_bgcolor': line_has_bgcolor,
                            'bgcolor_info': line_bgcolor_info
                        }
                        options_found.append(option_info)
                        
                        status = "HIGHLIGHTED" if line_has_bgcolor else "normal"
                        print(f"  Option {line_text[0]}: {status} - {line_text[:30]}...")
                        if line_bgcolor_info:
                            print(f"    BG Colors: {', '.join(line_bgcolor_info)}")
        
        print(f"\nSummary for page {page_num + 1}:")
        print(f"  Questions: {question_count}")
        print(f"  Options: {len(options_found)}")
        print(f"  Yellow rectangles: {len(yellow_rects)}")
        print(f"  Highlighted options: {sum(1 for opt in options_found if opt['has_bgcolor'])}")
        
        highlighted_options = [opt['letter'] for opt in options_found if opt['has_bgcolor']]
        if highlighted_options:
            print(f"  Highlighted letters: {highlighted_options}")
        else:
            print(f"  No highlighted options found via bgcolor")

# Test với PDF
doc = fitz.open("NganhangcauhoiToefaType1.pdf")
debug_specific_pages(doc, 1, 10)  # Debug trang 2-11
doc.close()
