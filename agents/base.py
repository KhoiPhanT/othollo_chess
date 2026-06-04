import time
from dataclasses import dataclass


@dataclass
class MoveResult:
    """Kết quả trả về sau khi AI tính toán nước đi."""
    row: int
    col: int
    stats: dict  # {nodesExpanded, executionTime, searchDepth, bestScore, algorithm}
