# Báo cáo & Phiếu phát hành v2 · Lab Day 28 (Buổi 13)

- **MSHV:** 2A202603511
- **Họ và tên:** Dương Ngọc Tuyên
- **Lớp (L3/L4):** L4

## 1. Dự đoán

Điền 5 dự đoán **trước khi** chạy `python run.py all` (kiểm tra bằng `python run.py check CP0`):

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Bộ nhận thức `det-v2` có độ trễ trung bình ~27 ms (nhỏ hơn ngân sách 33,3 ms ở 30 Hz). Khi phát lại theo thời gian thực trên cảnh đông người, tỷ lệ rớt khung có bằng 0 % không? | Không bằng 0 %. Trung bình 27 ms che mất đuôi phân phối: chỉ khung đông người vọt lên khoảng 40 ms là rớt. Đoán rớt khoảng 15 % số khung. |
| 2 | Planner `EgoMLP` chỉ đọc lịch sử tốc độ 1,5 s qua của chính robot (không nhìn vật cản) sẽ xếp hạng cao hay thấp trên sai số L2 vòng hở? Và chuyện gì xảy ra khi cho tự cầm lái vòng kín? | Vòng hở: hạng 1 hoặc 2, vì log chủ yếu là đi đều hoặc giảm tốc nhẹ nên đà tốc độ cũ đã đủ đoán tương lai gần. Vòng kín: đâm vật cản ở đa số kịch bản (đoán trên 80 %) vì không có đầu vào nào báo có người cắt ngang. |
| 3 | Nếu giữ nguyên chuyển động đã ghi của xe bám đuôi trong log (phát lại không phản ứng), planner an toàn phanh sớm trước người đi bộ sẽ gặp hiện tượng gì? | Bị xe phía sau tông vào đuôi, vì xe trong log vẫn chạy đúng tốc độ đã ghi dù robot đã phanh. Đây là va chạm giả do cách mô phỏng. Đoán hơn một nửa trong 60 kịch bản. |
| 4 | Chạy thử 30 lượt đêm mưa không xảy ra va chạm nào (`0/30`): có đủ bằng chứng kết luận xác suất va chạm dưới 1 % ở mức tin cậy 95 % không? | Không đủ. Cận trên 95 % khi 0/30 khoảng 3/30 = 10 %, lớn gấp 10 lần mức 1 %. Muốn khẳng định dưới 1 % cần khoảng 300 lượt không va chạm. |
| 5 | Khi huấn luyện bù dữ liệu vòng kín bằng thuật toán DAgger (`PercMLP_plus`), sai số L2 vòng hở so với nhật ký người lái sẽ giảm (tốt hơn) hay tăng (kém hơn) so với `PercMLP`? | Tăng (kém hơn). DAgger dạy planner phanh sớm và mạnh hơn người lái trong log, nên quỹ đạo lệch log nhiều hơn dù lái vòng kín an toàn hơn. |

## 2. Phát lại nhật ký và kiểm toán lát cắt (CP1 · Chặng 1 của Phiếu phát hành)

- Trường còn thiếu trong thẻ kê khai lỗi (`incomplete_manifest`): `model_sha256` — hậu quả nếu thiếu trường này: không chứng minh được kết quả phát lại thuộc về đúng bản trọng số sắp phát hành. Nếu ai đó thay trọng số sau khi đo, toàn bộ số liệu phía sau mất giá trị mà không ai phát hiện, nên `R1` phải chặn
- Độ trễ trung bình của `det-v2` = 27,07 ms, nhưng tỷ lệ rớt khung thời gian thực `v2_frame_drop_rate` = 14,0 % (42/300 khung). 258 khung thường trung bình 24,6 ms, còn 42 khung đông người trung bình 42,1 ms; trung bình chung vẫn dưới 33,3 ms nên che mất nhóm này.
- Lát cắt bị suy giảm trên `det-v2`: `day_occluded` (mức thay đổi Recall = −7,7 điểm %). Cùng lúc `night_rain` +48,3, `night_clear` +6,7, `day_clear` −0,6 điểm %; delta trung bình là +11,7 điểm %, nên chỉ nhìn trung bình sẽ bỏ lọt lát cắt này.

