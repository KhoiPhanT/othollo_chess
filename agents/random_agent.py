import random
import time
from agents.base import MoveResult


class RandomAgent:
    """
    Random Agent — chọn nước đi ngẫu nhiên.
    Dùng làm baseline để so sánh với các thuật toán khác.
    """

    def __init__(self):
        self.name = 'Random Agent'
        self.type = 'random'

    def get_move(self, engine, player) -> MoveResult | None:
        start_time = time.perf_counter()
        moves = engine.get_valid_moves(player)

        if len(moves) == 0:
            return None

        move = random.choice(moves)
        r, c, _ = move

        execution_time = (time.perf_counter() - start_time) * 1000.0
        return MoveResult(
            row=r,
            col=c,
            stats={
                'nodesExpanded': 1,
                'executionTime': execution_time,
                'searchDepth': 0,
                'bestScore': 0.0,
                'algorithm': 'Random'
            }
        )
