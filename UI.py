import pygame
import sys
from game import Board, GameManager, HumanPlayer, AiPlayer

# 颜色常量

TITLE_COLOR = (255, 215, 0)  # 金色
BTN_NORMAL = (70, 130, 180)   # 钢蓝色
BTN_HOVER = (100, 150, 200)   # 浅钢蓝
BTN_TEXT_COLOR = (255, 255, 255)
BTN_SHADOW = (0, 0, 0, 100)    # 半透明黑色
BG_COLOR = (240, 240, 240)
TEXT_COLOR = (50, 50, 50)
INPUT_BOX_COLOR = (255, 255, 255)
ERROR_COLOR = (255, 0, 0)
BUTTON_BLACK = (0, 0, 0)
BUTTON_WHITE = (255, 255, 255)
BUTTON_HOVER = (200, 200, 200)

# 场景基类（保持之前结构）
class Scene:
    def __init__(self):
        self.next_scene = self
    
    def handle_events(self, events):
        pass
    
    def update(self):
        pass
    
    def draw(self, screen):
        pass
    
    def switch_to(self, scene_name):
        self.next_scene = scene_name

# 增强版按钮类（带圆角和阴影）
class Button:
    def __init__(self, x, y, width, height, text, radius=10):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = BTN_NORMAL
        self.hover_color = BTN_HOVER
        self.is_hovered = False
        self.radius = radius
        self.shadow_surf = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(self.shadow_surf, BTN_SHADOW, (0, 0, width, height), 
                         border_radius=radius)
    
    def draw(self, screen):
        # 绘制阴影
        screen.blit(self.shadow_surf, (self.rect.x+3, self.rect.y+3))
        
        # 绘制按钮主体
        current_color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, current_color, self.rect, border_radius=self.radius)
        
        # 绘制文字
        font = pygame.font.Font(r"connect6\fonts\msyh.ttc", 24)  # 使用自定义字体更佳
        text_surf = font.render(self.text, True, BTN_TEXT_COLOR)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and self.is_hovered:
            return True
        return False

