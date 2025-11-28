# A_B.py
import numpy as np
import concurrent.futures

transposition_table = {}

def get_legal_moves(board):
    """获取所有合法移动位置（空位）"""
    return list(zip(*np.where(board == 0)))

def make_move(board, move, color):
    """在棋盘上模拟落子并返回新棋盘"""
    new_board = board.copy()
    x, y = move
    new_board[x][y] = 1 if color == 'black' else 2
    return new_board

def check_win(board, x, y):
    """只检查(x, y)四个方向是否有六连，提升效率"""
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    player = board[x][y]
    if player == 0:
        return None
    rows, cols = board.shape
    for dx, dy in directions:
        count = 1
        # 正向
        nx, ny = x + dx, y + dy
        while 0 <= nx < rows and 0 <= ny < cols and board[nx][ny] == player:
            count += 1
            nx += dx
            ny += dy
        # 反向
        nx, ny = x - dx, y - dy
        while 0 <= nx < rows and 0 <= ny < cols and board[nx][ny] == player:
            count += 1
            nx -= dx
            ny -= dy
        if count >= 6:
            return player
    # 平局判断
    if np.all(board != 0):
        return 'Draw'
    return None

def evaluate(board, ai_color):
    """更合理的评估函数，分别评估双方棋型威胁"""
    ai_value = 1 if ai_color == 'black' else 2
    opponent_value = 2 if ai_color == 'black' else 1
    rows, cols = board.shape

    # 棋型分数表（可根据实际调整）
    pattern_scores = {
        'six': 1000000,      # 六连
        'open_five': 100000, # 活五
        'five': 10000,       # 冲五
        'open_four': 5000,   # 活四
        'four': 1000,        # 冲四
        'open_three': 500,   # 活三
        'three': 100,        # 冲三
        'open_two': 50,      # 活二
        'two': 10,           # 冲二
    }
    directions = [(0,1), (1,0), (1,1), (1,-1)]

    def count_patterns(player):
        score = 0
        for x in range(rows):
            for y in range(cols):
                if board[x][y] != player:
                    continue
                for dx, dy in directions:
                    line = []
                    for k in range(-1, 7):  # 检查7格，便于判断两端
                        nx, ny = x + k*dx, y + k*dy
                        if 0 <= nx < rows and 0 <= ny < cols:
                            line.append(board[nx][ny])
                        else:
                            line.append(-1)  # 边界视为阻挡
                    # 六连
                    if line[1:7].count(player) == 6:
                        score += pattern_scores['six']
                    # 活五
                    if line[1:6].count(player) == 5 and line[0] == 0 and line[6] == 0:
                        score += pattern_scores['open_five']
                    # 冲五
                    if line[1:6].count(player) == 5 and (line[0] == 0 or line[6] == 0):
                        score += pattern_scores['five']
                    # 活四
                    if line[1:5].count(player) == 4 and line[0] == 0 and line[5] == 0:
                        score += pattern_scores['open_four']
                    # 冲四
                    if line[1:5].count(player) == 4 and (line[0] == 0 or line[5] == 0):
                        score += pattern_scores['four']
                    # 活三
                    if line[1:4].count(player) == 3 and line[0] == 0 and line[4] == 0:
                        score += pattern_scores['open_three']
                    # 冲三
                    if line[1:4].count(player) == 3 and (line[0] == 0 or line[4] == 0):
                        score += pattern_scores['three']
                    # 活二
                    if line[1:3].count(player) == 2 and line[0] == 0 and line[3] == 0:
                        score += pattern_scores['open_two']
                    # 冲二
                    if line[1:3].count(player) == 2 and (line[0] == 0 or line[3] == 0):
                        score += pattern_scores['two']
        return score

    ai_score = count_patterns(ai_value)
    opponent_score = count_patterns(opponent_value)
    return ai_score - opponent_score

def alphabeta(board, depth, alpha, beta, maximizing_player, ai_color, last_move=None):
    board_key = board.tobytes()
    if (board_key, depth, maximizing_player) in transposition_table:
        return transposition_table[(board_key, depth, maximizing_player)]

    # 只在有落子时检查胜负
    if last_move is not None:
        result = check_win(board, last_move[0], last_move[1])
        if result is not None:
            if result == 'Draw':
                return 0
            elif result == 1:
                return float('inf') if ai_color == 'black' else -float('inf')
            elif result == 2:
                return float('inf') if ai_color == 'white' else -float('inf')
    if depth == 0:
        return evaluate(board, ai_color)

    current_player = ai_color if maximizing_player else ('white' if ai_color == 'black' else 'black')
    legal_moves = get_candidate_moves(board)

    if maximizing_player:
        max_score = -float('inf')
        for move in legal_moves:
            new_board = make_move(board, move, current_player)
            score = alphabeta(new_board, depth-1, alpha, beta, False, ai_color, move)
            max_score = max(max_score, score)
            alpha = max(alpha, max_score)
            if alpha >= beta:
                break
        transposition_table[(board_key, depth, maximizing_player)] = max_score
        return max_score
    else:
        min_score = float('inf')
        for move in legal_moves:
            new_board = make_move(board, move, current_player)
            score = alphabeta(new_board, depth-1, alpha, beta, True, ai_color, move)
            min_score = min(min_score, score)
            beta = min(beta, min_score)
            if alpha >= beta:
                break
        transposition_table[(board_key, depth, maximizing_player)] = min_score
        return min_score

