import fitz  # PyMuPDF

def debug_page_highlights(page_num, doc):
    """Debug chi tiết một trang để hiểu cách highlight được lưu trữ"""
    page = doc[page_num]
    print(f"\n=== DEBUG PAGE {page_num + 1} ===")
    
    # 1. Kiểm tra drawings
    drawings = page.get_drawings()
    print(f"Drawings found: {len(drawings)}")
    for i, drawing in enumerate(drawings):
        print(f"  Drawing {i}: {drawing}")
    
    # 2. Kiểm tra annotations
    annotations = list(page.annots())
    print(f"Annotations found: {len(annotations)}")
    for i, annot in enumerate(annotations):
        print(f"  Annotation {i}: type={annot.type}, rect={annot.rect}")
    
    # 3. Phân tích text với thuộc tính chi tiết
    blocks = page.get_text("dict")["blocks"]
    print(f"Text blocks found: {len(blocks)}")
    
    question_count = 0
    for block in blocks:
        if "lines" in block:
            for line in block["lines"]:
                line_text = ""
                for span in line["spans"]:
                    text = span["text"].strip()
                    if text:
                        line_text += text + " "
                
                line_text = line_text.strip()
                
                # Nếu là câu hỏi
                if line_text and line_text[0].isdigit() and ". " in line_text:
                    question_count += 1
                    print(f"\nQuestion {question_count}: {line_text[:50]}...")
                
                # Nếu là option A, B, C, D - debug chi tiết
                elif line_text and len(line_text) > 1 and line_text[0] in ["A", "B", "C", "D"] and line_text[1] == ".":
                    print(f"  Option {line_text[0]}: {line_text[:30]}...")
                    
                    # Debug từng span trong dòng này
                    for span in line["spans"]:
                        if span["text"].strip():
                            span_info = {
                                'text': span["text"][:20],
                                'bbox': span.get("bbox"),
                                'flags': span.get("flags"),
                                'font': span.get("font"),
                                'size': span.get("size"),
                                'color': span.get("color"),
                                'bgcolor': span.get("bgcolor")
                            }
                            print(f"    Span: {span_info}")
    
    print(f"Total questions on page: {question_count}")
    return question_count

# Test với một vài trang cụ thể
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

# Debug trang có câu hỏi 190-215 (khoảng trang 15-20)
for page_num in [15, 16, 17]:  # Trang 16, 17, 18
    if page_num < len(doc):
        debug_page_highlights(page_num, doc)
        print("\n" + "="*50)

doc.close()
