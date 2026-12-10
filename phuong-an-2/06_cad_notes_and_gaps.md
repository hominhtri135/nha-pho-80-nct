# Nhật Ký Kiểm Tra Bản Vẽ CAD & Các Khoảng Trống Dữ Liệu — Phương Án 2 (PA2)

> **Hồ sơ nguồn:** `/home/chot-nhanh/Downloads/demo/122026.HSTK CO SO -  PHUONG AN - 80 NCT.pdf` (Trang 4, 5, 6 — *Phương Án Thiết Kế Cơ Sở 2*, 400–600 DPI visual & pixel inspection)  
> **Đơn vị thiết kế:** Công ty TNHH Thiết Kế và Xây Dựng ARCHIDO DESIGN (`KT: 05/16`, `12/2026`, `TỈ LỆ: 1/100`)  
> **Chủ đầu tư:** Ông Hồ Kỳ Nhân — **80 Nguyễn Chí Thanh, P. Nghĩa Lộ, Tỉnh Quảng Ngãi**  
> **Chủ trì TK / Kết cấu / MEP:** `KTS. Lê Công Hậu` / `KS. Trình Minh Phong` / `KS. Trương Quốc Việt`

---

## 1. Ghi chú kỹ thuật nguyên văn trên khung tên bản vẽ (PDF Trang 1 & 4)

**Khung ghi chú 1:**
- `1- KIỂM TRA KÍCH THƯỚC THỰC TẾ TẠI CÔNG TRÌNH TRƯỚC KHI THI CÔNG.`
- `2- KHI ĐỔ DẦM, SÀN, CỘT THAM KHẢO BẢN VẼ KẾT CẤU CÔNG TRÌNH.`
- `3- KHI XÂY, TÔ, ỐP GẠCH XEM KỸ BẢN VẼ`

**Khung ghi chú 2:**
- `- XỬ LÝ CHỐNG MỐI MỌT TẠI VỊ TRÍ KHU ĐẤT XÂY DỰNG.`
- `- TẠI VỊ TRÍ GẮN LAVABO BỔ SUNG ĐÀ LANH TÔ CAO 200mm, CHIỀU RỘNG THEO CHIỀU DÀY TƯỜNG.`
- `- TẠI VỊ TRÍ LẮP ĐẶT CỬA ĐI, CỬA SỔ: XÂY GẠCH THẺ 1 LỚP Ở 2 BÊN THÀNH CỬA.`
- `- ĐỐI VỚI TƯỜNG BAO NGOÀI NHÀ:`
  - `+ CHÂN TƯỜNG XÂY GẠCH THẺ.`
  - `+ CỨ MỖI 5 HÀNG GẠCH 4 LỖ, XÂY CHÈN 1 HÀNG GẠCH THẺ. (ĐỐI VỚI TƯỜNG 200)`
- `- COTE KIẾN TRÚC LÀ COTE HOÀN THIỆN.`
- `- COTE KẾT CẤU ÂM 50mm SO VỚI COTE KIẾN TRÚC.`
- `- ĐÓNG LƯỚI MẮT CÁO TẠI VỊ TRÍ TIẾP GIÁP LIÊN KẾT GIỮA TƯỜNG GẠCH, BÊ TÔNG VÀ CÁC ỐNG ĐI ÂM TƯỜNG (ỐNG ĐIỆN, ỐNG NƯỚC, ỐNG MÁY LẠNH...).`

---

## 2. Hệ trục tọa độ, quy tắc neo tường & kiểm tra cộng chuỗi kích thước CAD

- **Gốc tọa độ 3D (`(0, 0, 0)`):** Giao điểm `Trục 4 ∩ Trục A` tại cao độ chuẩn `±0.000 m`.
  - `+X`: Từ sau ra trước (`Trục 4 → Trục 1`: `0 → 4400 → 9400 → 14000 mm`, hướng thực tế ~`77.5°` Đông-Đông Bắc ra đường Nguyễn Chí Thanh). Cho phép `X < 0` cho khu `Sân Sau`, `Giặt Sấy` và `WC 1` nằm sau trục 4.
  - `+Y`: `Trục A → Trục B` (`0 → 5050 mm`, hướng thực tế Nam → Bắc).
  - `+Z`: Hướng thẳng đứng lên trên.
- **Quy tắc neo tường (`wall_anchor_mode`):**
  - Tường bao 200 mm trên `Trục A` (`Y ∈ [0, 200]`), `Trục B` (`Y ∈ [4850, 5050]`), `Trục 4` (`X ∈ [0, 200]`) và `Trục 1` (`X ∈ [13800, 14000]`) neo **`OUTER_FACE` nằm gọn bên trong ranh trục/ranh đất** → bề rộng thông thủy trong nhà = `4850 - 200 = 4650 mm`.
  - Cột `200×200 mm` trên trục giữa `3` (`X=4400`) và `2` (`X=9400`) neo `CENTERLINE_FOR_COLUMNS`; tường ngăn phòng ngủ 1–2 ở `Trục 3` chạy sát mép đông cột (`X ∈ [4400, 4500]`, dày `100 mm`), tường ngăn `Phòng Ngủ 3` ở `Trục 2` chạy tại `X ∈ [9300, 9400]`.
