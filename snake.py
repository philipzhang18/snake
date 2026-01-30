import pygame
import random
import sys

# 初始化pygame
pygame.init()

# 游戏配置
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
CELL_SIZE = 20
CELL_NUMBER_X = WINDOW_WIDTH // CELL_SIZE
CELL_NUMBER_Y = WINDOW_HEIGHT // CELL_SIZE

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
DARK_GREEN = (0, 200, 0)
BLUE = (0, 0, 255)
LIGHT_BLUE = (100, 200, 255)
PURPLE = (128, 0, 128)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

# 创建窗口
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption('Snake Game')
clock = pygame.time.Clock()

# 字体 - 使用系统支持中文字体
try:
    # 尝试使用常见的中文字体
    font = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 36)  # 微软雅黑
    small_font = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 24)  # 微软雅黑
    title_font = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 48)  # 微软雅黑
except:
    # 如果找不到中文字体，则使用默认字体
    font = pygame.font.Font(None, 36)
    small_font = pygame.font.Font(None, 24)
    title_font = pygame.font.SysFont('Arial', 48, bold=True)

class Snake:
    def __init__(self):
        # 蛇的初始位置（身体由多个方块组成）
        self.body = [
            pygame.Vector2(5, 10),
            pygame.Vector2(4, 10),
            pygame.Vector2(3, 10)
        ]
        self.direction = pygame.Vector2(1, 0)  # 初始向右移动
        self.new_block = False
        
    def draw_snake(self):
        """绘制蛇"""
        for index, block in enumerate(self.body):
            x_pos = int(block.x * CELL_SIZE)
            y_pos = int(block.y * CELL_SIZE)

            if index == 0:  # 蛇头
                # 绘制圆角矩形作为蛇头
                head_rect = pygame.Rect(x_pos, y_pos, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(screen, DARK_GREEN, head_rect, border_radius=8)

                # 绘制眼睛
                eye_size = CELL_SIZE // 5
                # 根据方向确定眼睛位置
                if self.direction.x == 1:  # 右
                    left_eye = (x_pos + CELL_SIZE - eye_size - 2, y_pos + 5)
                    right_eye = (x_pos + CELL_SIZE - eye_size - 2, y_pos + CELL_SIZE - 5 - eye_size)
                elif self.direction.x == -1:  # 左
                    left_eye = (x_pos + 2, y_pos + 5)
                    right_eye = (x_pos + 2, y_pos + CELL_SIZE - 5 - eye_size)
                elif self.direction.y == 1:  # 下
                    left_eye = (x_pos + 5, y_pos + CELL_SIZE - eye_size - 2)
                    right_eye = (x_pos + CELL_SIZE - 5 - eye_size, y_pos + CELL_SIZE - eye_size - 2)
                else:  # 上
                    left_eye = (x_pos + 5, y_pos + 2)
                    right_eye = (x_pos + CELL_SIZE - 5 - eye_size, y_pos + 2)

                pygame.draw.circle(screen, WHITE, left_eye, eye_size)
                pygame.draw.circle(screen, WHITE, right_eye, eye_size)
                pygame.draw.circle(screen, BLACK, left_eye, eye_size//2)
                pygame.draw.circle(screen, BLACK, right_eye, eye_size//2)
            else:  # 蛇身
                # 绘制圆角矩形作为蛇身
                body_rect = pygame.Rect(x_pos, y_pos, CELL_SIZE, CELL_SIZE)
                # 根据位置调整颜色
                color_factor = max(0.5, 1.0 - index * 0.02)  # 让蛇尾部颜色稍浅
                body_color = (
                    min(255, int(GREEN[0] * color_factor)),
                    min(255, int(GREEN[1] * color_factor)),
                    min(255, int(GREEN[2] * color_factor))
                )
                pygame.draw.rect(screen, body_color, body_rect, border_radius=6)
    
    def move_snake(self):
        """移动蛇"""
        if self.new_block:
            body_copy = self.body[:]
            body_copy.insert(0, body_copy[0] + self.direction)
            self.body = body_copy[:]
            self.new_block = False
        else:
            body_copy = self.body[:-1]
            body_copy.insert(0, self.body[0] + self.direction)  # 修复：使用 self.body[0] 而不是 body_copy[0]
            self.body = body_copy[:]
    
    def add_block(self):
        """增加蛇的长度"""
        self.new_block = True
    
    def check_collision(self):
        """检查碰撞"""
        # 检查是否撞墙
        if not 0 <= self.body[0].x < CELL_NUMBER_X or not 0 <= self.body[0].y < CELL_NUMBER_Y:
            return True
        
        # 检查是否撞到自己
        for block in self.body[1:]:
            if block == self.body[0]:
                return True
        
        return False

class Food:
    def __init__(self):
        self.randomize()
    
    def draw_food(self):
        """绘制食物"""
        center_x = int(self.pos.x * CELL_SIZE + CELL_SIZE // 2)
        center_y = int(self.pos.y * CELL_SIZE + CELL_SIZE // 2)
        radius = CELL_SIZE // 2

        # 绘制圆形食物，带渐变效果
        pygame.draw.circle(screen, RED, (center_x, center_y), radius)

        # 添加高光效果
        highlight_pos = (center_x - radius//3, center_y - radius//3)
        pygame.draw.circle(screen, (255, 200, 200), highlight_pos, radius//3)
    
    def randomize(self):
        """随机生成食物位置"""
        self.x = random.randint(0, CELL_NUMBER_X - 1)
        self.y = random.randint(0, CELL_NUMBER_Y - 1)
        self.pos = pygame.Vector2(self.x, self.y)

class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.game_over = False
        self.paused = False
        self.difficulty = 1  # 1: 简单, 2: 中等, 3: 困难
        self.speed_levels = {1: 150, 2: 100, 3: 60}  # 不同难度对应的时间间隔（毫秒）

        # 游戏统计信息
        self.total_foods_eaten = 0
        self.game_start_time = pygame.time.get_ticks()
        self.game_duration = 0
        self.highest_score = 0
        self.games_played = 0

        # 确保初始食物不在蛇身上
        while self.food.pos in self.snake.body:
            self.food.randomize()
    
    def update(self):
        """更新游戏状态"""
        if not self.game_over and not self.paused:
            self.snake.move_snake()
            self.check_collision()
            self.check_fail()
    
    def draw_elements(self):
        """绘制所有元素"""
        # 绘制渐变背景
        self.draw_gradient_background()

        # 绘制网格线（可选，增加视觉效果）
        self.draw_grid()

        self.food.draw_food()
        self.snake.draw_snake()
        self.draw_score()
        self.draw_stats()  # 绘制统计信息

        if self.game_over:
            self.draw_game_over()
    
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.game_over = False
        self.paused = False
        self.difficulty = 1  # 1: 简单, 2: 中等, 3: 困难
        self.speed_levels = {1: 150, 2: 100, 3: 60}  # 不同难度对应的时间间隔（毫秒）

        # 游戏统计信息
        self.total_foods_eaten = 0
        self.game_start_time = pygame.time.get_ticks()
        self.game_duration = 0
        self.highest_score = 0
        self.games_played = 0

        # 创建预渲染的背景
        self.background_surface = self.create_gradient_background()

        # 确保初始食物不在蛇身上
        while self.food.pos in self.snake.body:
            self.food.randomize()

    def create_gradient_background(self):
        """创建渐变背景表面"""
        background = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, 4):
            # 计算当前行的颜色值（从深蓝到紫色的渐变）
            color_ratio = y / WINDOW_HEIGHT
            r = int(20 * (1 - color_ratio) + 50 * color_ratio)
            g = int(30 * (1 - color_ratio) + 0 * color_ratio)
            b = int(60 * (1 - color_ratio) + 80 * color_ratio)
            color = (r, g, b)
            pygame.draw.line(background, color, (0, y), (WINDOW_WIDTH, y), 4)
        return background

    def draw_gradient_background(self):
        """绘制预渲染的渐变背景"""
        screen.blit(self.background_surface, (0, 0))

    def draw_grid(self):
        """绘制网格线"""
        grid_color = (40, 40, 60)
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(screen, grid_color, (x, 0), (x, WINDOW_HEIGHT), 1)
        for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(screen, grid_color, (0, y), (WINDOW_WIDTH, y), 1)

    def check_collision(self):
        """检查蛇是否吃到食物"""
        if self.food.pos == self.snake.body[0]:
            self.food.randomize()
            self.snake.add_block()
            self.score += 1

            # 确保食物不会生成在蛇身上（包括蛇头）
            while self.food.pos in self.snake.body:  # 修复：使用 while 循环，检查整个蛇身
                self.food.randomize()
    
    def check_fail(self):
        """检查游戏是否结束"""
        if self.snake.check_collision():
            self.game_over = True
    
    def draw_score(self):
        """绘制分数"""
        score_text = str(self.score)
        score_surface = font.render(score_text, True, WHITE)
        score_x = int(WINDOW_WIDTH - 60)
        score_y = int(WINDOW_HEIGHT - 40)
        score_rect = score_surface.get_rect(center=(score_x, score_y))
        screen.blit(score_surface, score_rect)

        # 绘制分数标签
        score_label = small_font.render("Score:", True, WHITE)
        label_rect = score_label.get_rect(center=(score_x - 30, score_y - 20))
        screen.blit(score_label, label_rect)

        # 绘制难度标签
        difficulty_text = f"Difficulty: {'Easy' if self.difficulty == 1 else 'Medium' if self.difficulty == 2 else 'Hard'}"
        difficulty_surface = small_font.render(difficulty_text, True, YELLOW)
        difficulty_rect = difficulty_surface.get_rect(topright=(WINDOW_WIDTH - 10, 10))
        screen.blit(difficulty_surface, difficulty_rect)

        # 绘制暂停提示
        if self.paused:
            pause_surface = title_font.render("PAUSED", True, YELLOW)
            pause_rect = pause_surface.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2))
            screen.blit(pause_surface, pause_rect)
    
    def draw_game_over(self):
        """绘制游戏结束界面"""
        # 半透明覆盖层
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        # 游戏结束文字
        game_over_text = font.render("Game Over!", True, WHITE)
        text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 50))
        screen.blit(game_over_text, text_rect)
        
        # 最终分数
        final_score = font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = final_score.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2))
        screen.blit(final_score, score_rect)
        
        # 重新开始提示
        restart_text = small_font.render("Press SPACE to restart or ESC to quit", True, WHITE)
        restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 + 50))
        screen.blit(restart_text, restart_rect)
    
    def reset_game(self):
        """重置游戏"""
        # 更新总游戏次数
        self.games_played += 1

        # 更新最高分
        if self.score > self.highest_score:
            self.highest_score = self.score

        # 计算游戏持续时间
        self.game_duration = (pygame.time.get_ticks() - self.game_start_time) // 1000  # 秒

        # 保存当前难度设置和其他统计数据
        current_difficulty = self.difficulty
        current_highest_score = self.highest_score
        current_games_played = self.games_played
        current_total_foods = self.total_foods_eaten

        self.__init__()

        # 恢复统计数据
        self.difficulty = current_difficulty
        self.highest_score = current_highest_score
        self.games_played = current_games_played
        self.total_foods_eaten = current_total_foods
        self.game_start_time = pygame.time.get_ticks()  # 重置开始时间

    def draw_stats(self):
        """绘制游戏统计信息"""
        # 计算游戏运行时间
        current_time = (pygame.time.get_ticks() - self.game_start_time) // 1000  # 秒
        minutes = current_time // 60
        seconds = current_time % 60

        # 绘制统计信息
        stats_y_offset = 30
        stat_lines = [
            f"Play Time: {minutes:02d}:{seconds:02d}",
            f"Foods Eaten: {self.total_foods_eaten}",
            f"Games Played: {self.games_played}",
            f"Highest Score: {self.highest_score}"
        ]

        for i, line in enumerate(stat_lines):
            stat_surface = small_font.render(line, True, ORANGE)
            screen.blit(stat_surface, (10, 10 + i * stats_y_offset))