## 3. Vòng hở so với Vòng kín (CP2 · Chặng 2)

- Hạng 1 vòng hở (L2 thấp nhất): `EgoMLP` (`ADE` = 0,030 m) · Hạng 1 vòng kín: `PercMLP_plus` (`score` = 1,000; `SafeRule` sát sau với 0,993).
- Hệ số tương quan hạng Spearman `spearman_goodness_corr` = −0,20. Giải thích cơ chế shortcut của `EgoMLP` và lệch phân phối trạng thái (*covariate shift*) của `PercMLP` (đối chiếu `results/fig_cp2_open_vs_closed.png`): 

  | Planner | ADE vòng hở (m) | Điểm vòng kín | Tỷ lệ va chạm |
  |---|---|---|---|
  | `EgoMLP` | 0,030 (hạng 1) | 0,714 (hạng 3) | 13,3 % |
  | `ConstVel` | 0,245 (hạng 2) | 0,040 (hạng 5) | 95,0 % |
  | `SafeRule` | 0,367 (hạng 3) | 0,993 (hạng 2) | 0 % |
  | `PercMLP_plus` | 0,663 (hạng 4) | 1,000 (hạng 1) | 0 % |
  | `PercMLP` | 0,949 (hạng 5) | 0,660 (hạng 4) | 18,3 % |

  - **Shortcut của `EgoMLP`:** người lái trong log chủ yếu giữ đà hoặc giảm tốc nhẹ, nên chỉ cần ngoại suy vận tốc cũ là khớp quỹ đạo (ADE 3 cm). Mô hình không có đầu vào nào về vật cản nên không thể phanh *vì* vật cản. Nó chỉ va 8/60 lượt là nhờ may: thói quen giảm tốc học từ log khiến nó còn khoảng 1,32 m/s lúc vật cản ló ra (`PercMLP` là 1,66 m/s), và vật cản ở bộ dữ liệu này cách khá xa (2,58–3,31 m). Dấu vết của may mắn đó là 43 lần suýt va trong 60 lượt, trong khi `SafeRule` không có lần nào.
  - **Lệch phân phối của `PercMLP`:** log êm gần như không có phanh gấp, nên mô hình bắt chước bị chặn ở 0,68 m/s². Trong log, trạng thái "đang lao nhanh tới vật cản gần" hiếm khi xảy ra vì người lái đã giảm tốc từ trước. Khi tự lái, sai số nhỏ tích luỹ và đưa robot vào đúng trạng thái chưa từng học, và lúc đó lực phanh không đủ: 11/60 lượt đâm dù nhận thức hoàn hảo.
  - **Khác với đề bài:** README nói `PercMLP` có L2 thấp hơn hẳn `SafeRule`. Trên dữ liệu của em thì ngược lại (0,949 so với 0,367 m). Kết luận chung vẫn giữ: thứ hạng vòng hở không dự báo được thứ hạng vòng kín.

## 4. Kịch bản và Tác nhân phản ứng (CP3 · Chặng 4–5)

- Số va chạm đuôi giả được loại bỏ khi chuyển từ `replay` sang `reactive`: 57 lượt (từ 57/60 ở `replay` xuống 0/60 ở `reactive`, cùng planner `SafeRule` và cùng kịch bản).
- Độ bao phủ miền vận hành của 90 đoạn log tự nhiên: 9 / 20 ô (`coverage_ratio` = 0,45).
- Tỷ lệ ô va chạm trên lưới cắt ngang 30 biến thể: `PercMLP` = 100 % (30/30 ô) so với `PercMLP_plus` = 0 % (0/30 ô) (`results/fig_cp3_cutin_grid.png`). "0 %" chỉ đúng trong phạm vi lưới này: dưới 1,4 m vẫn có va chạm (xem ST2).