def get_effective_area(board, margin=6):
    """获取有效区域的坐标范围（左上、右下）"""
    xs, ys = np.where(board != 0)
    if len(xs) == 0:
        # 没有棋子，全盘有效
        return 0, board.shape[0]-1, 0, board.shape[1]-1
    min_x, max_x = xs.min(), xs.max()
    min_y, max_y = ys.min(), ys.max()
    min_x = max(min_x - margin, 0)
    max_x = min(max_x + margin, board.shape[0]-1)
    min_y = max(min_y - margin, 0)
    max_y = min(max_y + margin, board.shape[1]-1)
    return min_x, max_x, min_y, max_y

def get_candidate_moves(board, margin=2):
    xs, ys = np.where(board != 0)
    if len(xs) == 0:
        return list(zip(*np.where(board == 0)))
    min_x, max_x = xs.min(), xs.max()
    min_y, max_y = ys.min(), ys.max()
    min_x = max(min_x - margin, 0)
    max_x = min(max_x + margin, board.shape[0]-1)
    min_y = max(min_y - margin, 0)
    max_y = min(max_y + margin, board.shape[1]-1)
    candidates = set()
    for x in range(min_x, max_x+1):
        for y in range(min_y, max_y+1):
            if board[x][y] == 0:
                for dx in range(-1, 2):
                    for dy in range(-1, 2):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < board.shape[0] and 0 <= ny < board.shape[1]:
                            if board[nx][ny] != 0:
                                candidates.add((x, y))
                                break
                    else:
                        continue
                    break
    return list(candidates) if candidates else list(zip(*np.where(board == 0)))

def find_best_move(board, depth, color):
    # 首回合直接下中心
    if np.count_nonzero(board) == 0:
        n, m = board.shape
        return (n // 2, m // 2)
    # 1. 必胜/必堵检测
    win_block = find_win_or_block(board, color)
    if win_block:
        for pos in win_block:
            x, y = pos
            if 0 <= x < board.shape[0] and 0 <= y < board.shape[1] and board[x, y] == 0:
                return (x, y)
    # 2. 正常评估
    legal_moves = get_candidate_moves(board)
    if not legal_moves:
        return None
    def evaluate_move(move):
        new_board = make_move(board, move, color)
        score = alphabeta(new_board, depth-1, -float('inf'), float('inf'), False, color, move)
        return score, move
    with concurrent.futures.ThreadPoolExecutor() as executor:
        results = list(executor.map(evaluate_move, legal_moves))
    return max(results, key=lambda x: x[0])[1]

def find_win_or_block(board, color):
    """
    检查己方必胜、对方绝杀，返回所有需要下的点（如有多个空位需一次性补齐）
    """
    rows, cols = board.shape
    me = 1 if color == 'black' else 2
    opp = 2 if color == 'black' else 1
    directions = [(0,1), (1,0), (1,1), (1,-1)]
    win_points = set()
    block_points = set()

    for x in range(rows):
        for y in range(cols):
            for dx, dy in directions:
                # 检查长度为6的线段
                coords6 = []
                line6 = []
                for k in range(6):
                    nx, ny = x + k*dx, y + k*dy
                    if 0 <= nx < rows and 0 <= ny < cols:
                        line6.append(board[nx][ny])
                        coords6.append((nx, ny))
                    else:
                        break
                if len(line6) == 6:
                    # 己方必胜
                    if 4 <= line6.count(me) <= 6 and line6.count(0) == 6 - line6.count(me):
                        empty_idx = [i for i, v in enumerate(line6) if v == 0]
                        if all(board[coords6[i][0], coords6[i][1]] == 0 for i in empty_idx):
                            win_points.update([coords6[i] for i in empty_idx])
                    # 对方绝杀
                    if 4 <= line6.count(opp) <= 6 and line6.count(0) == 6 - line6.count(opp):
                        empty_idx = [i for i, v in enumerate(line6) if v == 0]
                        if all(board[coords6[i][0], coords6[i][1]] == 0 for i in empty_idx):
                            block_points.update([coords6[i] for i in empty_idx])
                # 检查长度为7的线段（活五等）
                coords7 = []
                line7 = []
                for k in range(7):
                    nx, ny = x + k*dx, y + k*dy
                    if 0 <= nx < rows and 0 <= ny < cols:
                        line7.append(board[nx][ny])
                        coords7.append((nx, ny))
                    else:
                        break
                if len(line7) == 7:
                    # 己方活五，两端空
                    if line7[1:6].count(me) == 5 and line7[0] == 0 and line7[6] == 0:
                        if board[coords7[0][0], coords7[0][1]] == 0:
                            win_points.add(coords7[0])
                        if board[coords7[6][0], coords7[6][1]] == 0:
                            win_points.add(coords7[6])
                    # 对方活五，两端空（重点！）
                    if line7[1:6].count(opp) == 5 and line7[0] == 0 and line7[6] == 0:
                        if board[coords7[0][0], coords7[0][1]] == 0:
                            block_points.add(coords7[0])
                        if board[coords7[6][0], coords7[6][1]] == 0:
                            block_points.add(coords7[6])
    # 优先级：必胜 > 必堵
    if win_points:
        return list(win_points)
    if block_points:
        return list(block_points)
    return None


