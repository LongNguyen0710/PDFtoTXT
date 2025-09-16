class Person:
    def __init__(self, ID, hoten, ngaysinh):
        self.ID = ID
        self.hoten = hoten
        self.ngaysinh = ngaysinh

    def tinh_nam_am_lich(self):
        nam_duong_lich = int(self.ngaysinh.split("/")[-1])
        B = nam_duong_lich - 3
        can = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
        chi = ["Tý", "Sữu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
        
        can_index = B % 10
        chi_index = B % 12

        return f"{can[can_index]} {chi[chi_index]}"

    def tinh_tuoi(self, nam_hien_tai):
        nam_duong_lich = int(self.ngaysinh.split("/")[-1])
        return nam_hien_tai - nam_duong_lich

def doc_file(filename):
    danh_sach = []
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():  # Bỏ qua dòng trống
                ID, hoten, ngaysinh = line.strip().split(",")
                danh_sach.append(Person(ID, hoten, ngaysinh))
    return danh_sach

def in_danh_sach(danh_sach, nam_hien_tai):
    print("Thông tin các đối tượng trong danh sách:")
    for person in danh_sach:
        nam_am_lich = person.tinh_nam_am_lich()
        tuoi = person.tinh_tuoi(nam_hien_tai)
        print(f"ID: {person.ID}, Họ tên: {person.hoten}, Tuổi: {tuoi}, Năm âm lịch: {nam_am_lich}")

def sap_xep_theo_tuoi(danh_sach, nam_hien_tai):
    return sorted(danh_sach, key=lambda person: person.tinh_tuoi(nam_hien_tai))

if __name__ == "__main__":
    filename = "DataPerson.txt"
    nam_hien_tai = 2025

    # Đọc dữ liệu từ file
    danh_sach = doc_file(filename)

    # In thông tin các đối tượng trong danh sách
    in_danh_sach(danh_sach, nam_hien_tai)

    # Sắp xếp danh sách theo tuổi và in lại
    danh_sach_sap_xep = sap_xep_theo_tuoi(danh_sach, nam_hien_tai)
    print("\nDanh sách sau khi sắp xếp theo tuổi:")
    in_danh_sach(danh_sach_sap_xep, nam_hien_tai)
