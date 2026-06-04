import time
from agents.base import MoveResult
from heuristic import HeuristicEvaluator


class DFSAgent:
    """
    Depth-First Search Agent (Depth-Limited).
    Duyệt cây trạng thái game theo chiều sâu với giới hạn depth.
    Dùng đệ quy, đào sâu vào từng nhánh rồi quay lui (backtracking).
    Đánh giá heuristic tại nút lá, chọn nước đi gốc tốt nhất.
    """

    def __init__(self, depth=3, heuristic=None):
        self.name = f'DFS (Depth {depth})'
        self.type = 'dfs'
        self.depth = depth
        self.heuristic = heuristic or HeuristicEvaluator()
        self.nodes_expanded = 0

    def get_move(self, engine, player) -> MoveResult | None:
        start_time = time.perf_counter()
        self.nodes_expanded = 0

        moves = engine.get_valid_moves(player)
        if len(moves) == 0:
            return None

        best_move = None
        best_score = float('-inf')

        for r, c, _ in moves:
            clone = engine.clone()
            clone.make_move(r, c, player)
            self.nodes_expanded += 1

            score = self._dfs(clone, self.depth - 1, False, player)

            if score > best_score:
                best_score = score
                best_move = (r, c)

        execution_time = (time.perf_counter() - start_time) * 1000.0
        return MoveResult(
            row=best_move[0],
            col=best_move[1],
            stats={
                'nodesExpanded': self.nodes_expanded,
                'executionTime': execution_time,
                'searchDepth': self.depth,
                'bestScore': best_score,
                'algorithm': 'DFS'
            }
        )

    def _dfs(self, engine, depth, is_maximizing, player) -> float:
        """Đệ quy DFS với depth limit — đào sâu vào từng nhánh."""
        self.nodes_expanded += 1

        if depth == 0 or engine.is_game_over():
            return self.heuristic.evaluate(engine, player)

        current_player = player if is_maximizing else engine.get_opponent(player)
        moves = engine.get_valid_moves(current_player)

        if len(moves) == 0:
            clone = engine.clone()
            clone.pass_turn()
            return self._dfs(clone, depth - 1, not is_maximizing, player)

        if is_maximizing:
            max_eval = float('-inf')
            for r, c, _ in moves:
                clone = engine.clone()
                clone.make_move(r, c, current_player)
                eval_score = self._dfs(clone, depth - 1, False, player)
                max_eval = max(max_eval, eval_score)
            return max_eval
        else:
            min_eval = float('inf')
            for r, c, _ in moves:
                clone = engine.clone()
                clone.make_move(r, c, current_player)
                eval_score = self._dfs(clone, depth - 1, True, player)
                min_eval = min(min_eval, eval_score)
            return min_eval
