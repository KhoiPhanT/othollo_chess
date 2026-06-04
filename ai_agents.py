import random
import time
from dataclasses import dataclass
from engine import BLACK, WHITE, EMPTY
from heuristic import HeuristicEvaluator

@dataclass
class MoveResult:
    row: int
    col: int
    stats: dict  # {nodesExpanded, executionTime, searchDepth, bestScore, algorithm, pruned}

class RandomAgent:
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

        execution_time = (time.perf_counter() - start_time) * 1000.0  # in ms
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

class GreedyAgent:
    def __init__(self):
        self.name = 'Greedy Agent'
        self.type = 'greedy'

    def get_move(self, engine, player) -> MoveResult | None:
        start_time = time.perf_counter()
        moves = engine.get_valid_moves(player)

        if len(moves) == 0:
            return None

        # Sort by flip count descending
        # each move is (row, col, flips)
        moves.sort(key=lambda m: len(m[2]), reverse=True)
        best_move = moves[0]
        r, c, flips = best_move

        execution_time = (time.perf_counter() - start_time) * 1000.0  # in ms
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

class MinimaxAgent:
    def __init__(self, depth=4, heuristic=None):
        self.name = f'Minimax (Depth {depth})'
        self.type = 'minimax'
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

            score = self._minimax(
                clone,
                self.depth - 1,
                False,
                player
            )

            if score > best_score:
                best_score = score
                best_move = (r, c)

        execution_time = (time.perf_counter() - start_time) * 1000.0  # in ms
        return MoveResult(
            row=best_move[0],
            col=best_move[1],
            stats={
                'nodesExpanded': self.nodes_expanded,
                'executionTime': execution_time,
                'searchDepth': self.depth,
                'bestScore': best_score,
                'algorithm': 'Minimax'
            }
        )

    def _minimax(self, engine, depth, is_maximizing, player) -> float:
        self.nodes_expanded += 1

        if depth == 0 or engine.is_game_over():
            return self.heuristic.evaluate(engine, player)

        current_player = player if is_maximizing else engine.get_opponent(player)
        moves = engine.get_valid_moves(current_player)

        if len(moves) == 0:
            # Pass turn in minimax tree search
            clone = engine.clone()
            clone.pass_turn()
            return self._minimax(clone, depth - 1, not is_maximizing, player)

        if is_maximizing:
            max_eval = float('-inf')
            for r, c, _ in moves:
                clone = engine.clone()
                clone.make_move(r, c, current_player)
                eval_score = self._minimax(clone, depth - 1, False, player)
                max_eval = max(max_eval, eval_score)
            return max_eval
        else:
            min_eval = float('inf')
            for r, c, _ in moves:
                clone = engine.clone()
                clone.make_move(r, c, current_player)
                eval_score = self._minimax(clone, depth - 1, True, player)
                min_eval = min(min_eval, eval_score)
            return min_eval

class AlphaBetaAgent:
    def __init__(self, depth=5, heuristic=None):
        self.name = f'Alpha-Beta (Depth {depth})'
        self.type = 'alphabeta'
        self.depth = depth
        self.heuristic = heuristic or HeuristicEvaluator()
        self.nodes_expanded = 0
        self.pruned = 0

    def get_move(self, engine, player) -> MoveResult | None:
        start_time = time.perf_counter()
        self.nodes_expanded = 0
        self.pruned = 0

        moves = engine.get_valid_moves(player)
        if len(moves) == 0:
            return None

        ordered_moves = self._order_moves(moves)

        best_move = None
        best_score = float('-inf')
        alpha = float('-inf')
        beta = float('inf')

        for r, c, _ in ordered_moves:
            clone = engine.clone()
            clone.make_move(r, c, player)

            score = self._alpha_beta(
                clone,
                self.depth - 1,
                alpha,
                beta,
                False,
                player
            )

            if score > best_score:
                best_score = score
                best_move = (r, c)
            alpha = max(alpha, score)

        execution_time = (time.perf_counter() - start_time) * 1000.0  # in ms
        return MoveResult(
            row=best_move[0],
            col=best_move[1],
            stats={
                'nodesExpanded': self.nodes_expanded,
                'executionTime': execution_time,
                'searchDepth': self.depth,
                'bestScore': best_score,
                'pruned': self.pruned,
                'algorithm': 'Alpha-Beta'
            }
        )

    def _alpha_beta(self, engine, depth, alpha, beta, is_maximizing, player) -> float:
        self.nodes_expanded += 1

        if depth == 0 or engine.is_game_over():
            return self.heuristic.evaluate(engine, player)

        current_player = player if is_maximizing else engine.get_opponent(player)
        moves = engine.get_valid_moves(current_player)

        if len(moves) == 0:
            clone = engine.clone()
            clone.pass_turn()
            return self._alpha_beta(clone, depth - 1, alpha, beta, not is_maximizing, player)

        ordered_moves = self._order_moves(moves)

        if is_maximizing:
            max_eval = float('-inf')
            for r, c, _ in ordered_moves:
                clone = engine.clone()
                clone.make_move(r, c, current_player)
                eval_score = self._alpha_beta(clone, depth - 1, alpha, beta, False, player)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    self.pruned += 1
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for r, c, _ in ordered_moves:
                clone = engine.clone()
                clone.make_move(r, c, current_player)
                eval_score = self._alpha_beta(clone, depth - 1, alpha, beta, True, player)
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    self.pruned += 1
                    break
            return min_eval

    def _order_moves(self, moves):
        # Sort moves descending by quick move score
        return sorted(moves, key=lambda m: self.heuristic.quick_move_score(m[0], m[1]), reverse=True)

def create_agent(agent_type: str, **kwargs):
    depth = kwargs.get('depth', 4)
    heuristic = kwargs.get('heuristic', None)

    if agent_type == 'random':
        return RandomAgent()
    elif agent_type == 'greedy':
        return GreedyAgent()
    elif agent_type == 'minimax':
        return MinimaxAgent(depth, heuristic)
    elif agent_type == 'alphabeta':
        return AlphaBetaAgent(depth, heuristic)
    else:
        return RandomAgent()
