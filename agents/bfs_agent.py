import time
from collections import deque
from agents.base import MoveResult
from heuristic import HeuristicEvaluator


class BFSAgent:
    """
    Breadth-First Search Agent.
    Duyệt cây trạng thái game theo chiều rộng (từng tầng) đến giới hạn depth.
    Tại mỗi nút lá, dùng heuristic đánh giá trạng thái.
    Chọn nước đi gốc (root move) dẫn đến trạng thái lá tốt nhất.
    """

    def __init__(self, depth=3, heuristic=None):
        self.name = f'BFS (Depth {depth})'
        self.type = 'bfs'
        self.depth = depth
        self.heuristic = heuristic or HeuristicEvaluator()
        self.nodes_expanded = 0

    def get_move(self, engine, player) -> MoveResult | None:
        start_time = time.perf_counter()
        self.nodes_expanded = 0

        moves = engine.get_valid_moves(player)
        if len(moves) == 0:
            return None

        # BFS: dùng queue (FIFO) để duyệt theo chiều rộng
        # Mỗi node trong queue: (engine_state, root_move_index, current_depth, is_maximizing)
        queue = deque()

        # Khởi tạo tầng đầu tiên: thử tất cả nước đi của player
        best_scores = {}  # root_move_index -> best leaf score found
        for i, (r, c, _) in enumerate(moves):
            clone = engine.clone()
            clone.make_move(r, c, player)
            self.nodes_expanded += 1
            best_scores[i] = float('-inf')

            if self.depth <= 1 or clone.is_game_over():
                score = self.heuristic.evaluate(clone, player)
                best_scores[i] = max(best_scores[i], score)
            else:
                queue.append((clone, i, 1, False))

        # Duyệt BFS theo từng tầng
        while queue:
            state, root_idx, current_depth, is_maximizing = queue.popleft()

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
                    queue.append((clone, root_idx, current_depth + 1, not is_maximizing))
                continue

            for r, c, _ in child_moves:
                clone = state.clone()
                clone.make_move(r, c, current_player)
                self.nodes_expanded += 1

                if current_depth + 1 >= self.depth or clone.is_game_over():
                    score = self.heuristic.evaluate(clone, player)
                    best_scores[root_idx] = max(best_scores[root_idx], score)
                else:
                    queue.append((clone, root_idx, current_depth + 1, not is_maximizing))

        # Chọn root move có best score cao nhất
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
                'algorithm': 'BFS'
            }
        )
