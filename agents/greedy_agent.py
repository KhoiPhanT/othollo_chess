import time
from agents.base import MoveResult


class GreedyAgent:
    """
    Greedy Agent — chọn nước đi lật được nhiều quân nhất.
    Chiến lược tham lam, chỉ nhìn 1 bước, không tìm kiếm sâu.
    """

    def __init__(self):
        self.name = 'Greedy Agent'
        self.type = 'greedy'

    def get_move(self, engine, player) -> MoveResult | None:
        start_time = time.perf_counter()
        moves = engine.get_valid_moves(player)

        if len(moves) == 0:
            return None

        # Sắp xếp theo số quân lật được, giảm dần
        moves.sort(key=lambda m: len(m[2]), reverse=True)
        best_move = moves[0]
        r, c, flips = best_move

        execution_time = (time.perf_counter() - start_time) * 1000.0
        return MoveResult(
            row=r,
            col=c,
            stats={
                'nodesExpanded': len(moves),
                'executionTime': execution_time,
                'searchDepth': 1,
                'bestScore': float(len(flips)),
                'algorithm': 'Greedy'
            }
        )