## 5. Thống kê Wilson, Oracle Substitution và Cổng phát hành (CP4–CP5 · Chặng 3, 6 và 7)

- Khoảng tin cậy Wilson 95 % trên 60 kịch bản ghép cặp: `v1` = 85,0 % [73,9 %; 91,9 %], `v2_monolith` = 48,3 % [36,2 %; 60,7 %], `v2_staged_patch` = 98,3 % [91,1 %; 99,7 %]; khoảng **Scene-Cluster Bootstrap 95 %** của `v2_staged_patch` = [95,0 %; 100 %]; số cặp bất đồng (`discordant_pairs`) = 10 (9 cặp chỉ v2 đạt, 1 cặp chỉ v1 đạt, lợi ròng +13,3 điểm %; kiểm định McNemar chính xác hai phía p ≈ 0,021).
  - Khoảng bootstrap ở đây **hẹp hơn** Wilson vì chỉ có đúng 1 lượt trượt, lấy mẫu lại không thể sinh ra tỷ lệ thấp hơn nhiều so với mẫu. Vì vậy cận dưới Wilson (91,1 %) đáng tin hơn để ra quyết định.
- Cận trên xác suất va chạm khi 0/30 lượt lỗi (`rule_of_three_upper_bound`) = 0,0950 (9,5 %).
- Kết quả **Oracle Substitution** trên dữ liệu MSHV của bạn: nút thắt số 1 là khối `perception` (mức tăng thành công +38,3 điểm %; `planner` chỉ +11,7 và `delay` −1,7 điểm %).
  - Cả 24 lượt `det-v2` bỏ sót vật cản (18 ca khuất, 6 ca đêm mưa) đều trượt.
  - Mức âm của `delay` đến từ đúng 1 kịch bản: `PercMLP` thấy vật cản sớm ở khoảng 3,1 m, coi đó là còn xa nên tăng tốc nhẹ thay vì giảm, rồi đâm. Đây là lỗi planner, không phải bằng chứng trễ có lợi.
- Tham số **lá chắn an toàn (`tune_safety_shield`)** bọc `PercMLP`: `shield_ttc_s` = 1,1 s, `shield_brake` = 1,6 m/s² → tỷ lệ va chạm trên 36 kịch bản kiểm tra tách riêng (*held-out*) giảm xuống 0 %, so với 22,2 % (8/36) khi không có lá chắn (điểm vòng kín = 1,000).
  - Cặp này thắng vì 1,6 m/s² không chạm ngưỡng `hard_brake` (1,95); 2,0 và 2,3 cũng hết va chạm nhưng điểm tuning chỉ 0,90. Phép thử này giả định nhận thức thấy đủ vật cản: lá chắn dựa trên TTC cảm nhận nên **không cứu được** ca `det-v2` bỏ sót.
- **Quyết định cuối cùng của Cổng phát hành 6 quy tắc (`results/release_sheet.json`):**
  - `v2_monolith`: quyết định = `ROLLBACK` (tỷ lệ va chạm lưới 100 % > 40 %), các quy tắc bị chặn = `R2`, `R3`, `R4`, `R5`, `R6` (chỉ đạt `R1`).
  - `v2_dagger_only`: quyết định = `HOLD`, các quy tắc bị chặn = `R2` (rớt khung 14 %), `R3` (−7,7 điểm %), `R4` (cận dưới Wilson 47,4 %), `R6` (60 % < 72 %).
  - `v2_staged_patch`: quyết định = `PROMOTE`, các quy tắc bị chặn = không có, đạt cả 6.
  - Phương án được chọn triển khai `selected_candidate` = `v2_staged_patch` (`action` = `PROMOTE`).
  - **Lưu ý khi đọc quyết định này:** tỷ lệ rớt khung 0,5 % và delta lát cắt −0,5 điểm % của `v2_staged_patch` là giá trị khai sẵn trong `candidates.json` (`*_override`), không phải số pipeline đo lại. Trước khi phát hành thật em sẽ yêu cầu đo lại `R2` và `R3` trên chính bản vá.
