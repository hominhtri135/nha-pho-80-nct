# CAD AUDIT NOTES & GAPS — PHƯƠNG ÁN 1 (`phuong-an-1/`)

> **Nguồn kiểm tra:** `/home/chot-nhanh/Downloads/demo/122026.HSTK CO SO -  PHUONG AN - 80 NCT.pdf` (Trang 1–3, render 400 & 600 DPI) và ảnh hiện trạng thực tế (`site_satellite_80nct.jpg`, `site_streetview_80nct.jpg`).  
> **File trích xuất nguồn:** `blueprint_facts_pa1.json` & `plan_pixel_calibration.json`.

---

## 1. Ghi chú kỹ thuật nguyên văn trên khung tên CAD (Trang 1)

### Bảng ghi chú 1 (Góc dưới phải)
1. `1- KIỂM TRA KÍCH THƯỚC THỰC TẾ TẠI CÔNG TRÌNH TRƯỚC KHI THI CÔNG.`
2. `2- KHI ĐỔ DẦM, SÀN, CỘT THAM KHẢO BẢN VẼ KẾT CẤU CÔNG TRÌNH.`
3. `3- KHI XÂY, TÔ, ỐP GẠCH XEM KỸ BẢN VẼ`

### Bảng ghi chú 2 (Quy chuẩn xây tô & cote)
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

## 2. Kiểm toán chuỗi kích thước & sai số làm tròn CAD (`cad_chain_residuals`)

1. **Chuỗi kích thước phía Bắc (Trục B — Mặt bằng Trệt):**
   - Hàng tổng: `28330 mm`
   - Hàng phân khu: `3000 + 15000 + 10330 = 28330 mm` (**khớp chính xác 0 mm**)
   - Hàng chi tiết trục `5→1`: `4100 + 2900 + 2800 + 5200 = 15000 mm` (**khớp 0 mm**); Sân trước: `3130 + 3550 + 3650 = 10330 mm` (**khớp 0 mm**).
2. **Chuỗi kích thước phía Nam (Trục A — Mặt bằng Trệt) & sai số làm tròn 1–3 mm:**
   - Hàng 1 (chi tiết): `3453 + 15000 + 3130 + 3550 + 3650 + 1250 + 74 = 30107 mm` (khớp tổng `30107 mm`).
   - Hàng 2 (phân khu): ghi `3454` (lệch `+1 mm` so với `3453`), `15000`, `11580`, và `71` (lệch `-3 mm` so với `74`). Tổng `3454 + 15000 + 11580 + 71 = 30105 mm` — **nhỏ hơn `2 mm`** so với con số tổng `30107 mm` ghi ở hàng 3.
3. **Chuỗi kích thước Lầu 1 & Tầng Mái:**
   - Hàng trên: `2000 + 1000 = 3000` (B.Công sau `1000 mm`), khối nhà `15000`, B.Công trước `1200`, cộng tổng `3000 + 15000 + 1200 = 19200 mm` (**khớp 0 mm**); thêm `2040 + 7090` định vị nét mái vát phía trên.
   - Hàng dưới: `2453 + 1000 = 3453` (hàng 2 vẫn ghi `3454`), cộng `15000 + 1200 = 19653 mm` (**khớp 0 mm**); phần sân trước vát ghi `1200 + 3847 + 5283 + 1321 = 11651 mm` (**nhỏ hơn `3 mm`** so với `11654 mm` trên bản vẽ Trệt).
4. **Cạnh ranh vát xéo phía sau & mặt tiền:**
   - Ranh sau từ `(-3453, 0)` đến `(-3000, 5050)`: độ dài Euclid = `sqrt(453^2 + 5050^2) = 5070,3 mm`, trong khi bản vẽ ghi `5080 mm` (**chênh `+9,7 mm`** do làm tròn/điểm bắt đường gióng).
   - Ranh mặt tiền từ `(26654, 0)` đến `(25330, 5050)`: độ lệch X = `1324 mm` trên bề rộng `5050 mm` → góc xéo `~14,69°`, dài `5220,7 mm`. Khớp hoàn toàn với hướng đường Nguyễn Chí Thanh chạy NNW–SSE trên ảnh vệ tinh.