# 主菜单场景
class MainMenuScene(Scene):
    def __init__(self):
        super().__init__()
        self.buttons = []
        self.title_font = pygame.font.Font(r"connect6\fonts\msyh.ttc", 64)  # 标题字体
        
        # 自动计算布局
        screen_width, screen_height = 800, 600
        button_width, button_height = 200, 50
        vertical_spacing = 20
        
        # 标题位置
        title_y = screen_height // 4
        
        # 按钮起始位置
        start_y = title_y + 120
        
        # 创建按钮
        button_texts = ["双人对战", "人机博弈", "退出游戏"]
        for i, text in enumerate(button_texts):
            x = (screen_width - button_width) // 2
            y = start_y + i * (button_height + vertical_spacing)
            btn = Button(x, y, button_width, button_height, text)
            self.buttons.append(btn)
    
    def draw(self, screen):
        screen.fill(BG_COLOR)
        
        # 绘制标题
        title_surf = self.title_font.render("六子棋博弈", True, TITLE_COLOR)
        title_rect = title_surf.get_rect(center=(screen.get_width()//2, screen.get_height()//4))
        screen.blit(title_surf, title_rect)
        
        # 绘制按钮
        for btn in self.buttons:
            btn.draw(screen)
    
    def handle_events(self, events):
        for event in events:
            for btn in self.buttons:
                if btn.handle_event(event):
                    if btn.text == "双人对战":
                        print("切换到双人对战场景")
                        # self.switch_to(GameScene)
                    elif btn.text == "人机博弈":                   
                        self.switch_to(AIScene)
                    elif btn.text == "退出游戏":
                        pygame.quit()
                        sys.exit()

# 场景管理器
class SceneManager:
    def __init__(self, initial_scene):
        self.active_scene = initial_scene()
    
    def run(self, screen):
        clock = pygame.time.Clock()
        while True:
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
            
            self.active_scene.handle_events(events)
            self.active_scene.update()
            self.active_scene.draw(screen)
            
            if self.active_scene.next_scene != self.active_scene:
                self.active_scene = self.active_scene.next_scene()
            
            pygame.display.flip()
            clock.tick(60)

class InputBox:
    def __init__(self, x, y, w, h, text=''):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = INPUT_BOX_COLOR
        self.text = text
        self.font = pygame.font.Font(None, 32)
        self.active = False
        self.error = False
        self.cursor_visible = True
        self.cursor_timer = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                self.active = False
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                if event.unicode.isdigit() and len(self.text) < 2:
                    self.text += event.unicode

    def update(self):
        if self.active:
            self.cursor_timer = (self.cursor_timer + 1) % 30
            self.cursor_visible = self.cursor_timer < 15
        else:
            self.cursor_visible = False

    def draw(self, screen):
        # 绘制输入框
        pygame.draw.rect(screen, self.color, self.rect, border_radius=4)
        if self.error:
            pygame.draw.rect(screen, ERROR_COLOR, self.rect, 2, border_radius=4)
        
        # 绘制文本
        text_surface = self.font.render(self.text, True, TEXT_COLOR)
        screen.blit(text_surface, (self.rect.x+5, self.rect.y+5))
        
        # 绘制光标
        if self.cursor_visible:
            cursor_x = self.rect.x + text_surface.get_width() + 7
            pygame.draw.line(screen, TEXT_COLOR, 
                            (cursor_x, self.rect.y+5),
                            (cursor_x, self.rect.y+25))

class AIScene(Scene):
    def __init__(self):
        super().__init__()
        self.screen_width, self.screen_height = 800, 600
        self.selected_color = None  # 存储选择结果
        self.error_msg = ""
        # 创建输入框
        input_width, input_height = 100, 30
        spacing = 50
        start_x = (self.screen_width - (input_width*2 + spacing)) // 2
        start_y = self.screen_height // 3
        
        self.length_input = InputBox(start_x, start_y, input_width, input_height)
        self.width_input = InputBox(start_x + input_width + spacing, 
                                  start_y, input_width, input_height)
         # 创建选择按钮
        btn_size = 60
        btn_start_x = (self.screen_width - (btn_size*2 + 20)) // 2
        btn_y = start_y + 100
        
        self.black_btn = pygame.Rect(btn_start_x, btn_y, btn_size, btn_size)
        self.white_btn = pygame.Rect(btn_start_x + btn_size + 20, btn_y, btn_size, btn_size)

        # 新增确认按钮参数
        self.confirm_btn = pygame.Rect(0, 0, 150, 40)
        self.confirm_btn.center = (self.screen_width//2, self.white_btn.bottom + 60)
                 
        # 字体设置
        self.label_font = pygame.font.Font(r"connect6\fonts\msyh.ttc", 24)
        self.btn_font = pygame.font.Font(r"connect6\fonts\msyh.ttc", 24)

    def validate_input(self):
        try:
            length = int(self.length_input.text)
            width = int(self.width_input.text)
            if 6 < length < 64 and 6 < width < 64:
                return True, (length, width)
            return False, "数值必须在7到63之间"
        except ValueError:
            return False, "请输入有效整数"

    def draw(self, screen):
        screen.fill(BG_COLOR)
        
        # 绘制标签
        length_label = self.label_font.render("棋盘长度：", True, TEXT_COLOR)
        width_label = self.label_font.render("棋盘宽度：", True, TEXT_COLOR)
        label_y = self.length_input.rect.y - 30
        screen.blit(length_label, (self.length_input.rect.x, label_y))
        screen.blit(width_label, (self.width_input.rect.x, label_y))
        
        # 绘制输入框
        self.length_input.draw(screen)
        self.width_input.draw(screen)
        
        # 绘制选择按钮
        pygame.draw.rect(screen, BUTTON_BLACK, self.black_btn, border_radius=4)
        pygame.draw.rect(screen, BUTTON_WHITE, self.white_btn, border_radius=4)
        
        # 按钮边框
        if self.selected_color == 'black':
            pygame.draw.rect(screen, (100, 100, 100), self.black_btn, 3, border_radius=4)
        if self.selected_color == 'white':
            pygame.draw.rect(screen, (200, 200, 200), self.white_btn, 3, border_radius=4)
        
        # 按钮文字
        black_text = self.btn_font.render("执黑", True, (255,255,255))
        white_text = self.btn_font.render("执白", True, (0,0,0))
        screen.blit(black_text, (self.black_btn.x+10, self.black_btn.y+20))
        screen.blit(white_text, (self.white_btn.x+10, self.white_btn.y+20))
        
        btn_color = (100, 200, 100) if self.is_confirm_hover else (80, 160, 80)
        pygame.draw.rect(screen, btn_color, self.confirm_btn, border_radius=8)
        pygame.draw.rect(screen, (40, 80, 40), self.confirm_btn, 2, border_radius=8)

        # 绘制按钮文字（修改文字颜色为白色）
        confirm_text = self.btn_font.render("确认", True, (0, 0, 0))  # 改为白色
        text_rect = confirm_text.get_rect(center=self.confirm_btn.center)
        screen.blit(confirm_text, text_rect)
        # # 确认按钮
        # pygame.draw.rect(screen, (80, 160, 80), self.confirm_btn, border_radius=8)
        # confirm_text = self.btn_font.render("确认", True, (255, 255, 255))
        # text_rect = confirm_text.get_rect(center=self.confirm_btn.center)
        # screen.blit(confirm_text, text_rect)


        # 错误提示
        if self.error_msg:
            error_font = pygame.font.Font(r"connect6\fonts\msyh.ttc", 24)
            error_text = error_font.render(self.error_msg, True, ERROR_COLOR)
            screen.blit(error_text, (self.screen_width//2 - error_text.get_width()//2, 
                                   self.screen_height - 50))
        
        # 修改确认按钮绘制部分
        btn_color = (100, 200, 100) if self.is_confirm_hover else (80, 160, 80)
        pygame.draw.rect(screen, btn_color, self.confirm_btn, border_radius=8)
        # 添加按钮边框
        pygame.draw.rect(screen, (40, 80, 40), self.confirm_btn, 2, border_radius=8)

    def handle_events(self, events):
        for event in events:
            # 处理输入框事件
            self.length_input.handle_event(event)
            self.width_input.handle_event(event)
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.black_btn.collidepoint(event.pos):
                    valid, result = self.validate_input()
                    if valid:
                        self.selected_color = 'black'
                        print(f"棋盘尺寸：{result}，选择执黑")
                        # self.switch_to(GameScene)
                    else:
                        self.error_msg = result
                elif self.white_btn.collidepoint(event.pos):
                    valid, result = self.validate_input()
                    if valid:
                        self.selected_color = 'white'
                        print(f"棋盘尺寸：{result}，选择执白")
                        # self.switch_to(GameScene)
                    else:
                        self.error_msg = result
            if event.type == pygame.MOUSEBUTTONDOWN:
                # 新增确认按钮点击检测
                if self.confirm_btn.collidepoint(event.pos):
                    valid, result = self.validate_input()
                    if valid and self.selected_color:
                        print(f"最终确认：尺寸{result}，执{self.selected_color}")
                        self.switch_to(lambda: GameScene(result[0], result[1], self.selected_color))
                    else:
                        error_msg = []
                        if not valid:
                            error_msg.append("棋盘尺寸无效")
                        if not self.selected_color:
                            error_msg.append("未选择执棋颜色")
                        self.error_msg = "，".join(error_msg)
            
    def update(self):
        self.length_input.update()
        self.width_input.update()
        mouse_pos = pygame.mouse.get_pos()
        self.is_confirm_hover = self.confirm_btn.collidepoint(mouse_pos) # 鼠标悬停效果对确认按钮

# 修改后的GameScene类
class GameScene(Scene):
    def __init__(self, board_length=19, board_width=19, player_color="black"):
        super().__init__()
        # 获取当前屏幕尺寸
        screen = pygame.display.get_surface()
        self.screen_width, self.screen_height = screen.get_width(), screen.get_height()
        
        # 初始化游戏组件
        self.board_class = Board(board_length, board_width)
        self.human = HumanPlayer(self.board_class, player_color)
        self.ai = AiPlayer(self.board_class, 
                         "white" if player_color == "black" else "black")
        
        # 创建游戏管理器
        self.manager = GameManager(
            board=self.board_class,
            black_player=self.human if player_color == "black" else self.ai,
            white_player=self.ai if player_color == "black" else self.human
        )
        
        # 棋盘绘制参数
        self.board_length = board_length
        self.board_width = board_width
        self.cell_size = self.calculate_cell_size()
        self.board_rect = self.calculate_board_rect()
        self.info_area = pygame.Rect(
            int(self.screen_width * 0.75), 0,
            self.screen_width - int(self.screen_width * 0.75),
            self.screen_height
        )
        # 字体设置
        self.font = pygame.font.Font(r"connect6\fonts\msyh.ttc", 20)

    def calculate_cell_size(self):
        """根据屏幕尺寸动态计算格子大小"""
        panel_width = int(self.screen_width * 0.75) - 40  # 左右留边20
        panel_height = self.screen_height - 40  # 上下留边20
        cell_width = panel_width // self.board_width
        cell_height = panel_height // self.board_length
        return min(cell_width, cell_height)
    
    def calculate_board_rect(self):
        """计算棋盘位置和尺寸"""
        panel_width = int(self.screen_width * 0.75)
        board_pixel_width = self.cell_size * self.board_width
        board_pixel_height = self.cell_size * self.board_length
        return pygame.Rect(
            (panel_width - board_pixel_width) // 2,
            (self.screen_height - board_pixel_height) // 2,
            board_pixel_width,
            board_pixel_height
        )

    def handle_events(self, events):
        if hasattr(self, 'manager') and self.manager.game_over:
            return
            
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.board_rect.collidepoint(event.pos):
                    # 转换点击坐标为棋盘索引
                    y = (event.pos[0] - self.board_rect.x) // self.cell_size
                    x = (event.pos[1] - self.board_rect.y) // self.cell_size
                    self.manager.process_turn(x, y)

    def update(self):
        # 处理AI自动落子
        if not self.manager.game_over and isinstance(
            self.manager.current_player, AiPlayer):
            self.manager.process_turn()

    def draw(self, screen):
        screen.fill((32, 32, 32))
        
        # 绘制棋盘
        self.draw_board(screen)
        
        # 绘制状态信息
        status_text = [
            f"当前回合: {self.manager.turn}",
            f"当前选手: {self.manager.current_player.color}",
            f"剩余落子: {self.manager.stones_to_place}"
        ]
        
        info_y = 50
        for text in status_text:
            text_surface = self.font.render(text, True, (255, 255, 255))
            screen.blit(text_surface, (self.info_area.x + 50, info_y))
            info_y += 50

    def draw_board(self, screen):
        # 绘制棋盘网格
        pygame.draw.rect(screen, (188, 158, 130), self.board_rect)
        
        # 绘制网格线
        for i in range(self.board_class.length+1):
            start_pos = (self.board_rect.left, self.board_rect.top + i*self.cell_size)
            end_pos = (self.board_rect.right, self.board_rect.top + i*self.cell_size)
            pygame.draw.line(screen, (0, 0, 0), start_pos, end_pos)
            
        for j in range(self.board_class.height+1):
            start_pos = (self.board_rect.left + j*self.cell_size, self.board_rect.top)
            end_pos = (self.board_rect.left + j*self.cell_size, self.board_rect.bottom)
            pygame.draw.line(screen, (0, 0, 0), start_pos, end_pos)
        
        # 绘制棋子
        board = self.board_class.get_board()
        for i in range(self.board_class.length):
            for j in range(self.board_class.height):
                if board[i][j] != 0:
                    center = (
                        self.board_rect.left + j*self.cell_size + self.cell_size//2,
                        self.board_rect.top + i*self.cell_size + self.cell_size//2
                    )
                    color = (0, 0, 0) if board[i][j] == 1 else (255, 255, 255)
                    pygame.draw.circle(screen, color, center, self.cell_size//3)
        
        # 绘制坐标索引
        font = pygame.font.Font(r"connect6\fonts\msyh.ttc", 16)  # 使用小号字体
        # 绘制上侧索引
        for j in range(self.board_class.height):
            text_surface = font.render(str(j+1), True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=(
                self.board_rect.left + j*self.cell_size + self.cell_size//2,
                self.board_rect.top - self.cell_size//2
            ))
            screen.blit(text_surface, text_rect)
        
        # 绘制左侧索引
        for i in range(self.board_class.length):
            text_surface = font.render(str(i+1), True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=(
                self.board_rect.left - self.cell_size//2,
                self.board_rect.top + i*self.cell_size + self.cell_size//2
            ))
            screen.blit(text_surface, text_rect)
        


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("六子棋博弈")   
    manager = SceneManager(MainMenuScene)
    manager.run(screen)