- **Sai số làm tròn trên chuỗi dim CAD (đối chiếu trực tiếp từ bản vẽ):**
  1. Chuỗi trên (`Trục B` — Trệt): `3000 + 14000 + 11330 = 28330 mm` (khớp 100%); khối nhà `4400 + 5000 + 4600 = 14000 mm` (khớp 100%); sân trước `4130 + 3550 + 3650 = 11330 mm` (khớp 100%). Lầu 1/Mái: `1200 + 3040 + 6090 + 1000 = 11330 mm` (khớp 100%).
  2. Chuỗi dưới (`Trục A` — Trệt hàng 1): `3453 + 14000 + 4130 + 3550 + 3650 + 1250 + 74 = 30107 mm` (khớp 100%).
  3. **Sai lệch hàng 2 (`Trục A` — Trệt):** Bản vẽ in `3454` (lệch `+1 mm` so với `3453`) và `71` (lệch `-3 mm` so với `74`); tổng `3454 + 14000 + 12580 + 71 = 30105 mm` (nhỏ hơn `30107` in ở hàng 3 đúng **2 mm**).
  4. **Sai lệch Lầu 1 / Tầng Mái phía trước:** Hàng 1 in `1200 + 4847 + 4283 + 2321 = 12651 mm` (khớp `12651` ở hàng 2, nhỏ hơn Trệt `12654` đúng **3 mm**); độ xéo mặt tiền `2321 - 1000 = 1321 mm` (tương ứng góc xéo ~`14.69°` của mặt đường).
  5. **Cạnh hậu vát xéo:** Tọa độ hai góc `(-3453, 0)` và `(-3000, 5050)` cho chiều dài Euclid `sqrt(453² + 5050²) = 5070.3 mm`, trong khi CAD in làm tròn **`5080 mm`** (lệch `+9.7 mm`).

---

## 3. Các chi tiết kiến trúc đặc thù của PA2 đã kiểm chứng qua tile 600 DPI

1. **Cụm `X < 0` phía sau `Trục 4`:**
   - **Trệt:** Toàn bộ `WC 1` (`X ∈ [-3453, 0], Y ∈ [100, 1500]`) chia 3 khoang (khoang `lavabo` hở chính giữa tại `X ∈ [-2100, -1100]`, 2 buồng kín bên tây cho bồn cầu và bên đông cho vòi `sen` với cửa mở `700 mm` quay vào trong) cùng máy `GIẶT SẤY` ở góc tây nam `Sân Sau` (`X ≈ -3120..-2450, Y ≈ 1720..2400`). Tường nam `WC 1` dày `100 mm` chạy dọc `Trục A` vẫn là tường kín đặc không cửa sổ.
   - **Lầu 1:** Phía sau `Trục 4` gồm 3 phần rõ rệt: mái bê tông `MÁI WC 1` (`Y = 0..1600`), mái che chéo hình chữ L `mái che` (che suốt dải dọc sát cửa sổ `PN 2` và che phủ phía trên `Giặt Sấy`), và ô trống `thông tầng` góc tây bắc (`X ≈ -3160..-1100, Y = 2600..4850`) thông sáng trực tiếp xuống bồn cây `Sân Sau`.
2. **Góc tường bo cong của `Phòng Ngủ 1` & hành lang `1100 mm`:** Vách bắc `PN 1` (`Y = 3650..3750`) nối tiếp cung bo tròn bán kính tâm `(4150, 3400)` (`R_trong = 250 mm`, `R_ngoài = 350 mm`) chuyển tiếp mượt sang vách đông (`X = 4400..4500`), được mô hình hóa bằng polyline nhiều đoạn trong `01_master_geometry.json`.
3. **Cầu thang chữ U (21 bậc) & `KHO` gầm thang:** Khởi đầu 2 bậc hướng Bắc ở đông nam (`X = 8400..9300`), 2 bậc chéo góc, 12 bậc thẳng hướng Tây (`X = 8400..5400`), 2 bậc chéo góc và 2 bậc hướng Nam xuống hành lang Lầu 1; phòng `KHO` (`X = 6000..7450, Y = 4050..4850`) nằm dưới dải bậc phía Bắc với chiều cao trần dốc `sloped_soffit_range_z_mm = [1650, 2900]` và cửa rộng `700 mm` mở vào trong (`lintel_rel = 1950 mm`).
4. **Hốc âm tường `WC 2` & hộp kỹ thuật SW:** `WC 2` Lầu 1 khoét mỏng `100 mm` vào tường `Trục A` tại `X ∈ [4900, 5650]` (`Y ∈ [0, 100]`) để đặt gọn bồn cầu (vẫn giữ `is_blind_party_wall = true`, `allow_openings = false`), đồng thời chừa hộp kỹ thuật góc tây nam `X ∈ [4500, 4750], Y ∈ [200, 610]`.
5. **Chênh lệch ô `thông tầng` Lầu 1 với mái kính `Tầng Mái`:**
   - Ô `thông tầng` giữa hai vế thang trên `Lầu 1` dài `X ∈ [5400, 8400], Y ∈ [3450, 3950]`. Trên `Tầng Mái`, lỗ mở mái thực tế (nét đứt X bên trong) là `X ∈ [6150, 7650], Y ∈ [3450, 3950]` được che phủ bởi mái kính lam nhô viền `X ∈ [5742, 8058], Y ∈ [3047, 4350]`.
   - Ô `thông tầng` Nam trên `Lầu 1` (`X ∈ [8300, 9300], Y ∈ [200, 2150]`) trùng khít lỗ mở mái phía Nam và được mái kính lam nhô viền `X ∈ [7896, 9712], Y ∈ [220, 2561]` che phủ hoàn toàn.
