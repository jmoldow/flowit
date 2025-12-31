#!/usr/bin/env python3.14

from abc import ABC, abstractmethod
import dataclasses
from dataclasses import dataclass
from collections.abc import Callable
import enum
from enum import Enum, EnumType, global_enum
import functools
from typing import overload, Self, Any, ClassVar, Literal, TypeVar, Generic, Never, cast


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

    def __str__(self: Self) -> str:
        return self.icon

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

        cls.__str__ = _str_enum_auto_.__str__  # type: ignore[method-assign]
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


type ANY_TYPE = Literal["ANY"]
ANY: ANY_TYPE = "ANY"


class Color(_str_enum_auto_):
    RED = enum.auto(), "🟥"
    YELLOW = enum.auto(), "🟨"
    GREEN = enum.auto(), "🟩"
    BLUE = enum.auto(), "🟦"
    WHITE = enum.auto(), "⬜"

    @property
    def is_filled(self: Self) -> bool:
        return self is not Color.WHITE

    @property
    def fill(self: Self) -> Fill:
        return Fill.from_is_filled(self.is_filled)


RED = Color.RED
YELLOW = Color.YELLOW
WHITE = Color.WHITE


class Dir(_str_enum_auto_):
    UP = enum.auto(), "▲"
    DOWN = enum.auto(), "▼"
    LEFT = enum.auto(), "◀"
    RIGHT = enum.auto(), "▶"


UP = Dir.UP


class Fill(_str_enum_auto_):
    FILL = enum.auto(), "X"
    UNFILL = enum.auto(), " "

    @property
    def is_filled(self: Self) -> bool:
        match self:
            case Fill.FILL:
                return True
            case Fill.UNFILL:
                return False

    @property
    def reversed(self: Self) -> Fill:
        return self.from_is_filled(not self.is_filled)

    @classmethod
    def from_is_filled(cls, is_filled: bool) -> Fill:
        return cls.FILL if is_filled else cls.UNFILL

    @classmethod
    def from_color(cls, color: Color) -> Fill:
        return cls.from_is_filled(color.is_filled)


F_co = TypeVar("F_co", Literal[Fill.FILL], Literal[Fill.UNFILL], covariant=True)
F = TypeVar("F", Literal[Fill.FILL], Literal[Fill.UNFILL])


class Mutation(Generic[F_co], ABC):
    color: Color | ANY_TYPE
    fill: F_co

    @abstractmethod
    def allowed(self, allowed: Mutation[F] | None) -> bool:
        raise NotImplementedError


@dataclass(frozen=True, eq=True, order=True)
class FillM(Mutation[Literal[Fill.FILL]]):
    color: Color | ANY_TYPE
    fill: Literal[Fill.FILL] = dataclasses.field(
        default=Fill.FILL, init=False, repr=False
    )

    def allowed(self, allowed: Mutation[F] | None) -> bool:
        return (
            isinstance(allowed, Mutation)
            and self.fill is allowed.fill
            and (self == allowed or allowed.color is ANY)
        )


@dataclass(frozen=True, eq=True, order=True)
class UnfillM(Mutation[Literal[Fill.UNFILL]]):
    color: Color
    fill: Literal[Fill.UNFILL] = dataclasses.field(
        default=Fill.UNFILL, init=False, repr=False
    )

    def allowed(self, allowed: Mutation[F] | None) -> bool:
        return self == allowed


# @dataclass(frozen=True, eq=True, order=True)
# class NoneM(Mutation[Never]):
#    color: ANY_TYPE = dataclasses.field(default=ANY_TYPE, init=False, repr=False)
#    fill: ANY_TYPE = dataclasses.field(default=ANY_TYPE, init=False, repr=False)
#
#    def allowed(self, allowed: Mutation[F] | None) -> bool:
#        raise NotImplementedError


