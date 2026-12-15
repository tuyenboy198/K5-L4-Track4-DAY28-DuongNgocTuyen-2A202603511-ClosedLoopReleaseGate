# Phản tư và khai báo sử dụng AI · Lab Day 28 (Buổi 13)

## 1. Khai báo sử dụng công cụ AI

- Công cụ đã dùng (ghi `Không sử dụng` nếu tự làm hoàn toàn): **Claude Code** (trợ lý lập trình dạng agent của Anthropic, model Claude Opus 5.5), chạy trực tiếp trên máy và repo của em.
- Mục đích sử dụng:
  - Claude Code đã đọc đề, cài các hàm trong 5 tệp `starter/`, sửa 4 lỗi `B1`–`B4`, thiết kế `safe_policy_action`, viết 3 script trong `stretch/`, chạy `run.py all` / `evaluate.py`, và soạn `REPORT.md`, `STRETCH.md` cùng tệp này. Mức này vượt quá "tra cứu và giải thích" mà `RULES.md` nêu, nên em khai báo rõ.
  - 5 dự đoán ở mục 1 của `REPORT.md` cũng do AI soạn. Chúng được commit (`CP0: predictions`) **trước** khi cài hàm và chạy pipeline, và không sửa lại sau đó. Tuy nhiên AI đã đọc toàn bộ tài liệu và mã nguồn (gồm số tham chiếu trong `BENCHMARK.md`) trước khi dự đoán, nên đây không phải dự đoán hoàn toàn "mù".
  - Em chịu trách nhiệm đọc hiểu mã trong `starter/` và số liệu trong báo cáo để trả lời vấn đáp.

## 2. Kiểm chứng độc lập

1. **Test và máy chấm công khai:** `pytest tests` đạt 26/26, `python evaluate.py` đạt 70/70 trên P1, P2. Phần 15 điểm thử thách mở trong số này chỉ là điểm xem trước; điểm chính thức chấm trên gói `E1–E5` mà em chưa có.
2. **Kiểm chứng `B1` bằng cách tách nhóm khung:** 42/300 khung vượt 33,3 ms (trung bình 42,1 ms), 258 khung còn lại trung bình 24,6 ms. Ghép lại đúng 27,07 ms và 14,0 %, khớp `cp1_replay.json`.
3. **Kiểm chứng nút thắt `perception` bằng đường khác Oracle:** đếm trực tiếp từng lượt trượt. Với `PercMLP_plus` + `det-v2`, 24 lượt trượt trùng khớp 24 lượt bị bỏ sót vật cản, và không có lượt nào trượt khi đã thấy vật cản. Với `v2_monolith` là 24 lượt do bỏ sót cộng 7 lượt do planner.
4. **Kiểm chứng độ phủ của khoảng tin cậy** (`stretch/cluster_bootstrap.py`): sinh dữ liệu có tỷ lệ đúng biết trước là 85 %. Khi các lượt trong cảnh tương quan mạnh (ICC 0,7), khoảng Wilson "95 %" chỉ chứa giá trị đúng 79 % số lần, còn bootstrap theo cụm là 91 %.
5. **Những chỗ AI sai và cách phát hiện:**
   - *Dự đoán 5 sai:* AI cho rằng DAgger làm L2 vòng hở tăng. Số đo cho thấy giảm (0,949 → 0,663 m). Tách sai số theo cửa sổ có/không có vật phía trước mới thấy `PercMLP` đi quá người lái 1,09 m.
   - *Dự đoán 2 sai về độ lớn:* AI đoán `EgoMLP` đâm trên 80 %, thực tế 13,3 %, vì quên thói quen giảm tốc mà mô hình học được.
   - *Bản đầu của `safe_policy_action` kém hơn cả luật cũ:* trên bộ stress tự dựng, bản đầu đạt 0,82 so với 0,93 của `SafeRule`, và va chạm 22,5 % ở nhóm khắc nghiệt nhất, vì tin vào `obs_v_lead` trong khi vật cản có thể đứng khựng. Tìm kiếm ngẫu nhiên 351 bộ tham số cho thấy cả 8 bộ tốt nhất đều bỏ qua `obs_v_lead`. Kiểm tra đối chứng: giữ nguyên bản đầu, chỉ đổi đúng điểm này thì va chạm ở nhóm đó giảm từ 22,5 % về 0 %. Bản cuối đạt 0,995 trên seed chưa dùng để chọn tham số.
6. **Chỗ tài liệu lab không khớp dữ liệu của em:** README nói `PercMLP` có L2 thấp hơn `SafeRule` (đo được ngược lại), và tiêu đề in sẵn trên `fig_cp4_oracle_latency.png` nói "lợi thế đảo chiều ở 200 ms" trong khi đường cong phẳng. Em báo cáo theo số đo.
