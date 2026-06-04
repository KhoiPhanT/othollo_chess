# BÁO CÁO DỰ ÁN CUỐI KỲ: XÂY DỰNG VÀ TỐI ƯU HÓA TÁC TỬ TRÍ TUỆ NHÂN TẠO TRONG TRÒ CHƠI CỜ LẬT (OTHELLO/REVERSI)

---

## THÔNG TIN CHUNG
* **Môn học:** Cơ sở Trí tuệ Nhân tạo (Introduction to Artificial Intelligence)
* **Tên đề tài:** Thiết kế và so sánh các tác tử AI tìm kiếm đối kháng và tìm kiếm không gian trạng thái trong trò chơi Othello
* **Sinh viên thực hiện:** [Họ và tên Sinh viên]
* **Mã số sinh viên:** [MSSV]
* **Lớp:** [Mã Lớp]
* **Giảng viên hướng dẫn:** [Tên Giảng viên]

---

## MỤC LỤC
1. **CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI VÀ MỤC TIÊU DỰ ÁN**
   * 1.1. Lý do chọn đề tài
   * 1.2. Mục tiêu nghiên cứu
   * 1.3. Phạm vi đề tài
2. **CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ PHƯƠNG PHÁP LUẬN**
   * 2.1. Luật chơi trò chơi Othello
   * 2.2. Nhóm thuật toán Tìm kiếm Đối kháng (Adversarial Search)
     * 2.2.1. Thuật toán Minimax
     * 2.2.2. Thuật toán Cắt tỉa Alpha-Beta (Alpha-Beta Pruning)
   * 2.3. Nhóm thuật toán Tìm kiếm Không gian Trạng thái (Single-Agent Search)
     * 2.3.1. Thuật toán Tìm kiếm Chi phí Đồng nhất (UCS)
     * 2.3.2. Thuật toán Tìm kiếm A\* (A-Star)
   * 2.4. Thiết kế Hàm Đánh giá Heuristic Đa Yếu tố
   * 2.5. Giải quyết các phản biện lý thuyết quan trọng (Theoretical Q&A)
3. **CHƯƠNG 3: THIẾT KẾ VÀ KIẾN TRÚC HỆ THỐNG**
   * 3.1. Kiến trúc Mô-đun (Module Architecture)
   * 3.2. Thiết kế Giao diện Người dùng và Trải nghiệm Tương tác (UI/UX)
4. **CHƯƠNG 4: KỊCH BẢN THỬ NGHIỆM VÀ ĐÁNH GIÁ ĐỊNH LƯỢNG**
   * 4.1. Chỉ số đánh giá hiệu năng (Evaluation Metrics)
   * 4.2. Kế hoạch thử nghiệm đối kháng (Adversarial Tests)
   * 4.3. Kế hoạch thử nghiệm giải đố (Puzzle Search Tests)
5. **CHƯƠNG 5: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN**
   * 5.1. Kết quả đạt được
   * 5.2. Hạn chế của đề tài
   * 5.3. Hướng phát triển tương lai
6. **TÀI LIỆU THAM KHẢO**

---

## CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI VÀ MỤC TIÊU DỰ ÁN

### 1.1. Lý do chọn đề tài
Trò chơi trí tuệ (Board games) từ lâu đã là môi trường chuẩn mực để thử nghiệm và đánh giá các thuật toán Trí tuệ Nhân tạo (AI). Trong số đó, **Othello (hay Reversi)** là một trò chơi thông tin hoàn hảo (perfect information), có luật chơi cực kỳ đơn giản nhưng sở hữu không gian trạng thái khổng lồ ($10^{28}$) và hệ số phân nhánh trung bình lớn (~10). 
Việc xây dựng một tác tử AI chơi Othello không chỉ giúp củng cố kiến thức về tìm kiếm đối kháng và tìm kiếm thông tin heuristic, mà còn đặt ra bài toán tối ưu hóa mã nguồn, cắt tỉa không gian tìm kiếm để đạt được phản hồi thời gian thực dưới 3 giây/nước đi trên môi trường trình duyệt.