# 尝试初始化声音系统
try:
    pygame.mixer.init()

    # 加载音效文件（如果存在）
    eat_sound = pygame.mixer.Sound("eat.wav") if pygame.mixer.get_init() else None
    game_over_sound = pygame.mixer.Sound("game_over.wav") if pygame.mixer.get_init() else None
    move_sound = pygame.mixer.Sound("move.wav") if pygame.mixer.get_init() else None
except:
    eat_sound = None
    game_over_sound = None
    move_sound = None

# 更新Game类中的相关方法以使用音效
original_check_collision = Game.check_collision
original_check_fail = Game.check_fail

def enhanced_check_collision(self):
    """检查蛇是否吃到食物（增强版，包含音效）"""
    if self.food.pos == self.snake.body[0]:
        self.food.randomize()
        self.snake.add_block()
        self.score += 1
        self.total_foods_eaten += 1  # 更新统计信息

        # 播放吃食物的音效
        if eat_sound:
            eat_sound.play()

        # 确保食物不会生成在蛇身上（包括蛇头）
        while self.food.pos in self.snake.body:  # 修复：使用 while 循环，检查整个蛇身
            self.food.randomize()

Game.check_collision = enhanced_check_collision

def enhanced_check_fail(self):
    """检查游戏是否结束（增强版，包含音效）"""
    if self.snake.check_collision():
        self.game_over = True
        # 播放游戏结束音效
        if game_over_sound:
            game_over_sound.play()

