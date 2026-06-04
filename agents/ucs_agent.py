import time
import heapq
from agents.base import MoveResult
from heuristic import HeuristicEvaluator


class UCSAgent:
    """
    Uniform Cost Search Agent.
    Tìm nước đi tối ưu bằng cách mở rộng các nút theo chi phí tăng dần.
    Chi phí mỗi nước đi dựa trên position weights (vị trí chiến lược).
    Ưu tiên khám phá các nước đi ở vị trí có giá trị cao (chi phí thấp).
    """

    def __init__(self, depth=3, heuristic=None):
        self.name = f'UCS (Depth {depth})'
        self.type = 'ucs'
        self.depth = depth
        self.heuristic = heuristic or HeuristicEvaluator()
        self.nodes_expanded = 0

    def get_move(self, engine, player) -> MoveResult | None:
        start_time = time.perf_counter()
        self.nodes_expanded = 0

        moves = engine.get_valid_moves(player)
        if len(moves) == 0:
            return None

        # UCS: dùng priority queue, ưu tiên chi phí thấp nhất
        pq = []
        counter = 0
        best_scores = {}  # root_move_index -> best leaf score

        for i, (r, c, _) in enumerate(moves):
            clone = engine.clone()
            clone.make_move(r, c, player)
            self.nodes_expanded += 1
            best_scores[i] = float('-inf')

            move_cost = self.heuristic.get_move_cost(r, c)

            if self.depth <= 1 or clone.is_game_over():
                score = self.heuristic.evaluate(clone, player)
                best_scores[i] = max(best_scores[i], score)
            else:
                heapq.heappush(pq, (move_cost, counter, clone, i, 1, False))
                counter += 1

        # Duyệt UCS: luôn mở rộng node có chi phí thấp nhất trước
        while pq:
            cost, _, state, root_idx, current_depth, is_maximizing = heapq.heappop(pq)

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
                    heapq.heappush(pq, (cost, counter, clone, root_idx, current_depth + 1, not is_maximizing))
                    counter += 1
                continue

            for r, c, _ in child_moves:
                clone = state.clone()
                clone.make_move(r, c, current_player)
                self.nodes_expanded += 1

                step_cost = self.heuristic.get_move_cost(r, c)
                new_cost = cost + step_cost

                if current_depth + 1 >= self.depth or clone.is_game_over():
                    score = self.heuristic.evaluate(clone, player)
                    best_scores[root_idx] = max(best_scores[root_idx], score)
                else:
                    heapq.heappush(pq, (new_cost, counter, clone, root_idx, current_depth + 1, not is_maximizing))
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
                'algorithm': 'UCS'
            }
        )
