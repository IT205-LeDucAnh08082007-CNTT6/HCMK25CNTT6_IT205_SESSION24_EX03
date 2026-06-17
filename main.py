"""
PHẦN 1: PHÂN TÍCH THIẾT KẾ (CODE REVIEW & ARCHITECTURE)

1: Tại sao point_value_vnd lại được đặt làm Class Attribute thay vì Instance Attribute? 
Nếu khai báo nó trong hàm __init__ (với self) thì hệ thống sẽ gặp rắc rối gì ở Chức năng số 5?

Trả lời:
- Bản chất nghiệp vụ: Tỷ giá quy đổi điểm thưởng (point_value_vnd) là một chính sách 
  áp dụng chung cho TOÀN BỘ hệ thống cửa hàng Rikkei Coffee tại một thời điểm, chứ 
  không phải là tài sản riêng của từng khách hàng. Do đó, nó phải thuộc về Lớp 
  (Class Attribute) để tất cả đối tượng đều nhìn vào một giá trị duy nhất.
- Rắc rối nếu đưa vào __init__ (Instance Attribute): 
  + Khi Ban giám đốc muốn cập nhật tỷ giá mới ở Chức năng 5, chương trình sẽ không 
    thể cập nhật đồng loạt được. Thay đổi tỷ giá của một thẻ này sẽ không làm thay 
    đổi tỷ giá của các thẻ khác đang có trong danh sách.
  + Hệ thống sẽ phải dùng vòng lặp duyệt qua từng thẻ trong database để sửa đổi thủ 
    công, gây lãng phí bộ nhớ và hiệu năng, đồng thời dễ dẫn đến sai sót dữ liệu 
    giữa các khách hàng cũ và mới.


2: Tại sao is_valid_card_id lại nên dùng @staticmethod? Có bắt buộc phải khởi tạo (tạo object)
một thẻ rồi mới kiểm tra định dạng mã thẻ được không?

Trả lời:
- Tại sao dùng @staticmethod: Hàm is_valid_card_id chỉ làm nhiệm vụ thuần túy là 
  kiểm tra tính hợp lệ của một chuỗi ký tự (String) dựa trên các quy tắc định dạng 
  cố định (độ dài = 4, bắt đầu bằng 'RC', đuôi là số). Hàm này hoàn toàn không đọc 
  hay ghi dữ liệu gì từ các thuộc tính của đối tượng (self) hay của lớp (cls).
- Có bắt buộc phải tạo Object trước không: KHÔNG. Việc dùng @staticmethod cho phép 
  chúng ta gọi hàm kiểm tra trực tiếp thông qua tên Lớp (MemberCard.is_valid_card_id()). 
- Lợi ích kiến trúc: Điều này giúp hệ thống "chặn lỗi từ vòng gửi xe". Chúng ta có 
  thể xác thực mã thẻ người dùng nhập vào ngay lập tức trước khi quyết định cấp 
  phát bộ nhớ để khởi tạo một Object mới, giúp code xử lý menu sạch sẽ và tối ưu hơn.


3: Tính Đóng gói (Encapsulation) thông qua Name Mangling (__points) đã giải 
quyết bài toán bảo mật nào của cửa hàng?

Trả lời:
- Name Mangling (thêm 2 dấu gạch dưới `__points`) giúp ẩn đi thuộc tính điểm số, 
  không cho phép các hàm bên ngoài hoặc các đoạn code ở Menu can thiệp và thay đổi 
  trực tiếp theo kiểu gian lận như: `card.__points = 9999`.
- Bài toán bảo mật được giải quyết:
  + Chống gian lận điểm số: Điểm số của khách hàng gắn liền với quyền lợi tài chính 
    (giảm giá tiền mặt). Việc đóng gói bắt buộc điểm số CHỈ ĐƯỢC PHÉP thay đổi thông 
    qua các cổng kiểm soát nghiêm ngặt là hàm `earn_points()` (khi có hóa đơn mua hàng 
    hợp lệ) và hàm `redeem_points()` (khi có đủ điểm và đúng mã thẻ).
  + Kiểm soát tính toàn vẹn dữ liệu: Đảm bảo điểm số không bao giờ bị sửa thành số 
    âm hoặc tự ý tăng vô căn cứ, giúp bảo vệ doanh thu và tính minh bạch cho cửa hàng.
"""

class MemberCard:
    point_value_vnd = 1000

    def __init__(self, card_id, name):
        self.card_id = card_id
        self.name = name
        self.__points = 0
        self.__tier = "Standard"
    
    @property
    def points(self):
        return self.__points
    @property
    def tier(self):
        return self.__tier
    
    @staticmethod
    def is_valid_card_id(card_id):
        if len(card_id) != 4:
            return False
        if card_id[:2] != "RC":
            return False
        if not card_id[2:].isdigit():
            return False
        return True
    @staticmethod 
    def verify_interger(prompt: str) -> int:
        while True:
            try:
                input_num = input(prompt).strip()
                if not input_num:
                    raise ValueError("Chưa nhập số. Vui lòng nhập lại!")
                num = int(input_num)
                if num <= 0 or not num:
                    raise ValueError("Định dạng số không hợp lệ hoặc chưa nhập!")
                return num
            except ValueError as e:
                if "invalid literal" in str(e):
                    print("Vui lòng nhập số nguyên!")
                else:
                    print(f"{e}")
        
    def earn_points(self, bill_amount):
        point = bill_amount // 10000
        self.__points += point
        if self.__points >= 100:
            self.__tier = "VIP"
        return point       

    def redeem_points(self, points_to_use):
        if points_to_use > self.__points:
            print("Không thể đổi điểm!\nSố điểm muốn sử dụng vượt quá số điểm hiện có.")
            print(f"Điểm hiện tại của khách: {self.__points}")
            print(f"Điểm cũ được giữ nguyên:\nSố điểm sau giao dịch: {self.__points}")
            return False
        
        self.__points -= points_to_use

        if self.__points >= 100:
            self.__tier = "VIP"
        else:
            self.__tier = "Standard"

        discount =  points_to_use * self.point_value_vnd

        print(f"Đã trừ {points_to_use} điểm. \nKhách hàng được giảm giá {discount:,} vào hóa đơn!")
        print(f"Số điểm còn lại: {self.__points}")
        return True
    @classmethod
    def update_exchange_rate(cls):
        print("---  CẬP NHẬT TỈ GIÁ QUY ĐỔI ĐIỂM ---")
        print(f"Tỷ giá hiện tại: 1 điểm = {cls.point_value_vnd:,} VNĐ")

        amount = cls.verify_interger("Nhập tỷ giá mới cho 1 điểm: ")
        cls.point_value_vnd = amount

        print(f"Cập nhật tỷ giá thành công!\nTỷ giá mới: 1 điểm = {cls.point_value_vnd:,} VNĐ")