6. **Nét gạch đứt chéo trên `Sân Trước`:** Đường gạch đứt chạy xéo từ cột `FY1-B` (`X ≈ 18130`) cắt ngang `Sân Trước` ứng với phạm vi hệ lam/mái che khu vực đỗ xe và `bàn trà có mái che` bên dưới; được giữ đúng vị trí thiết bị và cột cổng tại `X = 18130, 21680, 25230`.

---

## 4. Đối chiếu bối cảnh thực tế & khoảng trống dữ liệu (`items_explicitly_not_in_pdf`)

- **Thiếu sót cote `Tầng Mái` trên PA2:** Khác với PA1 Trang 3 có ghi rõ `+7.800`, Trang 6 PA2 **không ghi con số cao độ Tầng Mái**. Do đó mọi dữ liệu Z của `Tầng Mái` PA2 trong `01_master_geometry.json` đều gắn nhãn **`VISUAL_CANON_LOCK`** (tuyệt đối không gắn `CAD_FACT`).
- **Đối chiếu ảnh thực tế Street View & Satellite (`site_streetview_80nct.jpg`, `site_satellite_80nct.jpg`):**
  - Định hướng la bàn thực tế (`SITE_PHOTO_FACT`, GPS `15.123530, 108.778218`): `+X` hướng ~`77.5°` (ENE) ra đường Nguyễn Chí Thanh; `Trục A` là phía **Nam** (nhà hàng xóm **màu đỏ 2 tầng** + giàn hoa giấy); `Trục B` là phía **Bắc** (nhà hàng xóm **màu xanh lục nhạt 2 tầng** + cổng trượt lỗ thoáng & giàn dây leo); phía sau (`-X` WSW) là vườn cây ăn trái/chuối/dừa và cánh đồng lúa thoáng đãng.
  - **Yêu cầu san nền (`USER_SITE_REQUIREMENT`):** Hiện trạng lô đất ngoài thực tế thấp hơn mặt đường và dốc xuống sau lề. Chủ nhà yêu cầu **đổ đất nâng toàn bộ sân trước/nền bằng cốt nhà màu đỏ bên cạnh**, vì vậy toàn bộ phối cảnh ngoại thất khóa directive `BACKFILL_TO_RED_HOUSE_GRADE`.
  - **Vị trí cây xanh sân trước (`cây đào`):** Ảnh Street View có 1 cây đào lớn ở khoảng giữa lệch Nam mặt tiền; bản vẽ CAD bố trí cây xanh trong ô bồn vuông tại **góc Đông Bắc sát cổng (trục B)** để giữ thông thoáng làn đậu ô tô phía trục A.
- **Danh mục hạng mục KHÔNG có trong PDF (`items_explicitly_not_in_pdf`):**
  1. Không có ký hiệu hướng Bắc (la bàn) trên 6 trang bản vẽ.
  2. Không có nhãn cote cao độ trên mặt bằng `Tầng Mái` PA2.
  3. Không có bản vẽ Mặt đứng trước / sau / bên.
  4. Không có bản vẽ Mặt cắt dọc / ngang công trình (chưa có chiều cao trần, chiều cao lan can mái, bệ cửa sổ).
  5. Không có bảng thống kê cửa (chiều cao bậu cửa `sill`, chiều cao lanh tô `lintel`, quy cách vật liệu khung cánh).
  6. Không có bản vẽ Kết cấu (móng, cọc/băng, dầm, sàn, cột) và bản vẽ Hệ thống MEP (cấp thoát nước, điện, điều hòa, chống thấm mái).
  7. Không có quy cách vật liệu hoàn thiện, mã màu sơn hay thiết kế lan can / lam mặt tiền chính thức.
  8. Không có thang hay lối thăm kỹ thuật lên sàn `Tầng Mái`.