- Đường cong `latency_stress_curve` trong `results/cp5_release_gate.json` (thành công của `v1`, `v2` chưa vá và `v2` đã vá ở `0 / 100 / 200 ms`) bạn đo được là: `v1` = 85,0 / 85,0 / 85,0 %; `v2` chưa vá (`PercMLP_plus` + `det-v2`) = 60,0 / 60,0 / 60,0 %; `v2` đã vá = 98,3 / 98,3 / 98,3 %. Đường cong này phẳng hay có tụt, và vì sao (gợi ý: so với độ trễ nhận diện và việc bỏ sót vật cản)? Phẳng hoàn toàn (`v2_unpatched_drop_0_to_200ms` = 0). `SafeRule` và `PercMLP_plus` phanh từ xa, khoảng hở 2,58–3,31 m dư để hấp thụ quãng đi thêm do trễ (0,2 s × 1,65 m/s ≈ 0,33 m). Khoảng cách giữa các đường đến từ số vật cản bị bỏ sót (9, 24 và 1 lượt, trùng đúng số lượt trượt), không đến từ trễ. Tiêu đề in sẵn trên hình "lợi thế đảo chiều ở 200 ms" không đúng với dữ liệu này. Đường cong trong JSON cũng không gồm `v2_monolith`: với `PercMLP` phanh yếu, thành công **tụt thật** 48,3 → 38,3 → 30,0 % (mốc 0 và 200 ms có trong JSON, mốc 100 ms em chạy thêm bằng `lib.sim`). Quy tắc `R6` đạt có đủ để kết luận hệ thống chịu được độ trễ lớn hơn không? Không. `R6` chỉ thử một điểm 200 ms, ở khoảng hở rộng. Em kéo dài tới 800 ms thì `SafeRule` và `PercMLP_plus` vẫn phẳng tới 600 ms và tụt nhẹ 1,7 điểm % ở 800 ms trên 60 kịch bản này, nhưng ở khoảng hở sát hơn thì `PercMLP_plus` đã va chạm ngay trong dải 100–200 ms (gap ≈ 1,0–1,1 m, xem ST2 trong `submission/STRETCH.md`).
- Bốn lỗi cài sẵn `B1`, `B2`, `B3`, `B4` đã sửa ở đâu và nếu để sót sẽ làm sai lệch phiếu phát hành thế nào? 

  | Lỗi | Vị trí | Nếu để sót |
  |---|---|---|
  | `B1` | `replay.realtime_drop_rate`: so trung bình với 33,3 ms, sửa thành đếm từng khung | Báo rớt khung 0 % thay vì 14 %, `R2` đạt sai cho `v2_monolith` và `v2_dagger_only` |
  | `B2` | `open_vs_closed.closed_loop_score`: va chạm chỉ trừ 0,25, sửa thành điểm 0 | Planner đâm vẫn có điểm, `ConstVel` (va 95 %) và `PercMLP` trông tốt hơn thực tế, bảng vòng kín mất ý nghĩa |
  | `B3` | `diagnosis.rule_of_three_upper_bound`: luôn trả 0, sửa thành `1 − α^(1/N)` | Phiếu ghi "0/30 va chạm nên rủi ro bằng 0" thay vì tối đa 9,5 % |
  | `B4` | `release_gate.stress_degradation_drop`: ngược dấu, sửa thành `success_0ms − success_200ms` | Suy giảm bị đọc thành cải thiện. Trên dữ liệu của em mức giảm bằng 0 nên không lộ ra, chỉ test đơn vị bắt được |

## 6. Đối chiếu dự đoán, giải thích và lộ trình khắc phục