def show_cards_database(cards_database):
    print("-- XEM DANH SÁCH THẺ THÀNH VIÊN --\n")
    if not cards_database:
        print("Chưa có thẻ thành viên nào trong danh sách!\n")
        return
    else:
        for index, card in enumerate(cards_database, start=1):
            print(f"{index}. Mã: {card.card_id:<4} | Tên: {card.name:<15} | Điểm: {card.points:<5} | Hạng: {card.tier}")
        print()


def add_member_card(cards_database : list[MemberCard]):
    print("--- ĐĂNG KÝ THẺ THÀNH VIÊN MỚI ---")
    while True:
        try:
            new_card_id = input("Nhập mã thẻ: ").strip()
            if not MemberCard.is_valid_card_id(new_card_id):
                raise ValueError("Định dạng mã thẻ không hợp lệ!")
            for card in cards_database:
                if new_card_id == card.card_id:
                    raise ValueError("Mã thẻ đã tồn tại trong hệ thống!\nVui lòng kiểm tra lại.")
            break
        except ValueError as e:
            print(f"{e}")
            continue 
    new_card_name = input("Nhập tên khách hàng: ").strip().title()

    new_card = MemberCard(new_card_id, new_card_name)

    cards_database.append(new_card)

    print(f"""
Đăng ký thẻ thành viên thành công!
Mã thẻ: {new_card_id}
Tên khách hàng: {new_card_name}
Điểm ban đầu: {new_card.points}
Hạng thẻ: {new_card.tier}
""")


def buy_products(cards_database: list[MemberCard]):
    while True:
        try:
            buy_card_id = input("Nhập mã thẻ: ").strip()
            if not MemberCard.is_valid_card_id(buy_card_id):
                raise ValueError("Định dạng mã thẻ không hợp lệ!")
            break
        except ValueError as e:
            print(f"{e}")
            continue
    for card in cards_database:
        if buy_card_id == card.card_id:
            total_bill = card.verify_interger("Nhập tổng tiền hóa đơn: ")

            point = card.earn_points(total_bill)

            print(f"""
Khách hàng: {card.card_id}
Hóa đơn: {total_bill:<,} VNĐ
Số điểm được tích: {point}
Tổng điểm hiện tại: {card.points}
""")
            if card.points >= 100:
                print("Chúc mừng! Khách hàng đã được nâng hạng lên VIP.")
            print(f"Hạng thẻ hiện tại: {card.tier}\n")
            break
    else:
        print("Không tồn tại mã thẻ!")
        return


def redeem_discount(cards_database: list[MemberCard]):
    print("--- KHÁCH DÙNG ĐIỂM - ĐỔI ƯU ĐÃI ---")
    while True:
        try:
            redeem_id = input("Nhập mã thẻ: ").strip()
            if not MemberCard.is_valid_card_id(redeem_id):
                raise ValueError("Định dạng mã thẻ không hợp lệ!")
            break
        except ValueError as e:
            print(f"{e}")
            continue
    for card in cards_database:
        if redeem_id == card.card_id:
            redeem_point = card.verify_interger("Nhập số điểm muốn sử dụng: ")
            success = card.redeem_points(redeem_point)
            if success:
                print(f"Hạng thẻ hiện tại: {card.tier}")
            break
    else:
        print("Không tồn tại mã thẻ!")
        return
    

def main():
    cards_database = []
    # cards_database = [
    #     MemberCard("RC01", "Nguyen Van A"),
    #     MemberCard("RC02", "Tran Thi B")
    # ]
    while True:
        print("===== HỆ THỐNG THẺ THÀNH VIÊN RIKKEI COFFEE =====\n"
            "1. Xem danh sách thẻ thành viên\n"
            "2. Đăng ký thẻ mới\n"
            "3. Khách mua hàng (Tích điểm)\n"
            "4. Khách dùng điểm (Đổi ưu đãi)\n"
            "5. Cập nhật tỷ giá quy đổi điểm (Hệ thống)\n"
            "6. Thoát chương trình\n"
            "======================================================")
        choice = input("Chọn chức năng (1-5): ").strip()

        match choice:
            case "1":
                show_cards_database(cards_database)
                pass
            case "2":
                add_member_card(cards_database)
            case "3":
                buy_products(cards_database)
            case "4":
                redeem_discount(cards_database)
            case "5":
                MemberCard.update_exchange_rate()
            case "6":
                print("Cảm ơn bạn đã sử dụng hệ thống thẻ thành viên Rikkei Coffee!")
                break
            case _:
                print("Lựa chọn không hợp lệ. Chọn lại!")
                continue

if __name__ == "__main__":
    main()