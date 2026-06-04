# Constants
EMPTY = 0
BLACK = 1
WHITE = 2
BOARD_SIZE = 8

# 8 directions for checking: horizontal, vertical, diagonal
DIRECTIONS = [
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1)
]

class OthelloEngine:
    def __init__(self):
        self.board = []
        self.current_player = BLACK
        self.game_over = False
        self.winner = None
        self.move_history = []
        self.pass_count = 0
        self.state_stack = []
        self.init_game()

    def init_game(self):
        self.board = [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.board[3][3] = WHITE
        self.board[3][4] = BLACK
        self.board[4][3] = BLACK
        self.board[4][4] = WHITE
        self.current_player = BLACK
        self.game_over = False
        self.winner = None
        self.move_history = []
        self.pass_count = 0
        self.state_stack = []

    def clone(self):
        copy_engine = OthelloEngine()
        copy_engine.board = [row[:] for row in self.board]
        copy_engine.current_player = self.current_player
        copy_engine.game_over = self.game_over
        copy_engine.winner = self.winner
        copy_engine.pass_count = self.pass_count
        copy_engine.move_history = []  # Do not clone history to save memory during search
        copy_engine.state_stack = []
        return copy_engine

    def get_opponent(self, player):
        return WHITE if player == BLACK else BLACK

    def is_in_bounds(self, r, c):
        return 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE

    def get_flips_in_direction(self, row, col, dr, dc, player):
        opponent = self.get_opponent(player)
        flips = []
        r = row + dr
        c = col + dc

        while self.is_in_bounds(r, c) and self.board[r][c] == opponent:
            flips.append((r, c))
            r += dr
            c += dc

        if len(flips) > 0 and self.is_in_bounds(r, c) and self.board[r][c] == player:
            return flips

        return []

    def get_all_flips(self, row, col, player):
        if self.board[row][col] != EMPTY:
            return []

        all_flips = []
        for dr, dc in DIRECTIONS:
            flips = self.get_flips_in_direction(row, col, dr, dc, player)
            all_flips.extend(flips)
        return all_flips

    def is_valid_move(self, row, col, player):
        if not self.is_in_bounds(row, col) or self.board[row][col] != EMPTY:
            return False
        return len(self.get_all_flips(row, col, player)) > 0

    def get_valid_moves(self, player):
        moves = []
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                flips = self.get_all_flips(r, c, player)
                if len(flips) > 0:
                    moves.append((r, c, flips))
        return moves

    def save_state(self):
        """Save the current state to the stack before making a move"""
        self.state_stack.append({
            'board': [row[:] for row in self.board],
            'current_player': self.current_player,
            'pass_count': self.pass_count,
            'game_over': self.game_over,
            'winner': self.winner,
        })

    def undo(self) -> bool:
        """Undo the last move. Returns True if successful."""
        if not self.state_stack:
            return False
        state = self.state_stack.pop()
        self.board = state['board']
        self.current_player = state['current_player']
        self.pass_count = state['pass_count']
        self.game_over = state['game_over']
        self.winner = state['winner']
        if self.move_history:
            self.move_history.pop()
        return True

    def make_move(self, row, col, player=None):
        if player is None:
            player = self.current_player

        flips = self.get_all_flips(row, col, player)
        if len(flips) == 0:
            return None

        # Automatically save state before move
        self.save_state()

        # Place piece
        self.board[row][col] = player

        # Flip captured pieces
        for r, c in flips:
            self.board[r][c] = player

        # Save history
        self.move_history.append({
            'row': row,
            'col': col,
            'player': player,
            'flips': flips[:],
            'passed': False
        })

        self.pass_count = 0

        # Switch turn
        self._switch_turn()

        return flips

    def pass_turn(self):
        # Automatically save state before pass
        self.save_state()
        self.pass_count += 1
        self.move_history.append({
            'row': -1,
            'col': -1,
            'player': self.current_player,
            'flips': [],
            'passed': True
        })

        if self.pass_count >= 2:
            self._end_game()
        else:
            self._switch_turn()

    def _switch_turn(self):
        self.current_player = self.get_opponent(self.current_player)

        next_moves = self.get_valid_moves(self.current_player)
        if len(next_moves) == 0:
            self.pass_count += 1
            if self.pass_count >= 2:
                self._end_game()
            else:
                self.current_player = self.get_opponent(self.current_player)
                other_moves = self.get_valid_moves(self.current_player)
                if len(other_moves) == 0:
                    self._end_game()

    def _end_game(self):
        self.game_over = True
        score = self.count_pieces()
        if score['black'] > score['white']:
            self.winner = BLACK
        elif score['white'] > score['black']:
            self.winner = WHITE
        else:
            self.winner = 0  # Draw

    def count_pieces(self):
        black = 0
        white = 0
        empty = 0
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                val = self.board[r][c]
                if val == BLACK:
                    black += 1
                elif val == WHITE:
                    white += 1
                else:
                    empty += 1
        return {'black': black, 'white': white, 'empty': empty}

    def is_game_over(self):
        if self.game_over:
            return True

        black_moves = self.get_valid_moves(BLACK)
        white_moves = self.get_valid_moves(WHITE)

        if len(black_moves) == 0 and len(white_moves) == 0:
            self._end_game()
            return True

        pieces = self.count_pieces()
        if pieces['empty'] == 0:
            self._end_game()
            return True

        return False

    def get_winner(self):
        if not self.game_over:
            return None
        return self.winner

    def get_score(self):
        return self.count_pieces()

    def get_board_hash(self):
        return '|'.join(''.join(map(str, row)) for row in self.board) + '|' + str(self.current_player)

    @staticmethod
    def get_player_name(player):
        if player == BLACK:
            return 'Đen'
        if player == WHITE:
            return 'Trắng'
        return 'Hoà'

    @staticmethod
    def coord_to_notation(row, col):
        col_letter = chr(97 + col)
        row_number = row + 1
        return f"{col_letter}{row_number}"
