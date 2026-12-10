# Bộ Dữ Liệu Lõi Kiến Trúc & Trình Chiếu 3D — Nhà Ở Gia Đình 80 Nguyễn Chí Thanh, Quảng Ngãi

- **Trang trình chiếu trực tuyến cho Chủ đầu tư (Tối ưu điện thoại & người lớn tuổi):**  
  👉 **[https://hominhtri135.github.io/nha-pho-80-nct/](https://hominhtri135.github.io/nha-pho-80-nct/)** *(mở xem trực tiếp trên điện thoại / máy tính bảng / PC, hoặc xem bản ngoại tuyến tại [`phuong-an-1/PA1_TRINH_CHIEU_CHU_NHA.html`](phuong-an-1/PA1_TRINH_CHIEU_CHU_NHA.html))*
- **Chủ đầu tư:** Ông Hồ Kỳ Nhân
- **Địa điểm xây dựng:** 80 Nguyễn Chí Thanh, P. Nghĩa Lộ, Tỉnh Quảng Ngãi (`15.123530, 108.778218`)
- **Hồ sơ nguồn:** [`122026.HSTK CO SO -  PHUONG AN - 80 NCT.pdf`](122026.HSTK%20CO%20SO%20-%20%20PHUONG%20AN%20-%2080%20NCT.pdf) (6 trang A3 — ARCHIDO DESIGN, mã `KT: 05/16`, `12/2026`)

Bộ thư mục này tách bạch **2 phương án mặt bằng cơ sở** thành hai gói dữ liệu chuẩn hóa độc lập (`phuong-an-1/` và `phuong-an-2/`) nhưng dùng chung một chuẩn ánh sáng, vật liệu và quy chuẩn hình học, kèm **trọn bộ `21/21` phối cảnh minh họa Phương án 1** (đã kiểm định QA 8 điểm) và trang trình chiếu di động `docs/`:
1. Giúp **Chủ nhà** dễ dàng xem, phóng to và hình dung không gian thật từng tầng (kể cả trên điện thoại cho người lớn tuổi) và so sánh công bằng giữa 2 phương án.
2. Cung cấp đầy đủ tọa độ `3D (mm)`, danh sách vật thể cố định, bản đồ góc máy hiệu chuẩn, và chuỗi prompt theo cây phụ thuộc DAG (`>= 5` góc/tầng) để một **AI Image-Generation Agent** dựng ảnh đồng nhất tuyệt đối giữa mọi góc nhìn.

---

## 1. Hướng Dẫn Xem Trên Điện Thoại & Cho Chủ Nhà Lớn Tuổi

Mở **[https://hominhtri135.github.io/nha-pho-80-nct/](https://hominhtri135.github.io/nha-pho-80-nct/)**:
- **Chỉnh cỡ chữ to/nhỏ:** Thanh công cụ ghim sẵn bộ nút **`Cỡ chữ: A- | A | A+`** (`16px` / `19px` / `23px`, tự động lưu theo thiết bị). Mọi nút bấm đều tối thiểu `48×48px`, độ tương phản cao.
- **Phóng to từng góc ảnh & bản vẽ (`100%` – `500%` độ phân giải gốc):** Chạm vào bất kỳ phối cảnh, ảnh hiện trạng, hoặc bản vẽ mặt bằng CAD nào để mở khung xem lớn, sau đó **chụm/tách 2 ngón tay**, **chạm 2 lần** (`100% ↔ 225%`), **kéo ngón tay để di chuyển**, hoặc bấm các nút **`+ Phóng to` / `− Thu nhỏ` / `100%`**. Ảnh tự tái kết xuất trực tiếp ở độ phân giải gốc (`3200px` thẻ chú thích & `5220×1660` bản đồ CAD) nên chữ và số luôn sắc nét khi zoom. Vuốt trái/phải khi ở `100%` để chuyển góc kế tiếp.
- **Chuyển chế độ `Có chú thích` ↔ `Ảnh gốc sạch`:** Xem thẻ trình chiếu kèm mini-map định vị + thuyết minh tiếng Việt, hoặc xem ảnh 3D gốc không chữ.
- **So sánh Hiện trạng vs Hoàn thiện:** Chuyển giữa **`Song song`** và **`Thanh kéo so sánh`** để đối chiếu ảnh đường phố `03/2025` với mặt tiền hoàn thiện `PA1-S01` (đã tôn nền bằng nhà màu đỏ).
- **Sơ đồ mặt bằng camera CAD 3 tầng:** Chạm vào bản vẽ `Tầng Trệt`, `Lầu 1`, `Tầng Mái` để phóng to đọc kích thước `mm`, hoặc bấm trực tiếp mã góc (`S01`–`S19`, `B01`, `B02`) để nhảy tới phối cảnh tương ứng.

---

## 2. Cấu trúc Thư mục

```text
nha-pho-80-nct/
├── README.md                                # Hướng dẫn tổng quan, link trình chiếu & quy chuẩn dữ liệu
├── .gitignore                               # Bỏ qua file tạm Python/OS (__pycache__, *.pyc, *.tmp, *.log)
├── 122026.HSTK CO SO -  PHUONG AN - 80 NCT.pdf  # Hồ sơ thiết kế cơ sở gốc (6 trang A3)
├── SO_SANH_2_PHUONG_AN.md                   # Bảng so sánh dễ hiểu PA1 vs PA2 cho Chủ nhà
├── DATA_ARCHITECTURE_ADR.md                 # Kiến trúc dữ liệu lõi, 5 cấp nguồn gốc & quy chuẩn toán học
├── validate_data.py                         # Script kiểm định toán học tự động (Python 3 chuẩn)
├── docs/                                    # Gói web tĩnh nhẹ cho GitHub Pages (WebP tối ưu di động)
│   ├── .nojekyll
│   ├── index.html                           # Lookbook di động tương tác đầy đủ 21/21 góc PA1
│   └── assets/
│       ├── raw/*.webp                       # 21 ảnh phối cảnh gốc nén WebP (quality=90)
│       ├── annotated/*.webp                 # 21 thẻ trình chiếu Ultra-HD 3200px nén WebP (quality=97)
│       ├── maps/camera_map_*.webp           # 3 bản đồ vị trí camera CAD gốc 5220×1660 (WebP lossless)
│       └── site_{streetview,satellite}_80nct.jpg
├── phuong-an-1/                             # Dữ liệu & bộ ảnh đầy đủ Phương án 1 (nhà 15,0m — Gian Thờ Lầu 1)
│   ├── PA1_TRINH_CHIEU_CHU_NHA.html         # Trình chiếu ngoại tuyến dùng ảnh PNG full-res
│   ├── 00_TONG_QUAN_CHO_CHU_NHA.md          # Diễn giải tiếng Việt 3 phần (Cố định CAD / Tùy chỉnh / Thiếu sót)
│   ├── 01_master_geometry.json              # Hình học 3D mm SSOT (ranh xéo, trục, tường kín biên, cửa, thang)
│   ├── 02_furniture_and_fixtures.json       # Danh mục tài sản cố định ID + bbox 3D + frozen_visual_descriptor
│   ├── 03_visual_canon_materials.json       # Chuẩn ánh sáng & vật liệu chung (trùng SHA-256 với PA2)
│   ├── 04_floors/{tret,lau_1,tang_mai}.json # Mặt đứng 4 vách theo chiều kim đồng hồ, tầm nhìn, liên kết tầng
│   ├── 05_camera_shots.json                 # Danh sách góc chụp DAG (>=5 góc/tầng), L/C/R & prompt_en
│   ├── 06_cad_notes_and_gaps.md             # Ghi chú CAD chi tiết, sai số làm tròn & điểm thiếu trong PDF
│   ├── 07_site_context_real_world.json      # Ngữ cảnh thực địa theo trục CAD & lệnh san nền bằng nhà đỏ
│   ├── references/
│   │   ├── plan_{tret,lau_1,tang_mai}.png         # Mặt bằng CAD sạch 400 DPI (5220x1660 px)
│   │   ├── camera_map_{tret,lau_1,tang_mai}.png   # Bản đồ vị trí & nón góc nhìn camera hiệu chuẩn trên CAD
│   │   ├── site_satellite_80nct.jpg               # Ảnh vệ tinh Google thực tế
│   │   └── site_streetview_80nct.jpg              # Ảnh đường phố Nguyễn Chí Thanh (03/2025)
│   └── renders/
│       ├── DANH_MUC_ANH_PA1.md              # Bảng danh mục 21 góc ảnh PA1 (liên kết raw & annotated)
│       ├── qa_audit_report.json             # Báo cáo kiểm toán QA 21/21 góc (COMPLETED_21_OF_21)
│       ├── raw/*.png                        # 21 ảnh phối cảnh 3D gốc (1248x832 PNG)
│       └── annotated/*.png                  # 21 thẻ trình chiếu phòng thu Ultra-HD có chú thích & mini-map (3200px)
└── phuong-an-2/                             # Dữ liệu chuẩn cho Phương án 2 (nhà 14,0m — Tủ thờ Trệt, PN Lầu 1 rộng)
    └── (cùng cấu trúc 18 file như phuong-an-1/)
```

---

## 3. Tài Liệu Kiến Trúc Dành Cho Chủ Nhà

1. **Xem trực tiếp bộ ảnh hoàn thiện PA1:** Mở [`https://hominhtri135.github.io/nha-pho-80-nct/`](https://hominhtri135.github.io/nha-pho-80-nct/) hoặc đọc [`phuong-an-1/renders/DANH_MUC_ANH_PA1.md`](phuong-an-1/renders/DANH_MUC_ANH_PA1.md).
2. **So sánh 2 phương án:** Xem [`SO_SANH_2_PHUONG_AN.md`](SO_SANH_2_PHUONG_AN.md) để đối chiếu nhanh từng tầng, điểm mạnh/đánh đổi thực tế giữa PA1 và PA2.
3. **Đọc chi tiết từng phương án:** [`phuong-an-1/00_TONG_QUAN_CHO_CHU_NHA.md`](phuong-an-1/00_TONG_QUAN_CHO_CHU_NHA.md) và [`phuong-an-2/00_TONG_QUAN_CHO_CHU_NHA.md`](phuong-an-2/00_TONG_QUAN_CHO_CHU_NHA.md). Mỗi tài liệu tách rõ:
   - **Phần 1:** Kích thước và bố cục cố định theo bản vẽ kiến trúc CAD.
   - **Phần 2:** Những phần giả định dựng phối cảnh (chiều cao trần, màu gạch, gỗ) mà gia đình hoàn toàn có thể thay đổi theo sở thích.
   - **Phần 3:** Các hạng mục hồ sơ cơ sở chưa vẽ chi tiết (mặt đứng, mặt cắt, kết cấu, điện nước).

---

## 4. Hướng Dẫn Cho AI Image-Generation Agent

Để dựng đủ bộ ảnh đồng nhất không gian cho từng phương án (`phuong-an-1/` hoặc `phuong-an-2/`):

1. **Đọc cấu hình gốc:** Nạp `03_visual_canon_materials.json` (khóa ánh sáng `09:45 AM`, `5200K/3000K`, ống kính `>= 24mm` tỷ lệ `3:2`, vật liệu chuẩn, và 5 luật chống ảo giác) cùng `07_site_context_real_world.json` (khóa nhà hàng xóm Trục A/B, cảnh đồng ruộng sau nhà, và lệnh san đất cao bằng nhà màu đỏ).
2. **Chạy đúng thứ tự `generation_order` trong `05_camera_shots.json`:**
   - **Lượt 0 (`dag_depth == 0`, `ANCHOR_WIDE`):** Dùng ảnh tham chiếu bản đồ `references/camera_map_<floor>.png` (kèm `site_streetview_80nct.jpg` và `site_satellite_80nct.jpg` khi `shot_scope` là `EXTERIOR`, `YARD_SEMI_OUTDOOR`, hoặc `ROOF_OBLIQUE`) + nguyên văn `prompt_en` và `must_not_appear`.
   - **Lượt 1 & 2 (`dag_depth == 1`, `2`):** Ngoài `camera_map_<floor>.png` (và ảnh thực địa nếu góc ngoài nhà), **bắt buộc truyền thêm ảnh vừa sinh của `anchor_shot_id` / `depends_on_shots`** để khóa màu sắc, kiểu dáng đồ đạc, bậc cầu thang, và không bị lật trái/phải khi đảo chiều góc nhìn.
3. **Đối chiếu hậu kiểm:** Đảm bảo mọi vật thể xuất hiện đúng cột `left_frame` / `center_frame` / `right_frame`, tường Trục A & Trục B tuyệt đối kín đặc không trổ cửa sổ, và toàn bộ sân trước/sau phẳng ngang cốt nhà màu đỏ bên cạnh.

---

## 5. Chạy Kiểm Định Tự Động (`validate_data.py`)

Kiểm tra toàn bộ cả hai phương án và đối chiếu chéo (`SHA-256`, tọa độ 3D, góc nhìn cross-product, dò tia khuất 3D, thông tầng, tường biên kín, và sai số bản đồ pixel):

```bash
python3 -B validate_data.py
```

Hoặc kiểm tra riêng từng phương án trong quá trình chỉnh sửa:

```bash
python3 -B validate_data.py --option phuong-an-1
python3 -B validate_data.py --option phuong-an-2
```

Khi toàn bộ dữ liệu hợp lệ, script trả về mã thoát `0` cùng thông báo `PASSED: 0 errors, 0 warning(s).`.