- Đối chiếu 5 dự đoán ở mục 1 với kết quả sau khi chạy `python run.py all` (dự đoán nào đúng, nào lệch, và vì sao, dựa trên số đo từ dữ liệu `MSHV` của bạn): 

  | # | Dự đoán | Kết quả | Đánh giá |
  |---|---|---|---|
  | 1 | Rớt khoảng 15 % dù trung bình 27 ms | 14,0 % | Đúng |
  | 2 | `EgoMLP` hạng 1–2 vòng hở, đâm trên 80 % ở vòng kín | Hạng 1 vòng hở, nhưng chỉ đâm 13,3 % | **Đúng một nửa** |
  | 3 | Bị tông đuôi ở hơn nửa số kịch bản | 57/60 | Đúng, thực tế còn nặng hơn |
  | 4 | Không đủ, cận trên khoảng 10 % | 9,5 %; cần 299 lượt không va chạm để xuống dưới 1 % | Đúng |
  | 5 | DAgger làm L2 vòng hở **tăng** | **Giảm** từ 0,949 xuống 0,663 m | **Sai** |

  - *Câu 2 lệch* vì em chỉ nghĩ tới việc mô hình không thấy vật cản, quên rằng nó còn bắt chước cả thói quen giảm tốc trong log. Robot tới nơi chậm hơn, và với khoảng hở rộng thì vật cản thường đi khỏi (sau 2,4 s) trước khi bị chạm. Bằng chứng: `ConstVel` cũng mù như vậy nhưng không giảm tốc thì đâm 95 %.
  - *Câu 5 sai* vì em giả định `PercMLP` bám log tốt. Thực tế, trên 60 cửa sổ có vật phía trước, `PercMLP` đi **quá** người lái trung bình 1,09 m vì gặp vật cách vài mét nó vẫn tăng tốc; `PercMLP_plus` giữ khoảng hở lớn hơn nên chỉ đi quá 0,64 m. DAgger sửa đúng sai lệch này nên cải thiện cả vòng hở lẫn vòng kín. Trên 20 cửa sổ đường trống hai bản gần như nhau (0,482 và 0,492 m).
- Giải thích vì sao phát lại cứng (`replay`) có thể loại nhầm cả planner an toàn, và giới hạn lực phanh của `PercMLP` ảnh hưởng thế nào đến kết quả: 

  - Khi phát lại cứng, xe sau giữ nguyên tốc độ đã ghi. Trong log, xe đó đi theo một robot *không phanh*; khi `SafeRule` phanh vì người đi bộ, xe sau chạy xuyên vào đuôi dù người hay xe thật đều sẽ giảm tốc. Kết quả: `SafeRule` va 57/60 lượt ở `replay` và 0/60 ở `reactive`. Planner phanh càng sớm càng bị phạt nặng, nên `replay` đảo ngược đúng tính chất cần đo. Ngược lại, tác nhân phản ứng ở đây luôn kịp phanh, tức là hơi lạc quan về người đi sau mất tập trung.
  - Trần phanh 0,68 m/s² nghĩa là từ 1,66 m/s `PercMLP` cần khoảng 2,0 m để dừng, chưa tính trễ, và nó lại bắt đầu phanh muộn. Trên lưới cắt ngang 1,4–3,4 m (tốc độ đầu 1,85 m/s) nó đâm cả 30/30 ô ở mọi mức trễ, nên giảm trễ không cứu được. Thêm lá chắn chỉ 1,6 m/s² là đủ đưa va chạm held-out từ 22,2 % về 0 %: cái thiếu là quyền phanh mạnh hơn, không phải khả năng nhìn.
