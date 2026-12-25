from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class Page(Generic[T]):
    """One page of a list. A ``for`` goes through this page, then asks for the next ones."""

    items: list[T]
    """The items of this page only."""

    total_items: int
    """The number of items in all the pages."""

    _load_next: Callable[[], Page[T]] | None = field(default=None, repr=False)

    def next(self) -> Page[T] | None:
        return self._load_next() if self._load_next else None

    def __iter__(self) -> Iterator[T]:
        page: Page[T] | None = self
        while page:
            yield from page.items
            page = page.next()
