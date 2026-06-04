# ĐỀ XUẤT DỰ ÁN CUỐI KỲ: TỐI ƯU HÓA TÁC TỬ TRÍ TUỆ NHÂN TẠO TRONG TRÒ CHƠI CỜ LẬT (REVERSI)

## 1. Bối cảnh và Giới thiệu bài toán (Reversi là gì?)
**Reversi (hay Othello)** là một trò chơi cờ chiến thuật kinh điển dành cho hai người chơi, diễn ra trên một bàn cờ kích thước $8 \times 8$. 
* **Luật chơi cơ bản:** Mỗi người chơi đại diện cho một màu quân cờ (Đen hoặc Trắng). Nước đi hợp lệ là việc đặt một quân cờ của mình lên bàn sao cho nó "kẹp" ít nhất một quân của đối phương giữa quân vừa đặt và một quân khác của mình đã có sẵn trên bàn (theo hàng ngang, dọc, hoặc chéo). Tất cả các quân bị kẹp sẽ bị lật sang màu của người vừa đi. Trò chơi kết thúc khi bàn cờ kín chỗ hoặc không ai còn nước đi hợp lệ. Người có nhiều quân cờ cùng màu nhất sẽ chiến thắng.
* **Đặc tính bài toán:** Reversi là một bài toán **thông tin hoàn hảo (perfect information)** nhưng có không gian trạng thái cực kỳ lớn (ước tính khoảng $10^{28}$ trạng thái) và hệ số phân nhánh trung bình cao. Điều này khiến nó trở thành môi trường hoàn hảo để thử nghiệm, so sánh và đánh giá hiệu năng của các thuật toán Trí tuệ nhân tạo cơ bản.

## 2. Mục tiêu dự án
Dự án không chỉ dừng lại ở việc tạo ra một AI biết chơi cờ, mà tập trung vào việc **nghiên cứu, cài đặt và so sánh độ hiệu quả** của các chiến lược không gian trạng thái (State-space Search) và tìm kiếm đối kháng (Adversarial Search).

Cụ thể, hệ thống sẽ được xây dựng để:
1. Đánh giá tính khả thi của **UCS** và **A*** trong việc giải quyết các thế cờ tàn (Endgame puzzles) hoặc tìm chuỗi nước đi tối ưu khi giả định mô hình hành vi đối thủ.
2. Xây dựng tác tử thực chiến dựa trên thuật toán **Minimax** kết hợp **Cắt tỉa Alpha-Beta**.
3. Thiết kế và tinh chỉnh một hàm đánh giá (Heuristic) toàn diện, không chỉ đếm số quân mà còn xét đến vị trí chiến lược.

## 3. Ý tưởng tiếp cận thuật toán (Core Approach)
Để giải quyết bài toán, dự án sẽ triển khai 2 nhóm thuật toán chính, phục vụ cho 2 mục đích khác nhau:

### 3.1. Nhóm 1: Tìm kiếm trong không gian trạng thái (Single-Agent & Puzzle Solving)
Trong cờ lật thực chiến, đối thủ luôn tìm cách ngăn cản ta. Tuy nhiên, để đưa các thuật toán kinh điển vào dự án một cách sáng tạo, nhóm sẽ xây dựng một module "Giải đố" (Puzzle mode) – ví dụ: *Tìm số bước ngắn nhất để lật toàn bộ một cụm quân của đối thủ, giả định đối thủ chơi theo một chiến thuật ngẫu nhiên hoặc cố định.*
* **Uniform Cost Search (UCS):** Được sử dụng để làm baseline tìm kiếm đường đi (chuỗi nước đi). Chi phí (Cost) của mỗi bước đi sẽ được gắn trọng số dựa trên độ nguy hiểm của vị trí đặt quân (Ví dụ: đặt vào ô sát góc có cost rất cao, đặt vào góc có cost thấp). 
* **A* Search (A-Star):** Nâng cấp từ UCS để giải quyết bài toán nhanh hơn. Hàm $f(n) = g(n) + h(n)$. 
  * $g(n)$: Tổng chi phí di chuyển tích lũy (như UCS).
  * $h(n)$: Hàm Heuristic ước lượng khoảng cách (hoặc độ chênh lệch) từ trạng thái hiện tại đến cấu hình chiến thắng mục tiêu.

### 3.2. Nhóm 2: Tìm kiếm đối kháng (Adversarial Search - Thực chiến)
Đây là động cơ (Engine) chính để AI thi đấu với người hoặc AI khác.
* **Minimax:** Thuật toán duyệt cây trò chơi gốc, giúp AI chọn nước đi tối đa hóa lợi ích của mình và tối thiểu hóa lợi ích của đối thủ.
* **Cắt tỉa Alpha-Beta (Alpha-Beta Pruning):** Nâng cấp bắt buộc cho Minimax để loại bỏ các nhánh cây không cần thiết, giúp AI có thể tính toán sâu hơn (Depth 4 đến 6) trong thời gian cho phép (dưới 3 giây/nước đi).

## 4. Điểm sáng tạo: Thiết kế hàm Đánh giá (Heuristic Evaluation)
*Yếu tố quyết định để AI "thông minh" và đạt điểm cao trong môn học không nằm ở bản thân thuật toán (vì ai cũng có thể code Minimax), mà nằm ở việc thiết kế hàm Heuristic $h(n)$ để đánh giá các trạng thái chưa kết thúc.*

Dự án sẽ không sử dụng chiến thuật "tham lam" (chỉ lật nhiều quân nhất có thể ở mỗi bước), mà thiết kế Heuristic kết hợp 4 trọng số (Weights):
1. **Coin Parity (Lợi thế quân số):** Chỉ được ưu tiên ở giai đoạn cuối game (Endgame).
2. **Corner Captured (Kiểm soát góc):** Gắn điểm cực lớn cho 4 ô góc vì chiếm được góc là chiếm được vị trí không thể bị lật lại (Stable coins).
3. **Mobility (Tính cơ động):** Tối đa hóa số lượng nước đi hợp lệ của AI và thu hẹp không gian di chuyển của đối thủ. (Đây là yếu tố quyết định thắng thua ở giữa game - Midgame).
4. **Stability (Tính ổn định):** Đánh giá các vị trí bám biên an toàn.

## 5. Phương pháp Đánh giá Thực nghiệm (Evaluation Metrics)
Để chứng minh kết quả dự án có cơ sở khoa học và định lượng rõ ràng trong báo cáo, nhóm sẽ thực hiện các phép đo sau:
1. **Hiệu suất thuật toán:** So sánh số lượng nút (Nodes expanded) và thời gian thực thi (Execution time) giữa:
   * UCS và A* trong bài toán giải đố.
   * Minimax thuần túy và Minimax có Cắt tỉa Alpha-Beta ở cùng một độ sâu $d$.
2. **Thử nghiệm đối kháng (Win Rate):** Tổ chức các trận đấu giả lập (100 trận) giữa các phiên bản AI:
   * Random Agent vs. Minimax (Đánh giá cơ bản).
   * Greedy Agent (Chỉ thích ăn nhiều quân) vs. Alpha-Beta + Heuristic góc/cơ động (Chứng minh Heuristic hiệu quả).
