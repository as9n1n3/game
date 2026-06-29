"""
Игра "Змейка" с использованием библиотеки Pygame.
Реализована в рамках финального проекта спринта.
"""

import pygame
import random


# Константы
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
BOARD_BACKGROUND_COLOR = (0, 0, 0)
SNAKE_COLOR = (0, 255, 0)
APPLE_COLOR = (255, 0, 0)
SNAKE_BORDER_COLOR = (0, 200, 0)
FPS = 20


class GameObject:
    """Базовый класс для всех игровых объектов."""

    def __init__(self):
        """
        Инициализирует игровой объект.

        Устанавливает начальную позицию в центре экрана.
        """
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = None

    def draw(self, screen):
        """
        Отрисовывает объект на экране.

        Args:
            screen: Поверхность Pygame для отрисовки.
        """
        pass


class Apple(GameObject):
    """Класс яблока, которое появляется на игровом поле."""

    def __init__(self):
        """Инициализирует яблоко со случайной позицией."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position()

    def randomize_position(self):
        """
        Устанавливает случайную позицию для яблока.

        Координаты выбираются в пределах игрового поля с шагом GRID_SIZE.
        """
        x = random.randint(0, GRID_WIDTH - 1) * GRID_SIZE
        y = random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE
        self.position = (x, y)

    def draw(self, screen):
        """Отрисовывает яблоко на экране."""
        rect = pygame.Rect(
            self.position[0],
            self.position[1],
            GRID_SIZE,
            GRID_SIZE
        )
        pygame.draw.rect(screen, self.body_color, rect)


class Snake(GameObject):
    """Класс змейки, управляемой игроком."""

    def __init__(self):
        """Инициализирует змейку в центре экрана."""
        super().__init__()
        self.length = 1
        self.positions = [self.position]
        self.direction = (GRID_SIZE, 0)
        self.next_direction = None
        self.body_color = SNAKE_COLOR
        self.last = None

    def get_head_position(self):
        """
        Возвращает координаты головы змейки.

        Returns:
            tuple: Координаты (x, y) головы змейки.
        """
        return self.positions[0]

    def update_direction(self):
        """
        Обновляет направление движения змейки.

        Запрещает разворот на 180 градусов.
        """
        if self.next_direction is None:
            return

        reverse_direction = (
            -self.next_direction[0],
            -self.next_direction[1]
        )

        if reverse_direction != self.direction:
            self.direction = self.next_direction

        self.next_direction = None

    def move(self):
        """
        Перемещает змейку на одну клетку в текущем направлении.

        Реализует проход сквозь границы игрового поля.
        """
        head = self.get_head_position()

        # Вычисляем новую позицию головы с учетом прохода сквозь стены
        new_x = (head[0] + self.direction[0]) % SCREEN_WIDTH
        new_y = (head[1] + self.direction[1]) % SCREEN_HEIGHT
        new_head = (new_x, new_y)

        # Добавляем новую голову
        self.positions.insert(0, new_head)

        # Сохраняем последний сегмент для очистки
        self.last = self.positions[-1]

        # Удаляем хвост, если длина не превышена
        if len(self.positions) > self.length:
            self.positions.pop()

    def reset(self):
        """
        Сбрасывает змейку в начальное состояние.

        Используется при столкновении с собой.
        """
        self.length = 1
        self.positions = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = (GRID_SIZE, 0)
        self.next_direction = None
        self.last = None

    def draw(self, screen):
        """
        Отрисовывает змейку на экране.

        Args:
            screen: Поверхность Pygame для отрисовки.
        """
        # Очищаем последнюю клетку, чтобы не оставалось следов
        if self.last is not None:
            last_rect = pygame.Rect(
                self.last[0],
                self.last[1],
                GRID_SIZE,
                GRID_SIZE
            )
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

        # Рисуем все сегменты змейки
        for position in self.positions:
            rect = pygame.Rect(
                position[0],
                position[1],
                GRID_SIZE,
                GRID_SIZE
            )
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, SNAKE_BORDER_COLOR, rect, 1)


def handle_keys(snake):
    """
    Обрабатывает нажатия клавиш для управления змейкой.

    Args:
        snake (Snake): Объект змейки.

    Returns:
        bool: False если игрок закрыл окно, иначе True.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                snake.next_direction = (0, -GRID_SIZE)
            elif event.key == pygame.K_DOWN:
                snake.next_direction = (0, GRID_SIZE)
            elif event.key == pygame.K_LEFT:
                snake.next_direction = (-GRID_SIZE, 0)
            elif event.key == pygame.K_RIGHT:
                snake.next_direction = (GRID_SIZE, 0)

    return True


def main():
    """Главная функция игры."""
    # Инициализация Pygame
    pygame.init()

    # Создание игрового окна
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Змейка')

    # Настройка игрового цикла
    clock = pygame.time.Clock()

    # Создание игровых объектов
    snake = Snake()
    apple = Apple()

    running = True
    while running:
        # Обработка ввода пользователя
        running = handle_keys(snake)

        # Обновление направления движения
        snake.update_direction()

        # Движение змейки
        snake.move()

        # Проверка съедания яблока
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position()

        # Проверка столкновения с собой
        head = snake.get_head_position()
        if head in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

        # Отрисовка объектов
        apple.draw(screen)
        snake.draw(screen)

        # Обновление экрана
        pygame.display.update()
        clock.tick(FPS)

    # Завершение работы
    pygame.quit()


if __name__ == '__main__':
    main()