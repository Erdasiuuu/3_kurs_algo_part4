"""Создание сцены, шаг симуляции и графический цикл."""

import math
import random

import pygame

from .ball import Ball
from .settings import Settings, ask_settings
from .tree import QuadTree, Rect


def search_area(ball: Ball, max_radius: float) -> Rect:
    """Охватить все возможные положения центра соседнего шара."""
    reach = ball.radius + max_radius
    return Rect(ball.center.x - reach, ball.center.y - reach, 2 * reach, 2 * reach)


def new_round(settings: Settings) -> list[Ball]:
    """Разместить все шары без пересечений или сообщить о нехватке места."""
    tree = QuadTree(Rect(0, 0, settings.width, settings.height))
    balls = []
    for _ in range(settings.count):
        radius = random.uniform(settings.min_radius, settings.max_radius)
        speed = random.uniform(settings.min_speed, settings.max_speed)
        angle = random.random() * math.tau
        velocity = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
        ball = Ball(pygame.Vector2(), velocity, radius)
        for _ in range(1000):
            ball.center.update(random.uniform(radius, settings.width - radius),
                               random.uniform(radius, settings.height - radius))
            neighbors = tree.query(search_area(ball, settings.max_radius))
            if all(ball.center.distance_squared_to(other.center) >= (radius + other.radius) ** 2 for other in neighbors):
                tree.insert(ball)
                balls.append(ball)
                break
        else:
            raise ValueError("Не удалось разместить все шары. Уменьшите число шаров или радиусы.")
    return balls


def build_tree(balls: list[Ball], width: int, height: int) -> QuadTree:
    """Построить индекс по текущим центрам."""
    tree = QuadTree(Rect(0, 0, width, height))
    for ball in balls:
        tree.insert(ball)
    return tree


def handle_collisions(balls: list[Ball], tree: QuadTree) -> int:
    """Собрать контакты до смещения центров и вернуть число точных проверок."""
    indices = {ball: i for i, ball in enumerate(balls)}
    max_radius = max((ball.radius for ball in balls), default=0)
    contacts = []
    checks = 0
    for i, ball in enumerate(balls):
        for other in tree.query(search_area(ball, max_radius)):
            if i < indices[other]:
                checks += 1
                if ball.center.distance_squared_to(other.center) <= (ball.radius + other.radius) ** 2:
                    contacts.append((ball, other))
    for first, second in contacts:
        first.collide(second)
    return checks


def update_world(balls: list[Ball], width: int, height: int, dt: float) -> QuadTree:
    """Продвинуть модель на dt секунд, обновляя предел шага после ударов."""
    if not balls:
        return build_tree(balls, width, height)
    limit = min(ball.radius for ball in balls) / 2
    remaining = dt
    while True:
        fastest = max(ball.velocity.length() for ball in balls)
        step = min(remaining, limit / fastest) if fastest else remaining
        for ball in balls:
            ball.move(step)
            ball.bounce_walls(width, height)
        handle_collisions(balls, build_tree(balls, width, height))
        for ball in balls:
            ball.bounce_walls(width, height)
        tree = build_tree(balls, width, height)
        remaining -= step
        if remaining <= 0:
            return tree


def draw_tree(surface: pygame.Surface, tree: QuadTree) -> None:
    """Показать границы узлов под шарами."""
    for area in tree.boundaries():
        bounds = (round(area.x), round(area.y), round(area.width), round(area.height))
        pygame.draw.rect(surface, (63, 86, 116), bounds, 1)


def run(settings: Settings, balls: list[Ball]) -> None:
    """Обрабатывать события и рисовать модель до закрытия окна."""
    pygame.display.init()
    try:
        size = settings.width, settings.height
        screen = pygame.display.set_mode(size)
        pygame.display.set_caption("Астероиды")
        clock = pygame.time.Clock()
        while True:
            for event in pygame.event.get():
                if event.type == pygame.constants.QUIT:
                    return
            tree = update_world(balls, *size, clock.tick(60) / 1000)
            screen.fill((14, 23, 39))
            draw_tree(screen, tree)
            for ball in balls:
                ball.draw(screen)
            pygame.display.flip()
    finally:
        pygame.display.quit()


def main() -> None:
    """Повторить ввод при нехватке места и запустить только полную сцену."""
    settings = ask_settings()
    while settings is not None:
        try:
            balls = new_round(settings)
        except ValueError as error:
            settings = ask_settings(settings, str(error))
        else:
            run(settings, balls)
            return


if __name__ == "__main__":
    main()
