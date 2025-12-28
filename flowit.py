#!/usr/bin/env python3.14

import dataclasses
from dataclasses import dataclass
from collections.abc import Callable
import enum
from enum import Enum, EnumType, global_enum
import functools
from typing import overload, Self, Any


def _print_assert[T](value: T, expected: T | str) -> None:
    if (type(expected) is str) and (not type(value) is str):
        print({repr(value), str(value)})
        assert {repr(value), str(value)} == {
            expected
        }, f"{{{repr(value)=}, {str(value)=}}} != {{{expected=}}}"
    else:
        print(value)
        assert value == expected, f"{value=} != {expected=}"


class _str_enum_auto_(Enum):
    value: str
    icon: str
    _value_: str

    @staticmethod
    def _generate_next_value_(name: str, *args: Any, **kwargs: Any) -> str:
        return name.lower()

    def __repr__(self: Self) -> str:
        return str(self)

    @classmethod
    def __init_subclass__(
        cls: type[Self], /, *, global_enum_update_str: bool = True, **kwargs: Any
    ) -> None:
        super().__init_subclass__(**kwargs)

        # No side effects
        enum.unique(cls)
        enum.verify(enum.UNIQUE)(cls)

        # Global and local mutations. Doesn't rely on returning a separate copy.
        _global_str_enum_(cls, update_str=global_enum_update_str)

        cls.__repr__ = cls.__str__  # type: ignore[method-assign]

    def __new__(cls: type[Self], value: str, icon: str) -> Self:
        self = object.__new__(cls)
        self._value_ = value

        return self

    def __init__(self: Self, value: str, icon: str) -> None:
        self.icon = icon

        return super().__init__()


@overload
def _global_str_enum_[E: Enum](
    enum_class: type[E], /, *, update_str: bool, **kwargs: Any
) -> type[E]: ...


@overload
def _global_str_enum_[E: Enum](enum_class: type[E], /, **kwargs: Any) -> type[E]: ...


@overload
def _global_str_enum_(
    *, update_str: bool, **kwargs: Any
) -> Callable[[type[Enum]], type[Enum]]: ...


@overload
def _global_str_enum_(**kwargs: Any) -> Callable[[type[Enum]], type[Enum]]: ...


def _global_str_enum_[E: Enum](
    enum_class: type[E] | None = None, /, *, update_str: bool = True, **kwargs: Any
) -> type[E] | Callable[[type[Enum]], type[Enum]]:
    if isinstance(enum_class, EnumType):
        return global_enum(enum_class, update_str=update_str, **kwargs)

    return functools.partial(global_enum, update_str=update_str, **kwargs)


class Color(_str_enum_auto_):
    RED = enum.auto(), "🟥"
    YELLOW = enum.auto(), "🟨"
    GREEN = enum.auto(), "🟩"
    BLUE = enum.auto(), "🟦"


RED = Color.RED


class Dir(_str_enum_auto_):
    UP = enum.auto(), "▲"
    DOWN = enum.auto(), "▼"
    LEFT = enum.auto(), "◀"
    RIGHT = enum.auto(), "▶"


UP = Dir.UP


@dataclass
class Cell:
    row: int = dataclasses.field(repr=False, kw_only=True)
    col: int = dataclasses.field(repr=False, kw_only=True)


@dataclass
class Chevron(Cell):
    color: Color
    dir: Dir


_print_assert(RED, "RED")
_print_assert(UP, "UP")
_print_assert(Chevron(RED, UP, row=0, col=0), "Chevron(color=RED, dir=UP)")
