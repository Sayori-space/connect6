import numpy as np
from collections import defaultdict
import A_B
class Board():
    """
    棋盘类，用于存储棋盘数据
    """
    def __init__(self, length, height):
        '''
        棋盘的长和宽可以进行自定义
        '''
        self.length = length
        self.height = height
        self.__board = np.zeros((self.length, self.height), dtype=int)
    
    def get_board(self):
        '''
        通过此方法调用棋盘
        '''
        return self.__board


class GameManager():
    def __init__(self, board, black_player, white_player):
        self.board = board # 初始化棋盘类
        self.black_player = black_player # 初始化黑色方玩家
        self.white_player = white_player # 初始化白色方玩家
        self.turn = 1  # 初始回合数
        self.current_player = black_player # 初始化当前玩家
        self.stones_to_place = 1  # 首回合黑方下1子
        self.game_over = False
        self.place_info = defaultdict(list) # 双方下子记录存储字典

    def process_turn(self, x=None, y=None):
        if self.game_over:
            return False
            
        if isinstance(self.current_player, HumanPlayer) and (x is None or y is None):
            return False

        # 执行落子
        success = self.current_player.place_stone(x, y) if isinstance(self.current_player, HumanPlayer) else self.current_player.place_stone()
        if not success:
            return False
        self.place_info[self.turn].append(success[1])
        last_x, last_y = success[1]
        #只更新最后落子点
        result = self.is_win(self.board.get_board(), last_x,last_y)
        if result:
            self.game_over = True
            print(f"游戏结束，{'黑方' if result == 1 else '白方'}胜利！")
            return True

        self.stones_to_place -= 1

        if self.stones_to_place == 0:
            # 切换玩家并更新回合数
            previous_player = self.current_player
            self.current_player = self.white_player if previous_player == self.black_player else self.black_player
            
            # 当切换到黑方时增加回合数（表明白方已完成回合）
            if self.current_player == self.black_player:
                self.turn += 1
                print(self.place_info)
            
            # 设置下个玩家的落子次数
            self.stones_to_place = 2 if self.turn > 0 else 2  # 首回合后都下2子

        return True

    # 修改后的胜利检查方法
    def is_win(self, board, x, y):
        # 检查所有可能的六连
        directions = [
            (0, 1),   # 水平
            (1, 0),   # 垂直
            (1, 1),   # 主对角线
            (1, -1)   # 副对角线
        ]
        player = board[x][y]
        if player == 0:
            return None
        for dx, dy in directions:
            count = 1
            # 正向
            nx, ny = x + dx, y + dy
            while 0 <= nx < board.shape[0] and 0 <= ny < board.shape[1] and board[nx][ny] == player:
                count += 1
                nx += dx
                ny += dy
            # 反向
            nx, ny = x - dx, y - dy
            while 0 <= nx < board.shape[0] and 0 <= ny < board.shape[1] and board[nx][ny] == player:
                count += 1
                nx -= dx
                ny -= dy
            if count >= 6:
                return player

        # 检查平局
        if 0 not in board.flatten():
            return 'Draw'
        
        return None

# 修改后的Player类
class HumanPlayer():
    def __init__(self, board, color: str):
        self.board = board.get_board()
        self.color = color
        self.board_len = board.length
        self.board_height = board.height

    def place_stone(self, x, y):
        """返回是否成功落子"""
        if not (0 <= x < self.board_len and 0 <= y < self.board_height):
            return False
        if self.board[x][y] != 0:
            return False
        
        self.board[x][y] = 1 if self.color == "black" else 2
        return True,(x,y)

class AiPlayer():
    def __init__(self, board, color: str):
        self.board = board.get_board()
        self.color = color

    
    def place_stone(self):
        """自动寻找空位落子"""
        # empty_pos = np.argwhere(self.board == 0)
        # if len(empty_pos) == 0:
        #     return False  # 棋盘已满
        
        # x, y = empty_pos[np.random.choice(len(empty_pos))]
        x,y = A_B.find_best_move(board=self.board, depth=2, color=self.color)
        self.board[x][y] = 1 if self.color == "black" else 2
        
        return True,(x,y)
