# KẾ HOẠCH DỰ ÁN: OTHELLO AI LABORATORY (PHÒNG THÍ NGHIỆM TRÍ TUỆ NHÂN TẠO CỜ LẬT)

Dự án này hướng tới việc xây dựng một nền tảng web tương tác, trực quan hóa và thử nghiệm các thuật toán trí tuệ nhân tạo (AI) kinh điển thông qua trò chơi cờ lật (Reversi / Othello). Không chỉ là một trò chơi thông thường, dự án đóng vai trò như một phòng thí nghiệm nhỏ giúp người dùng so sánh, tinh chỉnh và hiểu sâu hơn về cách hoạt động của các thuật toán tìm kiếm.

---

## 1. Các chế độ chơi và Bài toán ứng dụng

Dự án sẽ chia làm hai bài toán chính, áp dụng hai nhóm thuật toán AI kinh điển khác nhau:

### 1.1. Chế độ Đối kháng (Adversarial Game Mode)
* **Mô tả:** Người chơi đấu với AI hoặc xem hai AI đấu với nhau (AI vs AI) trên bàn cờ $8 \times 8$.
* **Thuật toán AI áp dụng:**
  * **Minimax (Baseline):** Duyệt toàn bộ cây trạng thái để tìm nước đi tối ưu.
  * **Alpha-Beta Pruning (Tối ưu hóa):** Cắt tỉa các nhánh tìm kiếm không hiệu quả để tăng độ sâu duyệt (đạt tới depth 5-7 thay vì chỉ depth 3-4).
* **Đặc điểm nổi bật:** Khả năng tùy chỉnh chiến thuật AI theo thời gian thực (xem Mục 3).

### 1.2. Chế độ Giải đố & Tối ưu hóa (Puzzle / Single-Agent Mode)
* **Mô tả:** Đưa ra các tình huống cờ tàn (Endgame) hoặc các thế cờ đặc biệt. Nhiệm vụ là tìm ra **chuỗi nước đi ngắn nhất/tối ưu nhất** để đạt được cấu hình mục tiêu (ví dụ: lật toàn bộ một góc bàn cờ hoặc đạt được một số lượng quân mong muốn trong giới hạn lượt đi), giả định đối thủ đi theo các nước đi cố định hoặc ngẫu nhiên.
* **Thuật toán AI áp dụng:**
  * **Uniform Cost Search (UCS):** Tìm kiếm với chi phí đường đi dựa trên giá trị của các ô cờ (ô góc có chi phí thấp, ô sát góc có chi phí cao).
  * **A\* Search:** Kết hợp hàm heuristic để hướng luồng tìm kiếm nhanh hơn về phía trạng thái mục tiêu.

---

## 2. Thiết kế Hàm Đánh giá Heuristic Đa yếu tố

Để tác tử AI trong chế độ đối kháng chơi thông minh hơn, hàm đánh giá trạng thái $H(s)$ sẽ là sự kết hợp tuyến tính của 4 chỉ số chiến thuật quan trọng:

$$H(s) = w_1 \cdot \text{CoinParity}(s) + w_2 \cdot \text{Corner}(s) + w_3 \cdot \text{Mobility}(s) + w_4 \cdot \text{Stability}(s)$$

Trong đó:
1. **Coin Parity (Chênh lệch quân số):** Hiệu số lượng quân giữa ta và đối thủ. Quan trọng ở giai đoạn cờ tàn.
2. **Corner Occupancy (Kiếm soát góc):** Chiếm giữ 4 ô góc (vị trí bất khả xâm phạm, không thể bị lật lại).
3. **Mobility (Tính cơ động):** Số lượng nước đi hợp lệ tiếp theo của ta so với đối thủ. Hạn chế nước đi của đối thủ là chiến thuật cốt lõi ở trung cuộc.
4. **Stability (Độ ổn định):** Đánh giá các vị trí an toàn ở biên và các quân cờ không thể bị đối thủ lật lại trong tương lai.

---

## 3. Điểm nhấn Sáng tạo & Trải nghiệm Trực quan (WOW Factors)

