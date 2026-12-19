**STEAM MARKETING ANALYSIS - NHÓM 05**

**1. Giới thiệu đề tài**

Phân tích các yếu tố giá bán và đặc điểm sản phẩm ảnh hưởng đến mức độ hài lòng của người chơi trên nền tảng Steam.

**2. Nguồn dữ liệu**
## Dữ liệu dự án (Google Drive)
Do dung lượng dữ liệu lớn, file dữ liệu  được lưu tại đây:
[Tải original_dataset.csv trên Google Drive](https://drive.google.com/drive/folders/1GwZ0EzQkf0w1ZVqQdZBMWnU9wi7Ep074)
- Dataset 1: Dữ liệu game từ Kaggle, lấy mẫu 1.500 game.
- Dataset 2: Dữ liệu đánh giá người chơi từ Steam API.

**3. Cấu trúc project**

- data/raw: Dữ liệu gốc.
- data/processed: Dữ liệu đã xử lý và kết quả mô hình.
- 01_thu_thap.ipynb: Lấy mẫu và thu thập dữ liệu.
- 02_lam_sach_v01_12-12.ipynb: Làm sạch dữ liệu.
- 03_eda_truc_quan_v01_13-12.ipynb: Phân tích và trực quan hóa.
- 04_mo_hinh.ipynb: Hồi quy, phân lớp và phân cụm.
- utils.py: Các hàm hỗ trợ.
- requirements.txt: Danh sách thư viện.
- README.md: Hướng dẫn sử dụng.

**4. Yêu cầu môi trường**

- Python 3.14.7.
- PyCharm có hỗ trợ Jupyter Notebook.

Cài đặt thư viện:

python -m pip install -r requirements.txt

**5. Hướng dẫn chạy project**

Mở project từ thư mục gốc Steam_Marketing_Analysis.

Restart & Run All lần lượt các Notebook 01, 02, 03 và 04.

Nếu sử dụng dữ liệu gốc đã cung cấp, có thể bắt đầu từ Notebook 02 mà không cần cào lại API Steam. Thu thập lại dữ liệu API có thể làm thay đổi kết quả do dữ liệu Steam được cập nhật theo thời gian.

**6. Kết quả đầu ra**

Dữ liệu đã xử lý và kết quả mô hình được lưu tại data/processed. Các bảng thống kê và biểu đồ được hiển thị trong notebook.