- Giải thích vì sao 90 đoạn log tự nhiên chỉ phủ chưa tới nửa miền vận hành, và ý nghĩa của số cặp bất đồng (`discordant_pairs`): 

  - 90 đoạn log chỉ rơi vào khoảng hở trên 3,4 m và tốc độ dưới 2,0 m/s. Cả 8 ô có khoảng hở dưới 3,4 m và cả cột tốc độ 2,0–2,5 m/s đều trống. Nguyên nhân là người lái cẩn thận chủ động tránh tình huống sát, nên lái thêm bao nhiêu giờ kiểu đó cũng chỉ dồn thêm vào 9 ô đã có. Đáng ngại hơn: 60 kịch bản chấm (2,58–3,31 m) nằm **hoàn toàn** trong vùng log không có mẫu, nên 11 ô trống phải lấp bằng mô phỏng hoặc dựng cảnh.
  - Trong 60 cặp, 50 cặp hai bản cho cùng kết quả nên không giúp phân biệt. Thông tin nằm ở 10 cặp bất đồng: 9 cặp v2 đã vá cứu được (đều là ca đêm mưa mà `det-v1` bỏ sót) và 1 cặp v2 **làm hỏng** (một ca khuất mà v1 vẫn qua). Tỷ lệ 9:1 cho p ≈ 0,021, đủ để tin là v2 tốt hơn v1. Nhưng cặp hỏng kia vẫn phải mở log ra xem, vì nó nằm đúng lát cắt `day_occluded` đang bị suy giảm.
- Lộ trình khắc phục đề xuất trước lần phát hành tiếp theo (cần thu thêm dữ liệu lát cắt nào, chạy thử song song ở chế độ bóng *shadow mode* ra sao, và khi nào mới cần lo về độ trễ truyền lệnh): 

  1. **Chưa phát hành:** `v2_monolith` (`ROLLBACK`) và `v2_dagger_only` (`HOLD`). Sửa planner riêng lẻ không đủ: `v2_dagger_only` vẫn trượt 24/60 lượt, đúng bằng số lượt bị bỏ sót.
  2. **Dữ liệu:** ưu tiên `day_occluded` (góc tường, vật ló ra ở 1,0–3,4 m), kế đến `night_rain` nặng (6/18 ca vẫn bị bỏ sót). Với planner, bổ sung ca cắt ngang ở các ô trống bằng mô phỏng. Điều kiện nhận: delta từng lát cắt ≥ −2 điểm %, không xét trung bình.
  3. **Trễ suy luận:** lượng tử hoá `det-v2` để số khung trên 33,3 ms không quá 2 %, đo riêng trên cảnh đông người thay vì chỉ báo trung bình.
  4. **Đo lại** `R2` và `R3` trên đúng bản `v2_staged_patch` (hiện là số khai sẵn) và mở log ca bất đồng duy nhất mà v2 thua.
  5. **Shadow mode:** v1 tiếp tục lái cả 20 robot, v2 chạy ngầm trên cùng luồng cảm biến. Ghi lại mọi lần hai bên lệch lệnh phanh và mọi vật cản chỉ một bên thấy, gom theo lát cắt. Để nói "xác suất sự cố dưới 1 %" ở mức 95 % cần ít nhất 299 tình huống độc lập không lỗi, tính theo *cảnh* chứ không theo khung. Lưu ý shadow mode vẫn là vòng hở với v2 nên không thay thế được mô phỏng phản ứng.
  6. **Phát hành dần:** 2 robot, rồi 5, rồi 20; tự động quay về v1 nếu có va chạm hoặc rớt khung vượt 2 %.
  7. **Khi nào lo về trễ truyền lệnh:** chưa phải bây giờ nếu planner là `PercMLP_plus` và khoảng hở trên 2,5 m. Cần lo khi (a) planner phanh yếu như `PercMLP`, vốn đã mất 18,3 điểm % ở 200 ms; (b) vật cản ló ra dưới khoảng 1,3 m; hoặc (c) tổng trễ thêm từ 0,4 s trở lên, khi vùng thất bại lan tới gap ≈ 2,2 m.

> **Về `safe_policy_action`:** bộ điều khiển luôn phanh như thể vật cản có thể đứng khựng ngay lập tức, trừ trước quãng đi trong lúc trễ và lúc rớt khung, và giữ phanh dưới ngưỡng `hard_brake` khi còn đủ chỗ. Điểm xem trước trên P1/P2 là 100 %. Trên bộ stress **tự dựng** (`stretch/policy_stress.py`, 2560 lượt, seed khác lúc chọn tham số) không có va chạm nào. Em chưa có gói `E1–E5` nên chưa biết điểm chính thức.
