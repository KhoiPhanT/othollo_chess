import math
from engine import BLACK, WHITE, EMPTY, BOARD_SIZE

# Tactical position weights table
POSITION_WEIGHTS = [
    [120, -20,  20,   5,   5,  20, -20, 120],
    [-20, -40,  -5,  -5,  -5,  -5, -40, -20],
    [ 20,  -5,  15,   3,   3,  15,  -5,  20],
    [  5,  -5,   3,   3,   3,   3,  -5,   5],
    [  5,  -5,   3,   3,   3,   3,  -5,   5],
    [ 20,  -5,  15,   3,   3,  15,  -5,  20],
    [-20, -40,  -5,  -5,  -5,  -5, -40, -20],
    [120, -20,  20,   5,   5,  20, -20, 120],
]

CORNERS = [(0, 0), (0, 7), (7, 0), (7, 7)]

ADJACENT_CORNERS = {
    (0, 0): [(0, 1), (1, 0), (1, 1)],
    (0, 7): [(0, 6), (1, 6), (1, 7)],
    (7, 0): [(6, 0), (6, 1), (7, 1)],
    (7, 7): [(6, 6), (6, 7), (7, 6)]
}

class HeuristicEvaluator:
    def __init__(self, weights=None):
        self.weights = weights or {
            'coin_parity': 25,
            'corner': 50,
            'mobility': 15,
            'stability': 10
        }

    def set_weights(self, weights: dict):
        self.weights.update(weights)

    def evaluate(self, engine, player) -> float:
        opponent = engine.get_opponent(player)

        # If game is over, return absolute values
        if engine.is_game_over():
            score = engine.count_pieces()
            my_pieces = score['black'] if player == BLACK else score['white']
            opp_pieces = score['white'] if player == BLACK else score['black']
            if my_pieces > opp_pieces:
                return 100000.0 + (my_pieces - opp_pieces)
            if my_pieces < opp_pieces:
                return -100000.0 - (opp_pieces - my_pieces)
            return 0.0  # Draw

        coin_parity = self.evaluate_coin_parity(engine, player, opponent)
        corner = self.evaluate_corner(engine, player, opponent)
        mobility = self.evaluate_mobility(engine, player, opponent)
        stability = self.evaluate_stability(engine, player, opponent)

        return (
            self.weights['coin_parity'] * coin_parity +
            self.weights['corner'] * corner +
            self.weights['mobility'] * mobility +
            self.weights['stability'] * stability
        )

    def evaluate_coin_parity(self, engine, player, opponent) -> float:
        score = engine.count_pieces()
        my_pieces = score['black'] if player == BLACK else score['white']
        opp_pieces = score['white'] if player == BLACK else score['black']
        total = my_pieces + opp_pieces
        if total == 0:
            return 0.0
        return 100.0 * (my_pieces - opp_pieces) / total

    def evaluate_corner(self, engine, player, opponent) -> float:
        my_corners = 0
        opp_corners = 0

        for r, c in CORNERS:
            if engine.board[r][c] == player:
                my_corners += 1
            elif engine.board[r][c] == opponent:
                opp_corners += 1

        total = my_corners + opp_corners
        if total == 0:
            return 0.0
        return 100.0 * (my_corners - opp_corners) / total

    def evaluate_mobility(self, engine, player, opponent) -> float:
        my_moves = len(engine.get_valid_moves(player))
        opp_moves = len(engine.get_valid_moves(opponent))
        total = my_moves + opp_moves
        if total == 0:
            return 0.0
        return 100.0 * (my_moves - opp_moves) / total

    def evaluate_stability(self, engine, player, opponent) -> float:
        my_stability = 0.0
        opp_stability = 0.0

        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if engine.board[r][c] == EMPTY:
                    continue

                piece = engine.board[r][c]
                stability_score = self._get_position_stability(engine, r, c, piece)

                if piece == player:
                    my_stability += stability_score
                else:
                    opp_stability += stability_score

        total = my_stability + opp_stability
        if total == 0.0:
            return 0.0
        return 100.0 * (my_stability - opp_stability) / total

    def _get_position_stability(self, engine, r, c, player) -> float:
        # Corner -> always stable
        if (r == 0 or r == 7) and (c == 0 or c == 7):
            return 2.0

        # Border -> relatively stable
        if r == 0 or r == 7 or c == 0 or c == 7:
            if self._is_adjacent_to_owned_corner(engine, r, c, player):
                return 1.5
            return 0.5

        # Adjacent to corner -> dangerous if corner is empty
        for corner, adjacents in ADJACENT_CORNERS.items():
            cr, cc = corner
            for ar, ac in adjacents:
                if ar == r and ac == c and engine.board[cr][cc] == EMPTY:
                    return -1.0  # Dangerous!

        return 0.0  # Neutral

    def _is_adjacent_to_owned_corner(self, engine, r, c, player) -> bool:
        for cr, cc in CORNERS:
            if engine.board[cr][cc] == player:
                if abs(r - cr) <= 1 and abs(c - cc) <= 1:
                    return True
        return False

    def quick_move_score(self, row, col) -> float:
        return POSITION_WEIGHTS[row][col]

    def get_move_cost(self, row, col) -> int:
        weight = POSITION_WEIGHTS[row][col]
        # Map: 120 -> cost 1, -40 -> cost 12
        return max(1, math.ceil(10 - (weight / 15.0)))
