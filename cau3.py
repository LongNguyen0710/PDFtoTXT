import os

class Person:
    def __init__(self, ID, hoten, ngaysinh):
        self.ID = ID
        self.hoten = hoten
        self.ngaysinh = ngaysinh

    def tinh_nam_am_lich(self):
        nam_duong_lich = int(self.ngaysinh.split("/")[-1])
        B = nam_duong_lich - 3
        can = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
        chi = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]

        can_index = B % 10
        chi_index = B % 12

        return f"{can[can_index]} {chi[chi_index]}"

    def tinh_tuoi(self, nam_hien_tai):
        nam_duong_lich = int(self.ngaysinh.split("/")[-1])
        return nam_hien_tai - nam_duong_lich

def doc_file(filename):
    danh_sach = []
    if not os.path.exists(filename):
        print(f"Không tìm thấy file: {filename}. Vui lòng kiểm tra lại đường dẫn.")
        return danh_sach
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            data = line.strip().split(",")
            if len(data) != 3:
                print(f"Dữ liệu không hợp lệ: {line}")
                continue
            ID, hoten, ngaysinh = data
            danh_sach.append(Person(ID, hoten, ngaysinh))
    return danh_sach

if __name__ == "__main__":
    # Đường dẫn đến file
    filename = "DataPerson.txt"  

    # Đọc file và tạo danh sách đối tượng Person
    danh_sach = doc_file(filename)

    if not danh_sach:
        print("Danh sách người trống. Vui lòng kiểm tra lại file dữ liệu.")
    else:
        nam_hien_tai = 2025

        # In thông tin từng đối tượng
        print("Thông tin các đối tượng:")
        for person in danh_sach:
            nam_am_lich = person.tinh_nam_am_lich()
            tuoi = person.tinh_tuoi(nam_hien_tai)
            print(f"ID: {person.ID}, Họ tên: {person.hoten}, Ngày sinh: {person.ngaysinh}, Năm âm lịch: {nam_am_lich}, Tuổi: {tuoi}")

        # Sắp xếp danh sách theo tuổi tăng dần
        danh_sach.sort(key=lambda x: x.tinh_tuoi(nam_hien_tai))

        # In danh sách sau khi sắp xếp
        print("\nDanh sách sau khi sắp xếp theo tuổi tăng dần:")
        for person in danh_sach:
            nam_am_lich = person.tinh_nam_am_lich()
            tuoi = person.tinh_tuoi(nam_hien_tai)
            print(f"ID: {person.ID}, Họ tên: {person.hoten}, Ngày sinh: {person.ngaysinh}, Năm âm lịch: {nam_am_lich}, Tuổi: {tuoi}")
