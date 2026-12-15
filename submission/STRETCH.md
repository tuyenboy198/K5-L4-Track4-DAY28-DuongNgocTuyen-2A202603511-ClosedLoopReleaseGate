# Phần mở rộng (Stretch) · Lab Day 28 · MSHV 2A202603511

Chạy từ thư mục gốc repo, sau `python run.py gen-data`. Kết quả ghi trong `stretch/`, không đụng `results/`.

```bash
python stretch/cluster_bootstrap.py   # ST1 -> stretch/st1_cluster_bootstrap.json
python stretch/cem_hunter.py          # ST2 -> stretch/st2_cem_hunter.json
python stretch/policy_stress.py       # kiểm tra thêm safe_policy_action -> stretch/policy_stress.json
```

## ST1 · Bootstrap theo cụm cảnh

**Cách làm.** Gom 60 kịch bản thành 15 cụm × 4 lượt theo hai cách: `cluster_id` có sẵn trong dữ liệu, và cụm "cảnh tương đồng" (cùng lát cắt, khoảng hở gần nhau). Cách thứ hai cần thiết vì `cluster_id` được gán theo thứ tự, không phản ánh cảnh giống nhau. Cả hai loại bootstrap dùng lại `scene_cluster_bootstrap_ci` của CP4 với 2000 lần lấy mẫu.

| Cấu hình | Thành công | Bootstrap theo lượt | Theo cụm `cluster_id` | Theo cụm cảnh tương đồng | ICC (tương đồng) |
|---|---|---|---|---|---|
| `v1` | 85,0 % | [75,0; 93,3] | [71,7; 95,0] (rộng ×1,27) | [71,7; 96,7] (×1,36) | 0,28 |
| `v2_monolith` | 48,3 % | [36,7; 61,7] | [33,3; 63,3] (×1,20) | [28,3; 68,3] (×1,60) | 0,47 |
| `v2_dagger_only` | 60,0 % | [48,3; 71,7] | [43,3; 75,0] (×1,36) | [36,7; 81,7] (×1,93) | 0,69 |
| `v2_staged_patch` | 98,3 % | [95,0; 100] | [95,0; 100] (×1,00) | [95,0; 100] (×1,00) | 0,00 |

**Khoảng nào đúng hơn?** Dữ liệu lab không cho biết tỷ lệ thật, nên em mô phỏng 400 bộ dữ liệu (15 cảnh × 4 lượt, tỷ lệ thật 85 %) và đếm số lần khoảng "95 %" chứa giá trị thật:

| ICC trong cảnh | Wilson | Bootstrap theo lượt | Bootstrap theo cụm |
|---|---|---|---|
| 0,0 (độc lập) | 94,5 % | 94,5 % | 92,8 % |
| 0,3 | 85,5 % | 83,3 % | 90,8 % |
| 0,7 | 79,0 % | 76,0 % | 91,3 % |

**Nhận xét.**

- Khi các lượt trong cảnh tương quan, Wilson và bootstrap theo lượt quá tự tin: khoảng "95 %" sai khoảng 1 trong 5 lần ở ICC 0,7. Bootstrap theo cụm đỡ hơn nhiều nhưng vẫn chưa tới 95 %, vì 15 cụm là ít.
- Khi các lượt thật sự độc lập, bootstrap theo cụm không có lợi (92,8 % so với 94,5 %).
- `v2_staged_patch` chỉ trượt 1/60 nên bootstrap suy biến: cả hai loại cho [95; 100], hẹp hơn Wilson [91,1; 99,7]. Với tỷ lệ sát 100 %, cổng `R4` dùng cận dưới Wilson là hợp lý hơn.

## ST2 · Săn kịch bản thất bại bằng CEM

**Cách làm.** Tìm `(v_init, gap_cut, extra_delay_s)` khiến `PercMLP_plus` va chạm hoặc có `min_ttc < 0,4 s`, với `v_init` 1,4–2,0 m/s và `gap_cut` 1,0–3,4 m. Ngân sách 120 lượt = 6 vòng × 20 mẫu; vòng đầu lấy đều, các vòng sau lấy theo phân phối Gauss khớp với nhóm nguy hiểm nhất. Ngưỡng chọn nhóm này không hạ dưới 0,4 s để CEM phủ cả vùng lỗi thay vì co về một góc. Số liệu là trung bình 50 seed.

