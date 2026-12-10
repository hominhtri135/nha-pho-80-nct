# Architectural Decision Record (ADR): Core Data Architecture for Multi-View Consistent Architectural Visualization (80 Nguyễn Chí Thanh, Quảng Ngãi)

> **Status:** Locked (v2.0)  
> **Project:** Nhà ở gia đình — Ông Hồ Kỳ Nhân, 80 Nguyễn Chí Thanh, P. Nghĩa Lộ, Tỉnh Quảng Ngãi (Đơn vị thiết kế cơ sở: ARCHIDO DESIGN, bản vẽ KT 05/16, 12/2026)  
> **Scope:** `phuong-an-1/` (PA1) & `phuong-an-2/` (PA2), validated deterministically by [`validate_data.py`](file:///home/chot-nhanh/Downloads/demo/validate_data.py)

---

## 1. Bối cảnh & Bài toán kỹ thuật (Context & Problem Statement)

Hồ sơ đầu vào [`122026.HSTK CO SO -  PHUONG AN - 80 NCT.pdf`](file:///home/chot-nhanh/Downloads/demo/122026.HSTK%20CO%20SO%20-%20%20PHUONG%20AN%20-%2080%20NCT.pdf) gồm 6 trang A3 vector SHX (không trích xuất text trực tiếp bằng `pdftotext`, toàn bộ dữ liệu được đọc thị giác từ ảnh 400–600 DPI) trình bày **2 phương án mặt bằng cơ sở** cho lô đất nhà phố hẹp mặt tiền `5050mm`, chiều sâu xéo hai cạnh (`28330mm` trục B Bắc / `30107mm` trục A Nam).

Để một AI Image Generation Agent sinh tối thiểu `>= 5` góc nhìn mỗi tầng (`>= 15` ảnh mỗi phương án) mà **không bị ảo giác kiến trúc**, không đảo ngược trái/phải khi quay ngược góc máy, không tự ý trổ cửa sổ sang tường nhà hàng xóm, không làm lệch vị trí cầu thang/`thông tầng` giữa tầng Trệt và Lầu 1, và không thiên vị phong cách giữa PA1 với PA2, hệ dữ liệu lõi phải giải quyết triệt để **7 lỗi thất bại kinh điển** của sinh ảnh đa góc nhìn:

1. **Left/Right Mirror Swap:** Đổi chiều camera (`+X` ↔ `-X`) làm sofa/TV, nhà vệ sinh/bếp, hoặc nhà hàng xóm Đỏ/Xanh lật ngược bên màn hình.
2. **Coordinate & Wall-Thickness Drift:** Nhầm lẫn giữa tim tường (`CENTERLINE`) và mép ngoài tường (`OUTER_FACE`) trên lô đất rộng chỉ `5050mm` gây sai lệch `100–200mm` hoặc nhét đồ đạc đè vào tường bao `200mm`.
3. **Blind Party Wall Hallucination:** AI tự ý vẽ cửa sổ, gạch kính hoặc ban công trên tường biên Trục A / Trục B tiếp giáp nhà bên cạnh.
4. **Vertical Shaft / Stair Misalignment:** Vị trí cầu thang, `thông tầng`, `giếng trời`, và mái kính trên `Trệt`, `Lầu 1`, `Tầng Mái` bị lệch tọa độ XY khi nhìn xuyên tầng.
5. **Provenance Conflation:** Trộn lẫn thông số thật trên bản vẽ CAD với chiều cao trần, bậu cửa, vật liệu hoàn thiện hoặc cao độ mái chưa hề có trong hồ sơ cơ sở (đặc biệt PA2 bỏ trống cote `Tầng Mái`).
6. **Stylistic Bias Across Options:** Dựng PA1 theo phong cách tối giản nhưng dựng PA2 theo phong cách sang trọng khiến chủ nhà chọn sai vì màu sắc thay vì công năng mặt bằng.
7. **Real-World Site Distortion:** Dùng ảnh Street View hiện trạng đất đang dốc trũng (`dốc sổ xuống`) có gỗ pallet, mái tôn tạm và cây đào giữa mặt tiền mà không khóa lệnh san lấp (`đổ đất cao bằng nhà màu đỏ`).

---

## 2. Nhật ký Thảo luận & Phản biện Kiến trúc (Wave 1 Critique Log: v1 → v2)

Quá trình phản biện đa chiều giữa `@data-architect`, `@critic`, `@cad-extractor`, và dữ liệu thực địa từ `@coordinator` (`#5`–`#16`) đã phát hiện và khóa cứng 10 điểm kỹ thuật cốt lõi:

| Vấn đề phát hiện trong Thảo luận & Phản biện | Phản hồi & Bằng chứng thực tế (`600 DPI` CAD + Ảnh thực địa) | Quyết định chốt trong Kiến trúc v2.0 |
| :--- | :--- | :--- |
| **Gốc tọa độ & chiều trục số (`#6.1`, `#11`)** | Trục số trên bản vẽ chạy **phải-sang-trái** (`5→1` ở PA1, `4→1` ở PA2); `Trục 5` (PA1) và `Trục 4` (PA2) trùng mép sau nhà, còn `Sân sau` & PA2 `WC 1`/`Giặt sấy` vươn về phía `X < 0`. | Chốt `(0,0,0)` tại `(Trục sau [Trục 5 PA1 / Trục 4 PA2] ∩ Trục A, Cote ±0.000)`. `+X` Sau→Trước, `+Y` Trục A→B, `+Z` Lên. Cho phép `X < 0` tường minh. |
| **Mép tường ngoài vs Tim cột (`#6.1`, `#11`)** | Trên mặt bằng `5050mm`, tường bao `200mm` đặt **lọt lòng sát ranh** (`OUTER_FACE` tại `Y=0` và `Y=5050`, còn lại `4650mm` thông thủy); các trục giữa là **tim cột** `200×200mm`. | Ghi rõ `wall_anchor_mode` + `polygon_xy_mm` cho tường; `rooms[].polygon_xy_mm` chỉ tính phần **thông thủy trong lòng tường** để đồ nội thất không đâm tường. |
| **Cote nền thực tế từng khu (`#6.2`, `#11`)** | `±0.000` không phải nền phòng khách! Bản vẽ ghi `Sân trước +0.050`, `Hiên/Sân sau +0.350`, `Trệt +0.400`, `Lầu 1 +4.200`, PA1 `Tầng mái +7.800` (**PA2 bỏ trống cote Tầng mái**). | Bắt buộc `local_floor_z_mm` trên từng phòng & từng camera (`eye_z = local_floor_z_mm + 1500`). Khóa rule cấm gán `CAD_FACT` cho cote `Tầng mái` PA2. |
| **Nguồn gốc phân tách & Đại số yếu nhất (`#6.3`, `#9`)** | Mặt bằng cơ sở không có mặt cắt/mặt đứng nên XY là CAD thật nhưng Z (trần, cửa, đồ đạc) là giả định; bổ sung ảnh vệ tinh & Street View. | Tách đôi `xy_provenance` & `z_provenance` trên 5 cấp: `CAD_FACT`, `CAD_DERIVED`, `SITE_PHOTO_FACT`, `USER_SITE_REQUIREMENT`, `VISUAL_CANON_LOCK`. |
| **Không có mũi tên Bắc trên PDF & Phòng thông nhau (`#6.4`)** | Bản vẽ không in hoa gió Bắc-Nam; `Phòng Khách` & `Bếp - Ăn` thông suốt không tường ngăn; `Sân sau`, `Sân trước`, `Hành lang` không có đúng 4 tường. | Dùng `cad_side_tag` (`AXIS_A_PARTY`, `AXIS_B_PARTY`, ...) và `perimeter_segments_clockwise` (`len >= 3`) với `boundary_kind: VIRTUAL_OPEN_BOUNDARY` ở vùng thông nhau. |
| **Lệch góc sau camera, Tỷ lệ khung & Khuất 3D (`#6.5`, `#8`)** | Tường/quầy dài bắt đầu ngang camera gây tràn góc `±180°`; vách lửng/lan can không che vùng cao; cánh cửa `OPEN_90` tạo mảng chắn `~800mm`. | **Sutherland-Hodgman near-plane clip (`dot >= 100mm`)** trước khi tính góc; khóa tỷ lệ `3:2` (`lens >= 24mm`, kiểm tra 8 góc 3D bbox); phân vùng L/C/R loại trừ lẫn nhau; dò tia khuất 3D theo `[z_min, z_max]` + hình chiếu lá cửa mở `OPEN_90`. |
| **Độ sâu DAG & Góc chụp mái ngoài lô (`#6.6`, `#8.3`)** | Chuỗi tham chiếu quá sâu gây trôi màu; camera phối cảnh mái/mặt tiền đứng ngoài lô đất hoặc ngoài vùng crop `plan_*.png`. | Khóa `max_dag_depth <= 2` với `>= 1` `shared_landmarks_with_parent`; camera ngoài nhà dưới cao độ mái `8600mm` bắt buộc nằm trong hành lang mặt tiền `Y ∈ [0, 5050]`; vẽ mũi tên mép ảnh trên `camera_map_*.png`. |
| **Vị trí hướng thực tế, Đổ đất cao bằng nhà đỏ & Cây đào (`#9`, `#10`)** | Street View & Satellite (`15.123530, 108.778218`) cho thấy đường Nguyễn Chí Thanh xéo NNW-SSE (`~15°`), `+X` hướng ENE (`~77.5°`), Trục A Nam là **nhà màu đỏ**, Trục B Bắc là **nhà xanh nhạt**, sau nhà là ruộng & chuối dừa, và hiện trạng đất bị dốc trũng có cây đào ở giữa. | Tạo `07_site_context_real_world.json` khóa theo `cad_axis` (không dùng trái/phải tĩnh), kiểm tra đổi bên nhà Đỏ/Xanh theo cross-product, bắt buộc chỉ thị `BACKFILL_TO_RED_HOUSE_GRADE` & đặt cây tại góc NE Trục B theo CAD trên các góc chụp ngoài nhà. |

---

## 3. Kiến trúc Dữ liệu Lõi (6 Trụ cột + Ngữ cảnh Thực địa)

Mỗi thư mục phương án (`phuong-an-1/` và `phuong-an-2/`) là một gói dữ liệu khép kín gồm:

1. **Pillar 1 — Master Geometry SSOT ([`01_master_geometry.json`](file:///home/chot-nhanh/.gemini/antigravity/brain/0e065fab-d9e9-4c75-94ea-9e92fb4985a5/scratch/locked_schema_spec.md)):** Lưu duy nhất toàn bộ hệ trục tọa độ `mm` thuận tay phải, đa giác ranh đất xéo (`[-3453,0] → [26654,0] → [25330,5050] → [-3000,5050]`) kèm sai số khép kín CAD (`1–3mm`), cao độ từng khu (`levels`), cột `200×200mm`, tường (với cờ `is_blind_party_wall` và hốc tường `100mm` trong WC), cửa kèm bản lề `leaves[]` và trạng thái mở khóa theo tầng (`render_state`), ô thông tầng (`slab_opening_polygon_xy_mm` tách biệt khỏi mái kính phủ ngoài `roof_skylight_cover_polygon_xy_mm`), cầu thang `21` bậc, và đa giác thông thủy phòng (`rooms` có hỗ trợ góc bo cong `PN 1` PA2 và trần vát `KHO` PA2).
2. **Pillar 2 — Persistent Asset Registry (`02_furniture_and_fixtures.json`):** Cấp mã định danh vĩnh viễn (`PA{1,2}-{FLOOR}-{ZONE}-{TYPE}-{NN}`) cho mọi thiết bị vệ sinh, tủ bếp, đồ rời, xe ô tô (`4500×1800×1500mm`), 2 xe máy, bàn trà pergola, bồn `1000L`, `NLMT`, và cây xanh; khóa cứng hộp bao 3D `bbox_mm`, hướng mặt `facing_vector_xy`, số lượng cấu kiện con, và chuỗi mô tả bất biến `frozen_visual_descriptor`.
3. **Pillar 3 — Shared Baseline Visual Canon (`03_visual_canon_materials.json`):** Bản sao **trùng khớp tuyệt đối từng byte (SHA-256)** từ [`shared_visual_canon.json`](file:///home/chot-nhanh/.gemini/antigravity/brain/0e065fab-d9e9-4c75-94ea-9e92fb4985a5/scratch/shared_visual_canon.json), khóa chung ánh sáng sáng sớm `09:45 AM` Quảng Ngãi (`5200K` nắng tự nhiên hướng ESE `105°` chiếu mặt tiền ENE + `3000K` đèn ấm), chuẩn ảnh kiến trúc `3:2` (`lens >= 24mm`, phương đứng thẳng tuyệt đối), vật liệu chuẩn (sàn gạch mờ `600×600` xám kem nhạt, bậc thang gỗ sồi ấm cổ trắng thống nhất cả hai phương án, lan can kính cường lực `12mm` tay vịn thép đen mờ), và 5 điều luật chống ảo giác.
4. **Pillar 4 — Per-Floor View Models (`04_floors/{tret,lau_1,tang_mai}.json`):** Chuyển thể hình học SSOT thành góc nhìn từng tầng với `perimeter_segments_clockwise` (đi theo chiều kim đồng hồ nhìn từ trên xuống nên thứ tự phần tử trên mỗi vách từ trong phòng nhìn ra luôn là **Trái → Phải**), `sightline_matrix` xuyên cửa/vách mở, và `vertical_couplings` kiểm tra khớp thẳng đứng cầu thang/`thông tầng`.
5. **Pillar 5 — Anchor-First Camera DAG (`05_camera_shots.json` + `references/camera_map_*.png`):** Mỗi tầng có `>= 5` góc máy sắp xếp theo đồ thị có hướng không chu trình (`dag_depth <= 2`). Mọi góc chụp đều có bản đồ `camera_map_*.png` hiệu chuẩn từ `plan_pixel_calibration.json` (sai số khớp trục `< 0.75 px`), danh sách vật thể vùng `left_frame` / `center_frame` / `right_frame`, `background_through_openings`, và `prompt_en` chứa nguyên văn `frozen_visual_descriptor`.
6. **Pillar 6 — Homeowner & Engineering Transparency (`00_TONG_QUAN_CHO_CHU_NHA.md` & `06_cad_notes_and_gaps.md`):** Tài liệu tiếng Việt tách 3 phần minh bạch giữa cấu trúc CAD cố định, giả định dựng hình có thể tùy chỉnh, và danh sách hạng mục còn thiếu trong Hồ sơ Thiết kế Cơ sở.
7. **Site Context Layer (`07_site_context_real_world.json` + `references/site_*.jpg`):** Gắn hướng la bàn thật (`+X ≈ 77.5° ENE`), láng giềng theo trục CAD (`AXIS_A_SOUTH` nhà đỏ, `AXIS_B_NORTH` nhà xanh nhạt, `REAR_WSW` ruộng & cây xanh thoáng), và mệnh lệnh san lấp `BACKFILL_TO_RED_HOUSE_GRADE`.

---

## 4. Các Bất biến Toán học & Kiểm tra Tự động (`validate_data.py`)

[`validate_data.py`](file:///home/chot-nhanh/Downloads/demo/validate_data.py) kiểm định tất cả các bất biến sau bằng Python 3 chuẩn (mã thoát `0` khi không có lỗi):

1. **Canon & Site Parity:** `SHA-256(pa1/03_visual_canon_materials.json) == SHA-256(pa2/03_visual_canon_materials.json)` và khớp thông số lõi `07_site_context_real_world.json`.
2. **Provenance & PA2 Roof Guard:** Kiểm tra đủ 5 nhãn nguồn gốc hợp lệ, tách `xy_provenance` / `z_provenance`, và cấm gắn `CAD_FACT` lên cote `Tầng mái` của PA2.
3. **Blind Party Wall Guard:** Mọi tường `is_blind_party_wall=true` (`AXIS_A_PARTY`, `AXIS_B_PARTY`) phải có `allow_openings=false` và `0` cửa đi/cửa sổ.
4. **3D Containment & Collision:** Hộp bao nội thất nằm gọn trong `rooms[].polygon_xy_mm`, nằm trong `[local_floor_z_mm, ceiling_z_mm]` (tính cả `sloped_soffit_range_z_mm` cho `KHO`), và không đâm cột/tường cùng cao độ Z.
5. **Clockwise Perimeter Check:** `signed_area < 0` cho chuỗi cạnh bao khép kín, khoảng đặt phần tử nằm trong `[0, length_mm]`, và vách thông tầng trệt dùng `VIRTUAL_OPEN_BOUNDARY`.
6. **Cross-Floor Alignment:** Độ lệch XY cặp `thông tầng` / `cầu thang` giữa `Trệt` và `Lầu 1` `<= 25mm`; mái kính `Tầng mái` phải phủ lên lỗ mở sàn bên dưới.
7. **DAG Acyclicity & Landmarks:** `>= 5` shots/tầng, sắp xếp topo không chu trình, `dag_depth <= 2`, mọi shot phụ thuộc chia sẻ `>= 1` landmark chung nhìn thấy ở cả shot cha và shot con.
8. **Camera Sensor & Eye-Level:** `lens_mm_equiv >= 24`, tỷ lệ `3:2`, sai số `hfov_deg` / `vfov_deg` / `pitch_deg <= 0.5°`, `cz = local_floor_z_mm + 1500 ± 10mm` (trừ `ROOF_OBLIQUE` / `EXTERIOR_AERIAL`), và camera ngoài nhà thấp hơn đỉnh tường mái (`8600mm`) phải giữ `Y ∈ [0, 5050]`.
9. **Near-Plane Clip & 2D Cross-Product L/C/R:**
   - Cắt đa giác vật thể và 12 cạnh hộp bao 3D qua mặt phẳng gần `dot(p_xy - cam_xy, fwd_xy) >= 100mm`.
   - Góc phương vị ngang có dấu:
     $$\vec{f} = \text{normalize}(T_{xy} - C_{xy}), \quad \vec{d} = \text{normalize}(P_{xy} - C_{xy}), \quad \theta = \text{atan2}(f_x d_y - f_y d_x,\; f_x d_x + f_y d_y) \cdot \frac{180}{\pi}$$
     ($\theta > 0$ là **TRÁI**, $\theta < 0$ là **PHẢI**).
   - Với `center_band = 0.22 * (hfov_deg / 2)`: vật thể vào `center_frame` khi `|center_bearing| <= center_band` hoặc `[min_b, max_b]` bao trọn `[-center_band, +center_band]`; ngược lại vào `left_frame` (`> 0`) hoặc `right_frame` (`< 0`). Kiểm tra tương tự với `screen_left/right_party_wall` và `screen_left/right_neighbor`.
10. **3D Z-Interval Ray Occlusion & Door-Leaf Blades:** Dò tia 3D từ mắt camera tới các điểm mẫu vật thể: tường chỉ chắn tia tại giao điểm `t ∈ (0, 1)` khi `z_hit ∈ [z_min, z_max]` và không đi qua lỗ mở `OPEN` / kính trong suốt; cửa mở `OPEN_90` dựng thêm lá cánh đặc `[hinge_xy, hinge_xy + leaf_width * open_leaf_dir_xy]` làm vật cản thật; tia xuyên tầng bắt buộc đi qua lỗ `vertical_voids` hoặc thang.
11. **Site Directives, Frozen Descriptors & Calibration Bounds:** Các góc chụp ngoài/sân/mái liên kết ảnh `site_*.jpg` + chỉ thị `BACKFILL_TO_RED_HOUSE_GRADE`; mọi `visible_asset_ids` xuất hiện nguyên văn `frozen_visual_descriptor` trong `prompt_en`; mọi `camera_map_*.png` khớp `5220×1660 px` và điểm nhìn chiếu lọt trong khung ảnh.

---

## 5. Quy trình Thực thi cho AI Image-Generation Agent (Execution & QA Protocol)

Một AI Image-Generation Agent kế thừa bộ dữ liệu này phải chạy đúng 4 bước sau cho từng phương án (`phuong-an-1/` và `phuong-an-2/`):

1. **Nạp Ngữ cảnh Toàn cục (Global Context Lock):**
   - Đọc `03_visual_canon_materials.json` (khóa ánh sáng sáng `09:45 AM`, `5200K/3000K`, ống kính `>= 24mm` `3:2` thẳng đứng, bảng vật liệu chuẩn) và `07_site_context_real_world.json` (khóa hướng la bàn, hai nhà hàng xóm Trục A/B, cảnh đồng ruộng sau nhà, và lệnh san nền bằng nhà đỏ).
2. **Duyệt Đúng Thứ tự DAG (`05_camera_shots.json` theo `generation_order` tăng dần):**
   - **Bước 2a — Sinh `dag_depth == 0` (`ANCHOR_WIDE`) trước:** Truyền ảnh mặt bằng đã đánh dấu [`references/camera_map_<floor>.png`](file:///home/chot-nhanh/Downloads/demo/phuong-an-1/references/camera_map_tret.png) (kèm `references/site_streetview_80nct.jpg` và `site_satellite_80nct.jpg` nếu `shot_scope ∈ {EXTERIOR, YARD_SEMI_OUTDOOR, ROOF_OBLIQUE}`), sử dụng nguyên văn `prompt_en` và các ràng buộc `must_not_appear`.
   - **Bước 2b — Sinh `dag_depth == 1` & `2` (`REVERSE_ANGLE`, `TRANSITION_SIGHTLINE`, `DETAIL_ZONE`):** Bắt buộc đính kèm ảnh kết quả vừa sinh ở `anchor_shot_id` / `depends_on_shots` làm **visual reference input** song song với `camera_map_<floor>.png` (và ảnh thực địa nếu là góc ngoài nhà) để giữ đồng nhất màu sơn, gạch, kiểu sofa/bếp, cầu thang, và các `shared_landmarks_with_parent`.
3. **Kiểm định Hậu kiểm Hình ảnh (Post-Generation Visual QA Checklist):**
   - Đối chiếu mỗi ảnh sinh ra với `left_frame` / `center_frame` / `right_frame` (tuyệt đối không lật trái/phải khi đảo hướng camera).
   - Xác nhận **0 cửa sổ giả** trên tường biên Trục A và Trục B.
   - Xác nhận tỷ lệ nhà ống hẹp `~4.65m` thông thủy không bị kéo giãn thành biệt thự.
   - Trên ảnh ngoài nhà / sân / mái: xác nhận nền sân phẳng ngang cốt nhà màu đỏ bên Trục A (không dốc trũng), đúng màu nhà Đỏ (Trục A) vs nhà Xanh nhạt (Trục B) theo đúng hướng nhìn, cây xanh mặt tiền đặt tại góc cổng Trục B theo CAD, và phía sau `Sân sau` là cây chuối/dừa + đồng ruộng thoáng.