5. **Độ chính xác tọa độ đo từ pixel bản vẽ (`plan_*.png`, ~6,49 mm/px):**
   - Tường biên Trục A (`Y = 0..200`), Trục B (`Y = 4850..5050`), Trục 5 (`X = 0..200`), Trục 1 (`X = 14800..15000`) đặt **lọt lòng hoàn toàn bên trong ranh 5050 mm** (bề rộng thông thủy trong nhà `4650 mm`).
   - Tại `WC 1` và `WC 2`, mép tường Trục A giật lõm vào `100 mm` (`Y = 100..200`) tạo hốc kỹ thuật/tắm, vẫn giữ `100 mm` tường đặc không trổ cửa (`is_blind_party_wall: true`).
   - Trục 4 đặt vách `100 mm` ở `X = 4100..4200`; giếng trời/thông tầng lọt lòng `X = 4200..5200, Y = 200..2000` (`1000 × 1800 mm`), tường ngăn `WC 1/WC 2` ở `X = 5200..5300`, hộp gen kỹ thuật góc ĐN ở `X = 6650..7000, Y = 200..1050`; vách Trục 3 đặt ở `X = 7000..7100`.
   - Trên `Tầng Mái`, PA1 **có ghi rõ cote `+7.800`** (`CAD_FACT`, khác với PA2 bị thiếu nhãn cote mái). Mái kính giếng trời phủ vượt ra ngoài lỗ thông tầng (`X ≈ 3800..6200, Y ≈ 210..2300`) để chống tạt mưa.

---

## 3. Đối chiếu đường nét nét đứt & cây xanh giữa CAD với ảnh thực tế

- **Đường nét đứt chéo qua Sân Trước:** Trên bản vẽ `Trệt` có một đường nét đứt đậm chạy xéo song song với mặt tiền đường từ mép Trục B (`X ≈ 18130, Y = 5050`) xuống mép Trục A (`X ≈ 20047, Y = 0`), tương ứng giới hạn phần mái/giàn che phía trước (pergola `bàn trà có mái che` nằm dọc Trục B từ `X ≈ 19850..22750`).
- **Đối chiếu vị trí cây xanh (`cây đào`) giữa Street View & CAD:** Ảnh thực tế tháng 03/2025 ghi nhận một `cây đào` cao đứng gần trung tâm – lệch về phía nhà đỏ (Trục A) trên nền đất trũng. Trong khi đó, **bản vẽ CAD quy hoạch lại bồn cây Sân Trước nằm gọn trong ô đất vuông góc Đông Bắc (sát Trục B và cổng chính)** để giải phóng hoàn toàn làn chạy xe ô tô bên Trục A. Dữ liệu PA1 tuân thủ vị trí góc Đông Bắc của CAD và ghi nhận rõ sự khác biệt này.
- **Khóa cao độ san lấp (`USER_SITE_REQUIREMENT`):** Mặc dù ảnh Street View thể hiện nền đất hiện trạng đang dốc trũng xuống, chủ đầu tư xác nhận sẽ **đổ đất san lấp cao bằng nhà màu đỏ bên Trục A và mặt đường Nguyễn Chí Thanh** trước khi xây `Sân Trước (+0.050)`, `Hiên/Sân Sau (+0.350)` và `Trệt (+0.400)`.

---

## 4. Danh mục đầy đủ các hạng mục CHƯA CÓ trong PDF (`items_explicitly_not_in_pdf`)

1. Bản vẽ mặt đứng kiến trúc (Mặt đứng trước, mặt đứng sau, mặt đứng bên).
2. Bản vẽ mặt cắt kiến trúc (Mặt cắt A-A, B-B thể hiện cao độ dầm, trần, cầu thang).
3. Chiều cao thông thủy trần, chiều cao giật cấp thạch cao và độ dày bản sàn/dầm (đang khóa qua `VISUAL_CANON_LOCK`: Trệt `3500 mm`, Lầu 1 `3300 mm`).
4. Chiều cao cửa đi, cửa sổ và bậu cửa sổ (ngoại trừ ghi chú lanh tô `200 mm` vị trí lavabo).
5. Hồ sơ kết cấu (móng, cọc/băng, thép cột dầm sàn — ghi chú *"tham khảo bản vẽ kết cấu công trình"*).
6. Sơ đồ chi tiết hệ thống điện, cấp thoát nước, ống đồng máy lạnh và phễu thu mái.
7. Bảng thống kê vật liệu hoàn thiện, màu sơn, mẫu gạch, kiểu dáng mặt tiền & chiều cao lan can.
8. Lỗ thăm trần / thang kỹ thuật tiếp cận từ `Lầu 1` lên `Tầng Mái` (`+7.800`).
9. Ký hiệu mũi tên chỉ hướng Bắc (la bàn định hướng `~77,5° ENE` lấy hoàn toàn từ ảnh vệ tinh thực tế `SITE_PHOTO_FACT`).
