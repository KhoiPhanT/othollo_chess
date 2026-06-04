import time
import heapq
from agents.base import MoveResult
from heuristic import HeuristicEvaluator


class AStarAgent:
    """
    A* Search Agent.
    Kết hợp chi phí thực g(n) + heuristic ước lượng h(n) để tìm nước đi tối ưu.
    - g(n): tổng chi phí nước đi từ gốc (dựa trên position weights)
    - h(n): heuristic đánh giá trạng thái hiện tại (ước lượng "khoảng cách" đến trạng thái tốt)
    Ưu tiên mở rộng các nút có f(n) = g(n) + h(n) thấp nhất.
    """

    def __init__(self, depth=3, heuristic=None):
        self.name = f'A* (Depth {depth})'
        self.type = 'astar'
        self.depth = depth
        self.heuristic = heuristic or HeuristicEvaluator()
        self.nodes_expanded = 0

    def get_move(self, engine, player) -> MoveResult | None:
        start_time = time.perf_counter()
        self.nodes_expanded = 0

        moves = engine.get_valid_moves(player)
        if len(moves) == 0:
            return None

        # A*: priority queue với f(n) = g(n) + h(n)
        pq = []
        counter = 0
        best_scores = {}  # root_move_index -> best leaf score

        for i, (r, c, _) in enumerate(moves):
            clone = engine.clone()
            clone.make_move(r, c, player)
            self.nodes_expanded += 1
            best_scores[i] = float('-inf')

            # g(n) = chi phí nước đi
            g_cost = float(self.heuristic.get_move_cost(r, c))
            # h(n) = ước lượng heuristic (đảo dấu vì score cao = tốt, cost thấp = tốt)
            h_cost = -self.heuristic.evaluate(clone, player) / 100.0
            f_cost = g_cost + h_cost

            if self.depth <= 1 or clone.is_game_over():
                score = self.heuristic.evaluate(clone, player)
                best_scores[i] = max(best_scores[i], score)
            else:
                heapq.heappush(pq, (f_cost, counter, clone, i, 1, g_cost, False))
                counter += 1

        # Duyệt A*: mở rộng node có f(n) thấp nhất
        while pq:
            f, _, state, root_idx, current_depth, g_cost, is_maximizing = heapq.heappop(pq)

            current_player = player if is_maximizing else state.get_opponent(player)
            child_moves = state.get_valid_moves(current_player)

            if len(child_moves) == 0:
                clone = state.clone()
                clone.pass_turn()
                self.nodes_expanded += 1

                if current_depth + 1 >= self.depth or clone.is_game_over():
                    score = self.heuristic.evaluate(clone, player)
                    best_scores[root_idx] = max(best_scores[root_idx], score)
                else:
                    h_new = -self.heuristic.evaluate(clone, player) / 100.0
                    f_new = g_cost + h_new
                    heapq.heappush(pq, (f_new, counter, clone, root_idx, current_depth + 1, g_cost, not is_maximizing))
                    counter += 1
                continue

            for r, c, _ in child_moves:
                clone = state.clone()
                clone.make_move(r, c, current_player)
                self.nodes_expanded += 1

                step_cost = float(self.heuristic.get_move_cost(r, c))
                new_g = g_cost + step_cost
                h_new = -self.heuristic.evaluate(clone, player) / 100.0
                f_new = new_g + h_new

                if current_depth + 1 >= self.depth or clone.is_game_over():
                    score = self.heuristic.evaluate(clone, player)
                    best_scores[root_idx] = max(best_scores[root_idx], score)
                else:
                    heapq.heappush(pq, (f_new, counter, clone, root_idx, current_depth + 1, new_g, not is_maximizing))
                    counter += 1

        # Chọn root move tốt nhất
        best_idx = max(best_scores, key=best_scores.get)
        best_r, best_c, _ = moves[best_idx]
        best_score = best_scores[best_idx]

        execution_time = (time.perf_counter() - start_time) * 1000.0
        return MoveResult(
            row=best_r,
            col=best_c,
            stats={
                'nodesExpanded': self.nodes_expanded,
                'executionTime': execution_time,
                'searchDepth': self.depth,
                'bestScore': best_score,
                'algorithm': 'A*'
            }
        )
