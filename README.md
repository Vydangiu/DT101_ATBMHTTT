# DT101 – Pseudonymization by Design cho hệ thống báo cáo sự cố

Đồ án cuối kỳ môn **An toàn bảo mật hệ thống thông tin** (ATBMHTTT) – CNPM2.

**Sinh viên thực hiện:** Ngô Thảo Vy

**Repository:** https://github.com/Vydangiu/DT101_ATBMHTTT

## 1. Giới thiệu

Đề tài nghiên cứu cơ chế giả danh hóa dữ liệu trong hệ thống báo cáo sự cố (Incident Reporting System – IRS), dựa trên định hướng bảo vệ quyền riêng tư từ bài báo *Learning from safety science: designing incident reporting systems in cybersecurity* (2025).

Mục tiêu là giảm khả năng liên kết thông tin định danh, kiểm soát việc khôi phục mã định danh và duy trì giá trị phân tích nghiệp vụ. Đồ án thực hiện thực nghiệm ngoại tuyến bằng Python trên tập dữ liệu công khai khác với bài báo gốc; không xây dựng website hay ứng dụng.

## 2. Bộ dữ liệu

- Nguồn: [Incident Management Process Enriched Event Log – UCI Machine Learning Repository](https://doi.org/10.24432/C57S4H).
- Tệp: `incident_event_log.csv`.
- Dữ liệu ban đầu: 141.712 bản ghi cập nhật, 24.918 sự cố riêng biệt.
- Sau tiền xử lý: 24.203 sự cố, 11 thuộc tính; không còn dữ liệu thiếu hoặc mã sự cố trùng lặp theo kết quả kiểm tra.

Tải dữ liệu từ nguồn UCI và đặt tệp vào `data/incident_event_log.csv`. Dữ liệu gốc, các bảng định danh và tệp phát sinh nhạy cảm không được đưa lên GitHub Public.

## 3. Phương pháp thực nghiệm

| Phương pháp | Mô tả |
|---|---|
| M0 – Baseline | Dữ liệu đối chứng chưa giả danh hóa |
| M1 – Fixed Token | Mỗi mã người dùng được thay bằng một token cố định |
| M2 – Incident Token | Sinh token độc lập theo từng sự cố và trường mã người dùng |
| M3 – Proposed | Token ngẫu nhiên theo sự cố; thay mã sự cố; khái quát thời gian theo tháng; ẩn địa điểm; mã hóa Identity Vault bằng AES-256-GCM |

M3 tách kho ánh xạ định danh khỏi dữ liệu được bảo vệ. Kho ánh xạ hỗ trợ khôi phục mã người dùng thông qua kiểm tra vai trò mô phỏng và ghi nhật ký truy cập. Mã sự cố được thay thế nhưng không được lưu ánh xạ khôi phục.

## 4. Cấu trúc project

```text
DT101/
├── src/
│   ├── 01_data_analysis.py
│   ├── 02_preprocessing.py
│   ├── 03_pseudonymization.py
│   ├── 04_linkability_evaluation.py
│   ├── 05_recovery_evaluation.py
│   ├── 06_performance_evaluation.py
│   └── 07_utility_evaluation.py
├── data/                  # Dữ liệu tải về và đầu ra cục bộ
├── figures/               # Biểu đồ và sơ đồ minh họa
├── results/               # Các bảng kết quả tổng hợp đã kiểm tra
├── private/               # Khóa cục bộ; không đưa lên GitHub
├── requirements.txt
├── .gitignore
└── README.md
```

Các thư mục dữ liệu và khóa cục bộ được tạo hoặc bổ sung khi chạy; chúng không nhất thiết xuất hiện trong repository.

## 5. Cài đặt

Yêu cầu: Python 3 và Git. Các thư viện chính gồm pandas, numpy, cryptography và matplotlib.

### macOS / Linux

```bash
git clone https://github.com/Vydangiu/DT101_ATBMHTTT.git
cd DT101_ATBMHTTT
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p data
```

Tải `incident_event_log.csv` từ UCI, sau đó lưu vào thư mục `data/`.

## 6. Hướng dẫn thực thi

Chạy tại thư mục gốc của project khi môi trường ảo đã được kích hoạt:

```bash
python src/01_data_analysis.py
python src/02_preprocessing.py
python src/03_pseudonymization.py
python src/06_performance_evaluation.py
python src/04_linkability_evaluation.py
python src/05_recovery_evaluation.py
python src/07_utility_evaluation.py
```

Script 06 chạy lại quá trình giả danh hóa ba lần để đo hiệu năng, vì vậy thực hiện các bước đánh giá bảo mật và utility sau bước 06 để sử dụng cùng đầu ra cuối cùng. Không chạy lại bước 03 giữa các bước đánh giá nếu muốn giữ nguyên token, vault và khóa tương ứng.

Có thể thoát môi trường ảo bằng lệnh `deactivate`.

## 7. Kết quả thực nghiệm

| Phương pháp | Liên kết trực tiếp (%) | Rủi ro gián tiếp (1/k, %) | Thời gian TB (s) | Giá trị sử dụng nghiệp vụ (%) |
|---|---:|---:|---:|---:|
| M0 | 96,8392 | 99,5083 | 0,0822 | 100 |
| M1 | 96,8392 | 99,5083 | 0,1380 | 100 |
| M2 | 0 | 99,5083 | 0,1889 | 100 |
| M3 | 0 | 5,4497 | 0,3413 | 100 |

Kết quả nổi bật của M3:

- Tỷ lệ bản ghi duy nhất: 2,3964%, so với 99,0869% của M0–M2.
- Khôi phục hợp lệ: 48.406/48.406 (100%).
- Khôi phục trái quyền: 0/72.609 (0%) trong mô phỏng.
- Bảo toàn 100% giá trị sử dụng nghiệp vụ chính; utility tổng thể đạt 75%.
- Dung lượng đầu ra, gồm kho ánh xạ và khóa, khoảng 8,5055 MiB.
- Các kiểm thử dùng khóa sai, sửa đổi bản mã và token không hợp lệ đều vượt qua.

Các chỉ số phản ánh kết quả trên dữ liệu và môi trường thực nghiệm đã chọn, không phải bảo đảm ẩn danh tuyệt đối hoặc xác thực phân quyền trong hệ thống sản xuất. Thời gian có thể khác khi chạy trên máy khác.

## 8. An toàn dữ liệu

Repository công khai chỉ chứa mã nguồn, cấu hình không nhạy cảm, biểu đồ và kết quả tổng hợp. Không công bố thư mục `private/`, khóa AES, Identity Vault, dữ liệu sự cố ở cấp bản ghi, token ánh xạ hoặc nhật ký truy cập chứa token. Các tệp này được sinh cục bộ khi chạy chương trình.

## 9. Tài liệu tham khảo

1. N. Ebert et al., *Learning from safety science: designing incident reporting systems in cybersecurity*, Journal of Cybersecurity, 2025. https://doi.org/10.1093/cybsec/tyaf019
2. C. Amaral, M. Fantinato, S. Peres, *Incident Management Process Enriched Event Log*, UCI Machine Learning Repository, 2018. https://doi.org/10.24432/C57S4H
3. NIST SP 800-38D, *Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC*. https://doi.org/10.6028/NIST.SP.800-38D
4. NIST SP 800-188, *De-Identifying Government Datasets: Techniques and Governance*. https://csrc.nist.gov/pubs/sp/800/188/final