class CellABC(ABC):
    # @property
    # @abstractmethod
    # def row(self: Self) -> int: ...

    # @property
    # @abstractmethod
    # def col(self: Self) -> int: ...

    # @property
    # @abstractmethod
    # def tgt(self: Self) -> Color: ...

    # @property
    # @abstractmethod
    # def color(self: Self) -> Color: ...

    row: int
    col: int
    tgt: Color
    color: Color
    frozen: bool = False

    @property
    def is_filled(self: Self) -> bool:
        return self.frozen or self.color.is_filled

    @property
    def fill(self: Self) -> Fill:
        return Fill.from_is_filled(self.is_filled)

    @property
    def satisfied(self: Self) -> bool:
        return self.frozen or (self.color is self.tgt)

    @property
    def allowed_mutation(
        self: Self,
    ) -> Mutation[F] | UnfillM | FillM | None:
        if self.frozen:
            return None
        elif self.is_filled:
            return cast(Mutation[Literal[Fill.UNFILL]], UnfillM(self.color))

            return UnfillM(self.color)

        else:
            return cast(Mutation[Literal[Fill.FILL]], FillM(ANY))

            return FillM(ANY)

    def can_mutate(self, mutation: Mutation[F]) -> bool:
        return (
            mutation.allowed(cast(Mutation[F], allowed_mutation))
            if isinstance((allowed_mutation := self.allowed_mutation), Mutation)
            else False
        )

        return (
            (not self.frozen)
            and (self.fill is not mutation.fill)
            and (
                mutation.fill.is_filled
                or (self.fill.is_filled and (self.color is mutation.color))
            )
        )

        if self.frozen:
            return False
        elif self.fill is mutation.fill:
            return False
        elif self.fill.is_filled and not mutation.fill.is_filled:
            return self.color is mutation.color
        else:
            return mutation.fill.is_filled and not self.fill.is_filled

    @abstractmethod
    def __repr__(self: Self) -> str:
        raise NotImplementedError


@dataclass(frozen=True)
class FrozenCellABC(CellABC, ABC):
    _: dataclasses.KW_ONLY
    color: Color = dataclasses.field(default=WHITE, kw_only=True)
    tgt: Color = dataclasses.field(default=WHITE, kw_only=True, repr=False)
    row: int = dataclasses.field(repr=False, kw_only=True)
    col: int = dataclasses.field(repr=False, kw_only=True)
    frozen: Literal[True] = dataclasses.field(default=True, init=False, repr=False)
    is_filled: Literal[True] = dataclasses.field(default=True, init=False, repr=False)
    fill: Literal[Fill.FILL] = dataclasses.field(
        default=Fill.FILL, init=False, repr=False
    )
    satisfied: Literal[True] = dataclasses.field(default=True, init=False, repr=False)

    def __post_init__(self: Self) -> None:
        if self.tgt is WHITE and self.color is not WHITE:
            object.__setattr__(self, "tgt", self.color)

        if self.color is WHITE and self.tgt is not WHITE:
            object.__setattr__(self, "color", self.tgt)

        assert self.tgt is self.color

    def __repr__(self: Self) -> str:
        return f"{self.__class__.__name__}({self.color}{self._repr_suffix_})"

    @property
    def _repr_suffix_(self: Self) -> str:
        return ""


@dataclass(frozen=True, repr=False)
class Chevron(FrozenCellABC):
    dir: Dir

    @property
    def _repr_suffix_(self: Self) -> str:
        return f"{self.dir}"


@dataclass(frozen=True, repr=False)
class FROZENWHITE(FrozenCellABC):
    color: Literal[Color.WHITE] = dataclasses.field(default=Color.WHITE, init=False)
    tgt: Literal[Color.WHITE] = dataclasses.field(default=Color.WHITE, init=False)

    def __init__(self, *, row: int, col: int, **kwargs: Any) -> None:
        super().__init__(color=WHITE, tgt=WHITE, row=row, col=col)

    def __repr__(self: Self) -> str:
        return "⬜"


@dataclass(frozen=False, repr=False)
class Cell(CellABC):
    tgt: Color = dataclasses.field()
    _: dataclasses.KW_ONLY
    color: Color = dataclasses.field(default=WHITE, kw_only=True)
    row: int = dataclasses.field(repr=False, kw_only=True)
    col: int = dataclasses.field(repr=False, kw_only=True)
    frozen: Literal[False] = dataclasses.field(default=False, init=False, repr=False)

    def __repr__(self: Self) -> str:
        r = ""

        if self.satisfied:
            r += str(self.color)
        else:
            r += f"t{self.tgt}"

            if self.is_filled:
                r += f"c{self.color}"

        return f"{self.__class__.__name__}({r})"


_print_assert(RED, "🟥")
_print_assert(UP, "▲")
_print_assert(Chevron(UP, color=RED, row=0, col=0), "Chevron(🟥▲)")
_print_assert(FROZENWHITE(row=0, col=0), "⬜")
_print_assert(Cell(RED, row=0, col=0), "Cell(t🟥)")
_print_assert(Cell(RED, color=YELLOW, row=3, col=4), "Cell(t🟥c🟨)")