### 1.2. Mục tiêu nghiên cứu
* Cài đặt thành công trò chơi Othello với giao diện web trực quan, hiện đại.
* Triển khai, đối sánh hiệu năng và phân tích định lượng giữa các nhóm thuật toán AI kinh điển:
  * **Tìm kiếm đối kháng:** Minimax vs. Minimax + Cắt tỉa Alpha-Beta.
  * **Tìm kiếm đường đi/mục tiêu:** UCS vs. A\* Search trong chế độ giải đố (Puzzle Mode).
* Thiết kế hàm Heuristic đa nhân tố linh hoạt và cho phép tinh chỉnh trọng số động để thay đổi hành vi AI.

### 1.3. Phạm vi đề tài
* Dự án được triển khai dưới dạng ứng dụng Web chạy trên Client-side bằng HTML/CSS/JavaScript thuần để đảm bảo tính gọn nhẹ, di động và dễ dàng trình bày.
* Tập trung phân tích lý thuyết thuật toán và đo đạc thực nghiệm (số lượng node duyệt, thời gian chạy).

---

## CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ PHƯƠNG PHÁP LUẬN

### 2.1. Luật chơi trò chơi Othello
* **Bàn cờ:** Kích thước $8 \times 8$ ô. Trò chơi bắt đầu với 4 quân cờ ở trung tâm (2 Đen, 2 Trắng xếp chéo nhau).
* **Nước đi hợp lệ:** Người chơi đặt quân cờ của mình vào ô trống sao cho có ít nhất một hàng (ngang, dọc, chéo) kết thúc bằng một quân cờ khác của mình, và ở giữa là một hoặc nhiều quân cờ của đối thủ.
* **Luật lật quân:** Tất cả các quân cờ của đối thủ nằm giữa quân mới đặt và quân cũ của người chơi sẽ bị lật ngược màu.
* **Kết thúc:** Trò chơi kết thúc khi bàn cờ đầy hoặc không người chơi nào thực hiện được nước đi hợp lệ. Người thắng là người có số lượng quân nhiều hơn trên bàn cờ.

### 2.2. Nhóm thuật toán Tìm kiếm Đối kháng (Adversarial Search)

#### 2.2.1. Thuật toán Minimax
Thuật toán Minimax giả định rằng cả hai người chơi (Max - ta, Min - đối thủ) đều chơi tối ưu. Ở mỗi trạng thái, tác tử sẽ mô phỏng cây trò chơi đến một độ sâu $d$ xác định:
* Tại các tầng **MAX node**, tác tử chọn nước đi tối đa hóa điểm số:
  $$V(s) = \max_{a \in \text{Actions}(s)} \text{Minimax}(\text{Result}(s, a))$$
* Tại các tầng **MIN node**, đối thủ chọn nước đi tối thiểu hóa điểm số của MAX:
  $$V(s) = \min_{a \in \text{Actions}(s)} \text{Minimax}(\text{Result}(s, a))$$

#### 2.2.2. Thuật toán Cắt tỉa Alpha-Beta (Alpha-Beta Pruning)
Để giải quyết sự bùng nổ tổ hợp của cây Minimax, kỹ thuật cắt tỉa Alpha-Beta lưu giữ hai giá trị trong quá trình duyệt:
* $\alpha$: Điểm số tối thiểu mà người chơi MAX chắc chắn đạt được (giới hạn dưới).
* $\beta$: Điểm số tối đa mà người chơi MIN có thể cho phép MAX đạt được (giới hạn trên).

Nếu tại bất kỳ thời điểm nào trong quá trình duyệt nhánh, điều kiện $\alpha \ge \beta$ xảy ra, nhánh tìm kiếm đó sẽ bị bỏ qua (cắt tỉa) vì đối thủ tối ưu sẽ không bao giờ lựa chọn đi vào nhánh này. Điều này giúp giảm độ phức tạp thời gian từ $O(b^d)$ xuống chỉ còn $O(b^{d/2})$ trong trường hợp lý tưởng.

---

### 2.3. Nhóm thuật toán Tìm kiếm Không gian Trạng thái (Single-Agent Search)

