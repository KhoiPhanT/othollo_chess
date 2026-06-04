"""
agents/ — Package chứa các thuật toán AI cho game Othello.

Các thuật toán:
    - RandomAgent: Chọn nước đi ngẫu nhiên (baseline)
    - GreedyAgent: Chọn nước lật nhiều quân nhất (tham lam)
    - BFSAgent:    Tìm kiếm theo chiều rộng
    - DFSAgent:    Tìm kiếm theo chiều sâu (depth-limited)
    - UCSAgent:    Tìm kiếm chi phí đồng nhất
    - AStarAgent:  Tìm kiếm A* (g + h)
"""

from agents.base import MoveResult
from agents.random_agent import RandomAgent
from agents.greedy_agent import GreedyAgent
from agents.bfs_agent import BFSAgent
from agents.dfs_agent import DFSAgent
from agents.ucs_agent import UCSAgent
from agents.astar_agent import AStarAgent


def create_agent(agent_type: str, **kwargs):
    """Factory function — tạo agent theo tên thuật toán."""
    depth = kwargs.get('depth', 3)
    heuristic = kwargs.get('heuristic', None)

    agents_map = {
        'random': lambda: RandomAgent(),
        'greedy': lambda: GreedyAgent(),
        'bfs': lambda: BFSAgent(depth, heuristic),
        'dfs': lambda: DFSAgent(depth, heuristic),
        'ucs': lambda: UCSAgent(depth, heuristic),
        'astar': lambda: AStarAgent(depth, heuristic),
    }

    factory = agents_map.get(agent_type, agents_map['random'])
    return factory()


__all__ = [
    'MoveResult',
    'RandomAgent', 'GreedyAgent',
    'BFSAgent', 'DFSAgent', 'UCSAgent', 'AStarAgent',
    'create_agent',
]
