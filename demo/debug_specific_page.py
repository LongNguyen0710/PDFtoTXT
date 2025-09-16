import fitz

# Mở PDF và kiểm tra trang có câu 19-21
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

# Tìm trang chứa câu 19
for page_num in range(1, min(10, len(doc))):  # Kiểm tra 10 trang đầu
    page = doc[page_num]
    text = page.get_text()
    
    if "19." in text and "Choose the correct group" in text:
        print(f"=== TRANG {page_num} ===")
        
        # Lưu vào file để tránh encoding issues
        with open("debug_page_text.txt", "w", encoding="utf-8") as f:
            f.write(f"=== TRANG {page_num} ===\n")
            f.write("Raw text:\n")
            lines = text.split('\n')
            for i, line in enumerate(lines):
                if line.strip():
                    f.write(f"{i:3d}: {line}\n")
            
            f.write("\n" + "="*50 + "\n")
            
            # Kiểm tra text với dict để xem cấu trúc
            blocks = page.get_text("dict")["blocks"]
            f.write("Structured text:\n")
            for block_idx, block in enumerate(blocks):
                if "lines" in block:
                    for line_idx, line in enumerate(block["lines"]):
                        line_text = ""
                        for span in line["spans"]:
                            line_text += span["text"]
                        if line_text.strip():
                            f.write(f"Block {block_idx}, Line {line_idx}: {line_text.strip()}\n")
        
        print("Debug info saved to debug_page_text.txt")
        break

doc.close()