Game.check_fail = enhanced_check_fail


def main():
    """主函数"""
    game = Game()

    # 设置游戏循环
    SCREEN_UPDATE = pygame.USEREVENT
    pygame.time.set_timer(SCREEN_UPDATE, game.speed_levels[game.difficulty])  # 控制蛇的移动速度

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == SCREEN_UPDATE:
                game.update()

            if event.type == pygame.KEYDOWN:
                if not game.game_over:
                    # 控制蛇的方向
                    if event.key == pygame.K_UP:
                        if game.snake.direction.y != 1:
                            game.snake.direction = pygame.Vector2(0, -1)
                    if event.key == pygame.K_DOWN:
                        if game.snake.direction.y != -1:
                            game.snake.direction = pygame.Vector2(0, 1)
                    if event.key == pygame.K_RIGHT:
                        if game.snake.direction.x != -1:
                            game.snake.direction = pygame.Vector2(1, 0)
                    if event.key == pygame.K_LEFT:
                        if game.snake.direction.x != 1:
                            game.snake.direction = pygame.Vector2(-1, 0)

                    # 暂停/恢复游戏
                    if event.key == pygame.K_p:
                        game.paused = not game.paused

                    # 更改难度
                    if event.key == pygame.K_1:
                        game.difficulty = 1
                        pygame.time.set_timer(SCREEN_UPDATE, game.speed_levels[game.difficulty])
                    if event.key == pygame.K_2:
                        game.difficulty = 2
                        pygame.time.set_timer(SCREEN_UPDATE, game.speed_levels[game.difficulty])
                    if event.key == pygame.K_3:
                        game.difficulty = 3
                        pygame.time.set_timer(SCREEN_UPDATE, game.speed_levels[game.difficulty])

                else:
                    # 游戏结束后重新开始
                    if event.key == pygame.K_SPACE:
                        game.reset_game()
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

        game.draw_elements()
        pygame.display.update()
        clock.tick(60)  # 帧率

if __name__ == "__main__":
    main()
