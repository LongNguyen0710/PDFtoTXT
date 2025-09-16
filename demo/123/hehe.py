import fitz  # PyMuPDF
import csv

# Đọc đáp án từ file CSV
answers = {}
with open("answers.csv", newline="", encoding="utf-8") as csvfile:
    reader = csv.reader(csvfile)
    for row in reader:
        if row:
            q_num, ans = row
            answers[q_num.strip()] = ans.strip()

# Đọc file PDF
doc = fitz.open("NganhangcauhoiToefaType1.pdf")

with open("output.txt", "w", encoding="utf-8") as out:
    current_question = None
    options_seen = 0

    for page in doc:
        blocks = page.get_text("dict")["blocks"]

        for block in blocks:
            if "lines" in block:
                for line in block["lines"]:
                    line_text = ""
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if not text:
                            continue
                        line_text += text + " "

                    line_text = line_text.strip()
                    if not line_text:
                        continue

                    # Nếu là câu hỏi
                    if line_text[0].isdigit():
                        qnum = "".join([c for c in line_text if c.isdigit()])
                        current_question = qnum
                        options_seen = 0
                        out.write(f"\n-- {line_text}\n")

                    # Nếu là phương án A, B, C, D
                    elif line_text[0] in ["A", "B", "C", "D"] and line_text[1] == ".":
                        out.write(line_text + "\n")
                        options_seen += 1

                        # Sau khi gặp C hoặc D → chèn đáp án
                        if (options_seen == 3 or options_seen == 4) and current_question:
                            answer = answers.get(current_question, "")
                            out.write(f"Đáp án: {answer}\n")

                    else:
                        out.write(line_text + "\n")

print("✅ Đã xuất nội dung PDF ra file output.txt kèm đáp án")
