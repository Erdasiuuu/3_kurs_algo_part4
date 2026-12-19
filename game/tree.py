"""Квадродерево для поиска центров шаров в замкнутой области."""

from __future__ import annotations

from dataclasses import dataclass

from .ball import Ball


@dataclass(frozen=True)
class Rect:
    """Прямоугольник с началом в левом верхнем углу."""

    x: float
    y: float
    width: float
    height: float

    def contains(self, x: float, y: float) -> bool:
        """Проверить принадлежность точки с учётом границ."""
        return self.x <= x <= self.x + self.width and self.y <= y <= self.y + self.height

    def intersects(self, other: Rect) -> bool:
        """Проверить пересечение, включая касание."""
        return (self.x <= other.x + other.width and other.x <= self.x + self.width
                and self.y <= other.y + other.height and other.y <= self.y + self.height)


class QuadTree:
    """Индекс неподвижных центров. Перед перемещением удалите шар или отбросьте дерево."""

    def __init__(self, boundary: Rect, capacity: int = 4) -> None:
        """Создать пустой лист."""
        if capacity < 1:
            raise ValueError("Вместимость должна быть положительной")
        self._boundary = boundary
        self._capacity = capacity
        self._balls: dict[Ball, None] = {}
        self._children: tuple[QuadTree, ...] = ()

    @property
    def boundary(self) -> Rect:
        """Вернуть область узла."""
        return self._boundary

    @property
    def capacity(self) -> int:
        """Вернуть предел заполнения до деления."""
        return self._capacity

    @property
    def balls(self) -> tuple[Ball, ...]:
        """Вернуть шары текущего узла."""
        return tuple(self._balls)

    @property
    def children(self) -> tuple[QuadTree, ...]:
        """Вернуть потомков по строкам слева направо."""
        return self._children

    def _child(self, ball: Ball) -> QuadTree:
        """Отнести центр на оси деления к правой или нижней половине."""
        area = self.boundary
        right = ball.center.x >= area.x + area.width / 2
        bottom = ball.center.y >= area.y + area.height / 2
        return self.children[2 * bottom + right]

    def _split(self) -> None:
        """Разделить узел и перенести все центры в потомков."""
        area = self.boundary
        width, height = area.width / 2, area.height / 2
        self._children = tuple(
            QuadTree(Rect(x, y, width, height), self.capacity)
            for y in (area.y, area.y + height)
            for x in (area.x, area.x + width)
        )
        for ball in self._balls:
            self._child(ball).insert(ball)
        self._balls.clear()

    def insert(self, ball: Ball) -> bool:
        """Вставить шар, если его центр находится в области узла."""
        if not self.boundary.contains(*ball.center):
            return False
        if self.children:
            return self._child(ball).insert(ball)
        self._balls[ball] = None
        if len(self._balls) > self.capacity and self.boundary.width >= 4:
            self._split()
        return True

    def remove(self, ball: Ball) -> bool:
        """Удалить экземпляр по текущим координатам центра."""
        if self.children:
            return self._child(ball).remove(ball)
        if ball not in self._balls:
            return False
        del self._balls[ball]
        return True

    def query(self, area: Rect) -> list[Ball]:
        """Собрать центры из области, пропуская непересекающиеся ветви."""
        if not self.boundary.intersects(area):
            return []
        if self.children:
            return [ball for child in self.children for ball in child.query(area)]
        return [ball for ball in self._balls if area.contains(*ball.center)]

    def boundaries(self) -> list[Rect]:
        """Собрать границы всего поддерева, начиная с текущего узла."""
        result = [self.boundary]
        for child in self.children:
            result.extend(child.boundaries())
        return result
