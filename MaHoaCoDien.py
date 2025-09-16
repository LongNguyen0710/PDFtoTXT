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

# Chương trình chính
if __name__ == "__main__":
    # Tạo danh sách các đối tượng Person
    danh_sach = [
        Person(1, "Nguyen Van A", "15/03/1990"),
        Person(2, "Tran Thi B", "21/06/1987"),
        Person(3, "Le Van C", "10/12/2000"),
    ]

    nam_hien_tai = 2025

    print("Thong tin nguoi va nam am lich:")
    for person in danh_sach:
        nam_am_lich = person.tinh_nam_am_lich()
        tuoi = person.tinh_tuoi(nam_hien_tai)
        print(f"ID: {person.ID}, Ho ten: {person.hoten}, Ngay sinh: {person.ngaysinh}, Nam am lich: {nam_am_lich}, Tuoi: {tuoi}")
