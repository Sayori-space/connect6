

def evaluate(board):
    from game import GameManager
    game_manager = GameManager(board=board, black_player="",white_player="")
    if game_manager.is_win(board=board,cols=len(board),rows=len(board[0])):
        return -1e8 if game_manager.current_player == 1 else 1e8  # 对手刚下完，检查是否对手赢

    score = 0
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for x in range(len(board)):
        for y in range(len(board[0])):
            if board[x][y] == 0:
                continue
            player = board[x][y]
            for dx, dy in directions:
                line = []
                for step in range(6):
                    nx, ny = x + dx * step, y + dy * step
                    if nx < 0 or nx >= len(board) or ny < 0 or ny >= len(board):
                        break
                    line.append(board[nx][ny])
                if len(line) < 6:
                    continue
                # 统计棋型
                ai_count = line.count(1)
                opp_count = line.count(-1)
                if ai_count == 6:
                    return 1e8
                if opp_count == 6:
                    return -1e8
                # 评估潜在棋型
                if player == 1:
                    score += evaluate_line(line, 1)
                else:
                    score -= evaluate_line(line, -1)
    return score

def evaluate_line(line, player):
    score = 0
    count = sum(1 for p in line if p == player)
    empty = line.count(0)
    if count == 5 and empty == 1:
        score += 1e6  # 活五
    elif count == 4 and empty == 2:
        score += 1e5  # 活四
    # 可根据需要添加更多棋型判断
    return score