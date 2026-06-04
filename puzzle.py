import heapq
import time
import math
from engine import OthelloEngine, BLACK, WHITE, EMPTY, BOARD_SIZE
from heuristic import HeuristicEvaluator

class PriorityQueue:
    """Min-heap wrapper using heapq"""
    def __init__(self):
        self.heap = []
        self.counter = 0

    def push(self, priority, data):
        heapq.heappush(self.heap, (priority, self.counter, data))
        self.counter += 1

    def pop(self):
        if self.is_empty():
            return None
        priority, counter, data = heapq.heappop(self.heap)
        return priority, data

    def is_empty(self) -> bool:
        return len(self.heap) == 0

    def size(self) -> int:
        return len(self.heap)


# 3 puzzle setup functions and goal tests
def setup_p1(engine: OthelloEngine):
    engine.board = [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 2, 0, 0, 0, 0],
        [0, 0, 2, 2, 1, 0, 0, 0],
        [0, 0, 1, 1, 2, 1, 0, 0],
        [0, 0, 1, 1, 1, 2, 0, 0],
        [0, 0, 0, 1, 2, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0]
    ]
    engine.current_player = BLACK

def goal_test_p1(engine: OthelloEngine, player: int) -> bool:
    corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
    return any(engine.board[r][c] == player for r, c in corners)

def setup_p2(engine: OthelloEngine):
    engine.board = [
        [0, 0, 1, 1, 1, 1, 0, 0],
        [0, 1, 1, 1, 2, 2, 0, 0],
        [0, 1, 2, 1, 2, 1, 0, 0],
        [0, 2, 1, 1, 2, 2, 1, 0],
        [0, 1, 2, 2, 1, 1, 2, 0],
        [0, 0, 1, 2, 1, 2, 0, 0],
        [0, 0, 0, 1, 2, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0]
    ]
    engine.current_player = BLACK

def goal_test_p2(engine: OthelloEngine, player: int) -> bool:
    score = engine.count_pieces()
    my_pieces = score['black'] if player == BLACK else score['white']
    return my_pieces >= 35

def setup_p3(engine: OthelloEngine):
    engine.board = [
        [1, 0, 2, 1, 2, 0, 0, 0],
        [2, 1, 1, 2, 1, 2, 0, 0],
        [1, 2, 1, 1, 2, 1, 0, 0],
        [2, 1, 2, 1, 1, 2, 1, 0],
        [1, 2, 1, 2, 1, 2, 0, 0],
        [0, 1, 2, 1, 2, 0, 0, 0],
        [0, 0, 1, 2, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0]
    ]
    engine.current_player = BLACK

def goal_test_p3(engine: OthelloEngine, player: int) -> bool:
    count = sum(1 for c in range(BOARD_SIZE) if engine.board[0][c] == player)
    return count >= 6

PUZZLES = [
    {
        'id': 'P1',
        'name': 'Corner Capture',
        'description': 'Chiếm ít nhất 1 ô góc trong giới hạn nước đi',
        'difficulty': 'Dễ',
        'difficultyLevel': 1,
        'setup': setup_p1,
        'goalTest': goal_test_p1,
        'maxMoves': 8,
        'player': BLACK
    },
    {
        'id': 'P2',
        'name': 'Domination',
        'description': 'Đạt ít nhất 35 quân trên bàn cờ',
        'difficulty': 'Trung bình',
        'difficultyLevel': 2,
        'setup': setup_p2,
        'goalTest': goal_test_p2,
        'maxMoves': 10,
        'player': BLACK
    },
    {
        'id': 'P3',
        'name': 'Edge Control',
        'description': 'Chiếm trọn hàng biên trên (row 0) với ít nhất 6 quân',
        'difficulty': 'Khó',
        'difficultyLevel': 3,
        'setup': setup_p3,
        'goalTest': goal_test_p3,
        'maxMoves': 12,
        'player': BLACK
    }
]