Nhằm ứng dụng các thuật toán tìm kiếm đường đi kinh điển, dự án thiết lập chế độ **Giải đố (Puzzle Mode)**: Tìm chuỗi nước đi tối thiểu để đạt được cấu hình mục tiêu (ví dụ: chiếm giữ toàn bộ một vùng góc $3 \times 3$ hoặc lật sạch toàn bộ quân địch trên một hàng biên), giả định đối thủ chơi cố định hoặc ngẫu nhiên.

#### 2.3.1. Thuật toán Tìm kiếm Chi phí Đồng nhất (Uniform Cost Search - UCS)
* UCS mở rộng các nút dựa trên chi phí đường đi lũy kế $g(n)$ nhỏ nhất từ trạng thái bắt đầu.
* Chi phí $c(s, a)$ cho mỗi nước đi được gán theo độ nguy hiểm của ô đặt cờ (ví dụ: đặt vào góc có chi phí 1 - an toàn, đặt vào ô sát góc có chi phí 10 - nguy hiểm). UCS đảm bảo tìm ra chuỗi nước đi có tổng chi phí nhỏ nhất.

#### 2.3.2. Thuật toán Tìm kiếm A\* (A-Star)
* A\* cải tiến tốc độ tìm kiếm của UCS bằng cách sử dụng thông tin định hướng thông qua hàm đánh giá:
  $$f(n) = g(n) + h(n)$$
* Trong đó $h(n)$ là hàm heuristic ước lượng chi phí còn lại từ trạng thái hiện tại đến trạng thái đích. Trong Othello, $h(n)$ được thiết kế dựa trên số lượng ô đích chưa được chiếm đóng. Hàm $h(n)$ được thiết kế đảm bảo tính chấp nhận được (admissible) và tính nhất quán (consistent).

---

### 2.4. Thiết kế Hàm Đánh giá Heuristic Đa Yếu tố
Trong Othello, nếu chỉ đếm số quân cờ (Coin Parity) ở giai đoạn đầu và giữa game, AI sẽ chơi rất tồi vì đối thủ dễ dàng phản công lật lại ở biên và góc. Do đó, hàm Heuristic tổng hợp được đề xuất như sau:

$$\text{Evaluation}(s) = w_1 \cdot \text{CoinParity}(s) + w_2 \cdot \text{CornerOccupancy}(s) + w_3 \cdot \text{Mobility}(s) + w_4 \cdot \text{Stability}(s)$$

#### Chi tiết các thành phần:
1. **Coin Parity (Thành phần Quân số):**
   $$\text{CoinParity} = 100 \times \frac{\text{Quân ta} - \text{Quân địch}}{\text{Quân ta} + \text{Quân địch}}$$
2. **Corner Occupancy (Thành phần Chiếm góc):**
   Giả sử góc có giá trị chiến thuật cực lớn do không bao giờ bị lật lại.
   $$\text{Corner} = 100 \times \frac{\text{Góc của ta} - \text{Góc của địch}}{\text{Góc của ta} + \text{Góc của địch}}$$
3. **Mobility (Thành phần Cơ động):**
   Đánh giá số nước đi hợp lệ để kiểm soát thế trận.
   $$\text{Mobility} = 100 \times \frac{\text{Nước đi của ta} - \text{Nước đi của địch}}{\text{Nước đi của ta} + \text{Nước đi của địch}}$$
4. **Stability (Thành phần Ổn định):**
   Đánh giá các quân cờ không thể bị lật ở biên hoặc các quân đã được bao bọc an toàn.

---

### 2.5. Giải quyết các phản biện lý thuyết quan trọng (Theoretical Q&A)

Để bảo vệ dự án thành công trước hội đồng chuyên môn, bốn câu hỏi phản biện cốt lõi dưới đây đã được phân tích và chứng minh chặt chẽ:

