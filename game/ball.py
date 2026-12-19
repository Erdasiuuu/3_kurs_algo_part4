"""Движение, столкновения и отрисовка шара."""

from __future__ import annotations

from dataclasses import dataclass
from math import pi

import pygame


@dataclass(eq=False)
class Ball:
    """Шар единичной плотности с координатами в пикселях."""

    center: pygame.Vector2
    velocity: pygame.Vector2
    radius: float

    def __post_init__(self) -> None:
        """Создать собственные векторы шара."""
        self.center = pygame.Vector2(self.center)
        self.velocity = pygame.Vector2(self.velocity)
        self.radius = float(self.radius)

    @property
    def mass(self) -> float:
        """Вернуть площадь диска."""
        return pi * self.radius ** 2

    def move(self, dt: float) -> None:
        """Переместить центр за dt секунд."""
        self.center += self.velocity * dt

    def bounce_walls(self, width: int, height: int) -> None:
        """Вернуть шар в поле и отразить скорость по каждой затронутой оси."""
        for axis, size in enumerate((width, height)):
            if self.center[axis] <= self.radius:
                self.center[axis] = self.radius
                self.velocity[axis] = abs(self.velocity[axis])
            elif self.center[axis] >= size - self.radius:
                self.center[axis] = size - self.radius
                self.velocity[axis] = -abs(self.velocity[axis])

    def collide(self, other: Ball) -> None:
        """Применить упругий импульс и устранить перекрытие двух дисков."""
        delta = other.center - self.center
        distance = delta.length()
        overlap = self.radius + other.radius - distance
        if overlap < 0:
            return

        relative = self.velocity - other.velocity
        if distance:
            normal = delta / distance
        elif relative.length_squared():
            normal = relative.normalize()
        else:
            normal = pygame.Vector2(1, 0)

        first, second = self.mass, other.mass
        speed = relative.dot(normal)
        if speed > 0:
            impulse = normal * (2 * speed / (1 / first + 1 / second))
            self.velocity -= impulse / first
            other.velocity += impulse / second
        correction = normal * (overlap / (first + second))
        self.center -= correction * second
        other.center += correction * first

    def draw(self, surface: pygame.Surface) -> None:
        """Нарисовать диск на поверхности."""
        pygame.draw.circle(surface, (98, 225, 209), self.center, max(1, round(self.radius)))
