import numpy as np

def get_legal_moves(board):
    """获取所有合法移动位置（空位）"""
    return list(zip(*np.where(board == 0)))

def make_move(board, move, color):
    """在棋盘上模拟落子并返回新棋盘"""
    new_board = board.copy()
    x, y = move
    new_board[x][y] = 1 if color == 'black' else 2
    return new_board

def check_win(board):
    """检查是否有玩家获胜或平局"""
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    rows, cols = board.shape
    for i in range(rows):
        for j in range(cols):
            if board[i][j] == 0:
                continue
            for dx, dy in directions:
                try:
                    if all(board[i + k*dx][j + k*dy] == board[i][j] for k in range(6)):
                        return board[i][j]
                except IndexError:
                    continue
    if np.all(board != 0):
        return 'Draw'
    return None

def evaluate(board, ai_color):
    """评估当前棋盘状态对AI的得分"""
    ai_value = 1 if ai_color == 'black' else 2
    opponent_value = 2 if ai_color == 'black' else 1
    ai_score = 0
    opponent_score = 0
    rows, cols = board.shape
    
    # 检查所有可能的六连
    for i in range(rows):
        for j in range(cols):
            if board[i][j] == ai_value:
                for dx, dy in [(0,1), (1,0), (1,1), (1,-1)]:
                    count = 1
                    x, y = i, j
                    for _ in range(5):
                        x += dx
                        y += dy
                        if 0 <= x < rows and 0 <= y < cols and board[x][y] == ai_value:
                            count += 1
                        else:
                            break
                    if count >= 6:
                        ai_score += 1000000
                    elif count == 5:
                        ai_score += 10000
                    elif count == 4:
                        ai_score += 100
                    elif count == 3:
                        ai_score += 10
            elif board[i][j] == opponent_value:
                for dx, dy in [(0,1), (1,0), (1,1), (1,-1)]:
                    count = 1
                    x, y = i, j
                    for _ in range(5):
                        x += dx
                        y += dy
                        if 0 <= x < rows and 0 <= y < cols and board[x][y] == opponent_value:
                            count += 1
                        else:
                            break
                    if count >= 6:
                        opponent_score += 1000000
                    elif count == 5:
                        opponent_score += 10000
                    elif count == 4:
                        opponent_score += 100
                    elif count == 3:
                        opponent_score += 10
    return ai_score - opponent_score

def alphabeta(board, depth, alpha, beta, maximizing_player, ai_color):
    """Alpha-Beta剪枝算法核心"""
    result = check_win(board)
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
    legal_moves = get_legal_moves(board)
    
    if maximizing_player:
        max_score = -float('inf')
        for move in legal_moves:
            new_board = make_move(board, move, current_player)
            score = alphabeta(new_board, depth-1, alpha, beta, False, ai_color)
            max_score = max(max_score, score)
            alpha = max(alpha, max_score)
            if alpha >= beta:
                break
        return max_score
    else:
        min_score = float('inf')
        for move in legal_moves:
            new_board = make_move(board, move, current_player)
            score = alphabeta(new_board, depth-1, alpha, beta, True, ai_color)
            min_score = min(min_score, score)
            beta = min(beta, min_score)
            if alpha >= beta:
                break
        return min_score

def find_best_move(board, depth, color):
    """寻找当前最佳移动"""
    best_score = -float('inf')
    best_move = None
    legal_moves = get_legal_moves(board)
    if not legal_moves:
        return None
    # 优先评估中间区域以提高剪枝效率
    legal_moves.sort(key=lambda move: (abs(move[0]-9) + abs(move[1]-9)))
    for move in legal_moves:
        new_board = make_move(board, move, color)
        score = alphabeta(new_board, depth-1, -float('inf'), float('inf'), False, color)
        if score > best_score:
            best_score = score
            best_move = move
    return best_move