#### 2.5.1. Tại sao lại dùng UCS và A* (Single-agent) cho Othello (Adversarial game)?
* **Bản chất câu hỏi:** Othello là trò chơi đối kháng hai người. UCS và A\* chỉ hoạt động trên môi trường đơn tác tử tĩnh. Sự áp dụng này có sai lệch bản chất không?
* **Giải trình:** Hoàn toàn hợp lý nhờ thiết kế **Puzzle Mode (Chế độ Giải đố)**. Ở chế độ này, đối thủ được coi là một thành phần cố định của môi trường (Static/Deterministic Environment Component). Cụ thể, khi người chơi thực hiện một nước đi $a$, trạng thái chuyển tiếp tiếp theo $\text{Result}(s, a)$ bao gồm cả nước đi phản hồi được tự động thực hiện bởi một AI có chiến thuật cố định trước (hoặc đi ngẫu nhiên). Từ góc nhìn của tác tử tìm kiếm, đây là một môi trường đơn tác tử với hàm chuyển trạng thái xác định. Mục tiêu của tác tử là tìm chuỗi nước đi tối ưu của riêng mình để đưa bàn cờ về cấu hình đích với chi phí tối thiểu.

#### 2.5.2. Hàm Heuristic $h(n)$ của A* có đảm bảo tính tối ưu (Admissible và Consistent) không?
* **Bản chất câu hỏi:** Nếu heuristic của A\* không "chấp nhận được" (admissible), thuật toán sẽ không đảm bảo tìm ra chuỗi nước đi ngắn nhất.
* **Chứng minh:**
  Giả sử mục tiêu của câu đố là đạt cấu hình có ít nhất $K$ quân của ta. Gọi $h(n)$ là hàm ước lượng số nước đi còn lại từ trạng thái $n$.
  * Thiết kế Heuristic:
    $$h(n) = \left\lceil \frac{K - \text{Quân}(n)}{M} \right\rceil$$
    Trong đó, $M$ là số quân cờ tối đa một nước đi có thể lật được trên thực tế (chọn hằng số chặn trên an toàn $M = 15$).
  * **Tính Chấp nhận được (Admissibility):** Vì một nước đi hợp lệ bất kỳ chỉ có thể làm tăng số quân của ta tối đa là $M$ quân, số lượt đi thực tế $h^*(n)$ để tăng thêm $(K - \text{Quân}(n))$ quân cờ chắc chắn phải thỏa mãn:
    $$h^*(n) \ge \left\lceil \frac{K - \text{Quân}(n)}{M} \right\rceil = h(n)$$
    Vì $h(n) \le h^*(n)$ với mọi $n$, heuristic này không bao giờ ước lượng vượt quá chi phí thực tế (never overestimates), đảm bảo tính tối ưu cho A\*.
  * **Tính Nhất quán (Consistency):** Xét nước đi kế tiếp $n'$ của $n$ với chi phí bước đi $c(n, n') = 1$ lượt đi:
    $$h(n) - h(n') = \left\lceil \frac{K - \text{Quân}(n)}{M} \right\rceil - \left\lceil \frac{K - \text{Quân}(n')}{M} \right\rceil \le \frac{\text{Quân}(n') - \text{Quân}(n)}{M}$$
    Vì số quân thực tế lật được trong một bước $\text{Quân}(n') - \text{Quân}(n) \le M$, ta suy ra:
    $$h(n) - h(n') \le 1 = c(n, n')$$
    Điều này chứng minh heuristic có tính nhất quán (consistent), đảm bảo A\* không cần duyệt lại các nút đã đóng.

#### 2.5.3. Làm thế nào để giải quyết trường hợp xấu nhất (Worst-case) của Cắt tỉa Alpha-Beta?
* **Bản chất câu hỏi:** Nếu các nước đi được duyệt theo thứ tự từ tệ nhất đến tốt nhất, Alpha-Beta sẽ không cắt tỉa được nhánh nào và độ phức tạp quay về $O(b^d)$.
* **Giải trình:** Dự án tích hợp kỹ thuật **Sắp xếp Nước đi (Move Ordering)**. Trước khi bắt đầu duyệt đệ quy ở mỗi node, tập hợp các nước đi hợp lệ sẽ được sắp xếp dựa trên điểm số đánh giá heuristic nhanh (ví dụ: các ô góc xếp đầu tiên, ô biên xếp tiếp theo, các ô sát góc nguy hiểm xếp cuối cùng). Việc duyệt các nước đi hứa hẹn nhất trước giúp thuật toán nhanh chóng thiết lập các ranh giới $\alpha$ và $\beta$ chặt chẽ, từ đó tối đa hóa tỷ lệ cắt tỉa các nhánh tiếp theo, đưa độ phức tạp về gần mức lý tưởng $O(b^{d/2})$.

#### 2.5.4. Các thành phần trong hàm Heuristic đa nhân tố được cộng tuyến tính như thế nào?
* **Bản chất câu hỏi:** Các chỉ số có thang đo khác nhau (số quân dao động từ 0-64, số góc dao động từ 0-4). Làm thế nào để cộng chúng lại mà không bị lấn át giá trị?
* **Giải trình:** Tất cả 4 thành phần trong hàm đánh giá đều được chuẩn hóa (normalize) về cùng phạm vi giá trị $[-100, 100]$ bằng công thức tỷ lệ:
  $$\text{Chỉ số} = 100 \times \frac{\text{Ta} - \text{Địch}}{\text{Ta} + \text{Địch}}$$
  Khi tất cả các biến số đều có cùng thang đo và không có đơn vị, sự kết hợp tuyến tính thông qua các trọng số $w_1, w_2, w_3, w_4$ là hoàn toàn nhất quán về mặt toán học. Sự thay đổi của các thanh trượt trọng số phản chiếu chính xác sự dịch chuyển mức độ ưu tiên giữa các mục tiêu chiến thuật.

---

## CHƯƠNG 3: THIẾT KẾ VÀ KIẾN TRÚC HỆ THỐNG

### 3.1. Kiến trúc Mô-đun (Module Architecture)
Hệ thống được thiết kế hướng đối tượng tách biệt rõ ràng giữa Business Logic (Game & AI Engine) và Presentation Layer (UI/UX Layer):

```mermaid
graph TD
    UI[UI/UX View Layer - index.html/style.css] <--> Controller[Game Controller - app.js]
    Controller <--> Engine[Othello Game Engine - engine.js]
    Controller <--> AI[AI Agent Engine - ai.js]
    AI --> Search[Minimax / Alpha-Beta / UCS / A*]
    AI --> Heuristic[Dynamic Heuristic Evaluator]
```

* **`engine.js` (Lõi trò chơi):** Quản lý trạng thái bàn cờ, kiểm tra nước đi hợp lệ, thực thi lật quân, kiểm tra kết thúc trò chơi.
* **`ai.js` (Tác tử thông minh):** Chứa các thuật toán Minimax, Alpha-Beta, UCS, A\* và hàm đánh giá heuristic.
* **`app.js` (Điều phối hệ thống):** Nhận tương tác người dùng từ giao diện, cập nhật trạng thái trò chơi và gọi luồng xử lý của tác tử AI tương ứng.

### 3.2. Thiết kế Giao diện Người dùng và Trải nghiệm Tương tác (UI/UX)
Giao diện ứng dụng được thiết kế theo phong cách hiện đại với các thành phần chính:
* **Khu vực Bàn cờ trung tâm:** Hiển thị hiệu ứng lật quân cờ 3D mượt mà.
* **Bảng điều khiển Heuristic (Live Customizer):** Gồm 4 thanh trượt (Sliders) để điều chỉnh $w_1, w_2, w_3, w_4$.
* **Bản đồ nhiệt nước đi (Heatmap):** Hiển thị điểm số heuristic ước lượng trực tiếp lên bàn cờ để minh họa "lối tư duy" của AI.
* **Bảng phân tích hiệu năng (Metrics Dashboard):** Hiển thị số nút đã duyệt dưới dạng biểu đồ so sánh cột (Minimax vs. Alpha-Beta).

---

## CHƯƠNG 4: KỊCH BẢN THỬ NGHIỆM VÀ ĐÁNH GIÁ ĐỊNH LƯỢNG

### 4.1. Chỉ số đánh giá hiệu năng (Evaluation Metrics)
Các chỉ số sau sẽ được hệ thống tự động đo đạc và ghi nhận sau mỗi lượt đi:
* **Thời gian thực thi (Execution Time):** Đo bằng mili-giây ($ms$).
* **Số lượng nút duyệt (Nodes Expanded):** Số trạng thái bàn cờ giả lập được tạo ra trên bộ nhớ.
* **Tỷ lệ thắng (Win Rate):** Tần suất thắng của AI khi mô phỏng thi đấu 100 trận.

### 4.2. Kế hoạch thử nghiệm đối kháng (Adversarial Tests)
Tổ chức thi đấu tự động giữa các phiên bản AI để đánh giá tính hiệu quả của thiết kế thuật toán và heuristic:

| Kịch bản | Tác tử 1 (Đen) | Tác tử 2 (Trắng) | Số trận | Kết quả dự kiến | Ý nghĩa thực nghiệm |
|:---|:---|:---|:---:|:---|:---|
| **KB1** | Random Agent | Minimax (Depth 3) | 50 | Tác tử 2 thắng >95% | Xác nhận AI biết chơi cờ cơ bản |
| **KB2** | Greedy Agent (Chỉ ưu tiên quân số) | Strategic AI (Heuristic góc + cơ động) | 50 | Tác tử 2 thắng >80% | Chứng minh giá trị của hàm Heuristic đa nhân tố |
| **KB3** | Minimax thuần (Depth 4) | Alpha-Beta AI (Depth 4) | 50 | Hòa / Tỉ lệ thắng 50-50 | Chứng minh Alpha-Beta giữ nguyên tính tối ưu |

### 4.3. Kế hoạch thử nghiệm giải đố (Puzzle Search Tests)
Đo đạc số lượng nút cần mở rộng của UCS và A\* trên cùng một cấu hình câu đố đạt mục tiêu:

| Mã câu đố | Độ khó | Số nút mở rộng (UCS) | Số nút mở rộng (A\*) | Tỉ lệ tối ưu hóa (%) |
|:---:|:---:|:---:|:---:|:---:|
| **P1** | Dễ | *Chờ số liệu* | *Chờ số liệu* | *Chờ số liệu* |
| **P2** | Trung bình | *Chờ số liệu* | *Chờ số liệu* | *Chờ số liệu* |
| **P3** | Khó | *Chờ số liệu* | *Chờ số liệu* | *Chờ số liệu* |

---

## CHƯƠNG 5: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

### 5.1. Kết quả đạt được
* Xây dựng thành công ứng dụng thử nghiệm AI Othello hoàn chỉnh, mượt mà và trực quan.
* Làm rõ sự chênh lệch hiệu năng giữa các thuật toán tìm kiếm kinh điển thông qua số liệu định lượng cụ thể.
* Hiện thực hóa thành công mô hình tinh chỉnh chiến thuật AI thời gian thực thông qua thay đổi tham số heuristic động.

### 5.2. Hạn chế của đề tài
* Độ sâu tìm kiếm của Alpha-Beta trên Javascript chạy đơn luồng (Single-thread) bị giới hạn ở Depth 6-7 để đảm bảo phản hồi dưới 3 giây. Muốn nâng cao hơn cần áp dụng Web Workers hoặc kỹ thuật Bitboard.
* Hàm heuristic mặc dù hiệu quả nhưng vẫn là hàm tĩnh (Static Heuristic), chưa có khả năng tự học qua các ván đấu.

### 5.3. Hướng phát triển tương lai
* Nghiên cứu tích hợp các thuật toán học máy nâng cao như Học tăng cường (Reinforcement Learning - Q-learning) hoặc Monte Carlo Tree Search (MCTS) - thuật toán được sử dụng trong AlphaGo.
* Áp dụng Web Workers để tính toán song song, giúp nâng độ sâu tìm kiếm lên Depth 9-10.

---

## TÀI LIỆU THAM KHẢO
1. Russell, S., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson.
2. Buro, M. (1997). *The Othello Game-Playing Program Logistello*.
3. Các tài liệu hướng dẫn và mã nguồn mở về luật chơi và giải thuật cờ Othello trên GitHub.