Để dự án trở nên độc đáo và đạt tính tương tác cao nhất, giao diện sẽ tích hợp 3 mô-đun trực quan hóa:

### 3.1. Bảng điều chỉnh Trọng số Heuristic thời gian thực (Live Heuristic Sliders)
* Cung cấp các thanh trượt cho người dùng tự cấu hình bộ trọng số $[w_1, w_2, w_3, w_4]$ của AI ngay trong trận đấu.
* Người dùng có thể tạo ra các "tính cách" AI khác nhau:
  * *AI Tham lam (Greedy Agent):* Tập trung tối đa vào Coin Parity.
  * *AI Chiến lược (Strategic Agent):* Tập trung vào kiểm soát góc và tính cơ động.
  * *AI Phòng thủ (Defensive Agent):* Tập trung vào tính ổn định của quân cờ.

### 3.2. Bản đồ nhiệt Heuristic (Heuristic Heatmap Grid)
* Khi đến lượt AI, giao diện có chế độ hiển thị điểm số dự kiến cho từng ô đi hợp lệ trên bàn cờ.
* Giúp người dùng hiểu được "tư duy" của AI: Tại sao nó lại chọn ô này mà không chọn ô khác?

### 3.3. Bảng phân tích hiệu năng thuật toán (AI Debugger Panel)
* Hiển thị biểu đồ và số liệu thống kê sau mỗi nước đi của AI:
  * **Thời gian tính toán (Execution Time):** Tính bằng mili-giây.
  * **Số lượng nút đã duyệt (Nodes Expanded):** So sánh trực quan sự chênh lệch khổng lồ giữa Minimax thuần và Minimax + Alpha-Beta.
  * **Độ sâu tìm kiếm thực tế (Search Depth).**

---

## 4. Công nghệ triển khai

* **Ngôn ngữ:** HTML5, Vanilla CSS, và Vanilla JavaScript (ES6+).
* **Kiến trúc:** Phát triển theo dạng Single Page Application (SPA), chạy trực tiếp trên trình duyệt mà không cần cài đặt môi trường backend phức tạp.
* **Thư viện bổ trợ (nếu có):** 
  * [Chart.js](https://www.chartjs.org/) (nhúng qua CDN) để vẽ biểu đồ so sánh hiệu năng thuật toán.
  * Google Fonts (Inter hoặc Outfit) để tạo typography hiện đại.
* **Phong cách giao diện (Design System):**
  * Giao diện tối hiện đại (Modern Dark Theme) kết hợp hiệu ứng kính (Glassmorphism).
  * Hiệu ứng chuyển động (CSS Transitions) mượt mà khi quân cờ lật (3D flip effect).

---

## 5. Các bước triển khai tiếp theo

1. **Giai đoạn 1: Xây dựng Game Engine Core**
   * Định nghĩa cấu trúc bàn cờ Othello, các hàm kiểm tra nước đi hợp lệ, lật quân và kiểm tra trạng thái kết thúc.
2. **Giai đoạn 2: Phát triển Tác tử AI Đối kháng**
   * Cài đặt thuật toán Minimax và Alpha-Beta Pruning.
   * Xây dựng hàm Heuristic và tích hợp cơ chế nhận trọng số động từ UI.
3. **Giai đoạn 3: Phát triển Module Giải đố**
   * Thiết kế một số màn chơi đố (Puzzle challenges).
   * Cài đặt thuật toán UCS và A* Search để giải đố.
4. **Giai đoạn 4: Thiết kế Giao diện & Trực quan hóa**
   * Thiết kế layout HTML/CSS Glassmorphism đáp ứng (responsive).
   * Tích hợp Live Sliders, Heuristic Heatmap, và biểu đồ so sánh Node.
5. **Giai đoạn 5: Đánh giá thực nghiệm và Viết báo cáo**
   * Thực hiện các trận đấu giả lập để thu thập số liệu tỷ lệ thắng (Win rate).
   * Tổng hợp kết quả và vẽ đồ thị trực quan hóa hiệu suất.