| Dải trễ thêm | Chỉ số (trên 120 lượt) | CEM | Monte Carlo đều | Lưới đều 4×6×5 |
|---|---|---|---|---|
| 0–0,2 s | Số thất bại | **56,9** | 6,2 | 17 |
| 0–0,2 s | Số va chạm | **8,0** | 0,4 | 6 |
| 0–0,2 s | Tỷ lệ lần chạy thấy ít nhất 1 va chạm | **90 %** | 30 % | – |
| 0–0,2 s | Số lượt tới thất bại đầu tiên / thứ 10 | 15,6 / **57,2** | 18,3 / ≥ 118 | – |
| 0–0,8 s | Số thất bại | **91,8** | 39,2 | 47 |
| 0–0,8 s | Số va chạm | **74,7** | 23,9 | 30 |

**Biên thất bại CEM tìm được** (khoảng hở lớn nhất còn lỗi, gộp 50 seed):

| Trễ thêm | Còn `min_ttc < 0,4 s` tới gap | Còn va chạm tới gap |
|---|---|---|
| 0–0,05 s | 1,06 m | không thấy |
| 0,10–0,15 s | 1,23 m | 1,02 m |
| 0,15–0,20 s | 1,31 m | 1,10 m |
| 0,2–0,4 s | 1,67 m | 1,40 m |
| 0,4–0,6 s | 2,22 m | 1,87 m |
| 0,6–0,8 s | 3,40 m (mép dải tìm) | 2,59 m |

**Nhận xét.**

- CEM hiệu quả khi lỗi hiếm: ở dải 0–0,2 s nó tìm được nhiều thất bại gấp 9,2 lần Monte Carlo và gấp 3,3 lần lưới đều. Mốc "nhanh gấp 5 lần lưới đều" của đề **không đạt** trên thước đo này, một phần vì lưới đều có sẵn các điểm nằm đúng mép `gap = 1,0 m`, nơi nguy hiểm nhất.
- Khi lỗi phổ biến (0–0,8 s, gần 1/3 không gian), lợi thế chỉ còn 2,3 lần. CEM cũng không giúp tìm lỗi *đầu tiên* nhanh hơn rõ rệt, vì vòng đầu vẫn là lấy mẫu đều.
- Trễ **có** ảnh hưởng ngay trong dải 0–0,2 s, nhưng chỉ ở khoảng hở dưới khoảng 1,3 m. Lưới CP3 bắt đầu từ 1,4 m và `R6` thử ở 2,58–3,31 m nên cả hai không thấy được. Đề xuất: thêm cột `gap` 1,0 và 1,2 m vào lưới của cổng.

## Kiểm tra thêm · `safe_policy_action` dưới tải khắc nghiệt

Bộ stress này **do em tự dựng** theo mô tả trong docstring, không phải gói `E1–E5`. Mỗi nhóm 320 lượt, 4 seed khác seed dùng khi chọn tham số. Số trong bảng là tỷ lệ điểm theo công thức của `evaluate.py`:

| Nhóm | `safe_policy_action` | `SafeRule` | `PercMLP_plus` |
|---|---|---|---|
| Cơ bản | 1,000 | 0,925 | 1,000 |
| Đường ướt | 1,000 | 1,000 | 1,000 |
| Trễ 0,15–0,30 s + nhiễu | 1,000 | 0,859 | 1,000 |
| Rớt khung 15–50 % | 1,000 | 0,925 | 1,000 |
| Dừng đột ngột | 1,000 | 0,959 | 1,000 |
| Hành lang dài 14–16,5 m | 1,000 | 0,853 | 0,963 |
| Tổ hợp | 1,000 | 1,000 | 0,971 |
| Cực đoan (tổ hợp + phanh còn 50–65 %) | 0,963 | 0,888 | 0,492 (va chạm 7,8 %) |
| **Trung bình** | **0,995** | 0,926 | 0,928 |

`safe_policy_action` không va chạm lượt nào trong 2560 lượt. Thay đổi từng tham số quanh giá trị đã chọn (ví dụ `_SIGHT_M` 1,4–2,5 m) chỉ làm điểm trung bình dao động 0,991–0,997, nên kết quả không phụ thuộc vào một bộ số may mắn. Giới hạn: nếu gói thật có vật cản ló ra dưới khoảng 1,2 m trên đường ướt với trễ 0,3 s thì không planner nào dừng kịp từ tốc độ hành trình, và bộ điều khiển này cũng sẽ va chạm.