class PuzzleSolver:
    def __init__(self):
        self.heuristic = HeuristicEvaluator()

    def solve_ucs(self, puzzle: dict) -> dict:
        start_time = time.perf_counter()
        nodes_expanded = 0
        max_nodes = 50000

        initial_engine = OthelloEngine()
        puzzle['setup'](initial_engine)
        player = puzzle['player']

        frontier = PriorityQueue()
        explored = set()

        # Priority is the cost
        frontier.push(0.0, {
            'engine': initial_engine,
            'cost': 0.0,
            'path': [],
            'moveCount': 0
        })

        while not frontier.is_empty() and nodes_expanded < max_nodes:
            priority, node_data = frontier.pop()
            engine = node_data['engine']
            cost = node_data['cost']
            path = node_data['path']
            move_count = node_data['moveCount']
            nodes_expanded += 1

            if puzzle['goalTest'](engine, player):
                execution_time = (time.perf_counter() - start_time) * 1000.0  # in ms
                return {
                    'solution': path,
                    'stats': {
                        'nodesExpanded': nodes_expanded,
                        'executionTime': execution_time,
                        'pathCost': cost,
                        'solutionLength': len(path),
                        'algorithm': 'UCS',
                        'found': True
                    }
                }

            if move_count >= puzzle['maxMoves']:
                continue

            state_key = engine.get_board_hash()
            if state_key in explored:
                continue
            explored.add(state_key)

            moves = engine.get_valid_moves(player)

            for r, c, _ in moves:
                clone = engine.clone()
                clone.make_move(r, c, player)

                # Opponent plays automatically (Greedy strategy)
                opponent = clone.get_opponent(player)
                opp_moves = clone.get_valid_moves(opponent)
                if len(opp_moves) > 0:
                    opp_moves.sort(key=lambda m: len(m[2]), reverse=True)
                    clone.make_move(opp_moves[0][0], opp_moves[0][1], opponent)

                step_cost = float(self.heuristic.get_move_cost(r, c))
                new_cost = cost + step_cost

                frontier.push(new_cost, {
                    'engine': clone,
                    'cost': new_cost,
                    'path': path + [{
                        'row': r,
                        'col': c,
                        'notation': OthelloEngine.coord_to_notation(r, c)
                    }],
                    'moveCount': move_count + 1
                })

        execution_time = (time.perf_counter() - start_time) * 1000.0  # in ms
        return {
            'solution': None,
            'stats': {
                'nodesExpanded': nodes_expanded,
                'executionTime': execution_time,
                'pathCost': float('inf'),
                'solutionLength': 0,
                'algorithm': 'UCS',
                'found': False
            }
        }

    def solve_astar(self, puzzle: dict) -> dict:
        start_time = time.perf_counter()
        nodes_expanded = 0
        max_nodes = 50000

        initial_engine = OthelloEngine()
        puzzle['setup'](initial_engine)
        player = puzzle['player']

        frontier = PriorityQueue()
        explored = set()

        initial_h = self._puzzle_heuristic(initial_engine, puzzle, player)

        frontier.push(0.0 + initial_h, {
            'engine': initial_engine,
            'gCost': 0.0,
            'path': [],
            'moveCount': 0
        })

        while not frontier.is_empty() and nodes_expanded < max_nodes:
            priority, node_data = frontier.pop()
            engine = node_data['engine']
            g_cost = node_data['gCost']
            path = node_data['path']
            move_count = node_data['moveCount']
            nodes_expanded += 1

            if puzzle['goalTest'](engine, player):
                execution_time = (time.perf_counter() - start_time) * 1000.0  # in ms
                return {
                    'solution': path,
                    'stats': {
                        'nodesExpanded': nodes_expanded,
                        'executionTime': execution_time,
                        'pathCost': g_cost,
                        'solutionLength': len(path),
                        'algorithm': 'A*',
                        'found': True
                    }
                }

            if move_count >= puzzle['maxMoves']:
                continue

            state_key = engine.get_board_hash()
            if state_key in explored:
                continue
            explored.add(state_key)

            moves = engine.get_valid_moves(player)

            for r, c, _ in moves:
                clone = engine.clone()
                clone.make_move(r, c, player)

                # Opponent plays automatically (Greedy strategy)
                opponent = clone.get_opponent(player)
                opp_moves = clone.get_valid_moves(opponent)
                if len(opp_moves) > 0:
                    opp_moves.sort(key=lambda m: len(m[2]), reverse=True)
                    clone.make_move(opp_moves[0][0], opp_moves[0][1], opponent)

                step_cost = float(self.heuristic.get_move_cost(r, c))
                new_g_cost = g_cost + step_cost
                h_cost = self._puzzle_heuristic(clone, puzzle, player)
                f_cost = new_g_cost + h_cost

                frontier.push(f_cost, {
                    'engine': clone,
                    'gCost': new_g_cost,
                    'path': path + [{
                        'row': r,
                        'col': c,
                        'notation': OthelloEngine.coord_to_notation(r, c)
                    }],
                    'moveCount': move_count + 1
                })

        execution_time = (time.perf_counter() - start_time) * 1000.0  # in ms
        return {
            'solution': None,
            'stats': {
                'nodesExpanded': nodes_expanded,
                'executionTime': execution_time,
                'pathCost': float('inf'),
                'solutionLength': 0,
                'algorithm': 'A*',
                'found': False
            }
        }

    def _puzzle_heuristic(self, engine: OthelloEngine, puzzle: dict, player: int) -> float:
        M = 15.0  # Max pieces that can be flipped in one move

        puzzle_id = puzzle['id']
        if puzzle_id == 'P1':
            corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
            has_corner = any(engine.board[r][c] == player for r, c in corners)
            return 0.0 if has_corner else 1.0
        elif puzzle_id == 'P2':
            score = engine.count_pieces()
            my_pieces = score['black'] if player == BLACK else score['white']
            target = 35
            if my_pieces >= target:
                return 0.0
            return math.ceil((target - my_pieces) / M)
        elif puzzle_id == 'P3':
            edge_count = sum(1 for c in range(BOARD_SIZE) if engine.board[0][c] == player)
            target = 6
            if edge_count >= target:
                return 0.0
            return math.ceil((target - edge_count) / M)
        else:
            return 0.0
