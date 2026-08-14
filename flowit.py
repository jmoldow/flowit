#!/usr/bin/env python3.14

from abc import ABC, abstractmethod
import dataclasses
from dataclasses import dataclass
from collections.abc import Callable, Iterable, Iterator
import itertools
from itertools import chain
import enum
from enum import Enum, EnumType, global_enum
import functools
from typing import (
    overload,
    Self,
    Any,
    ClassVar,
    Literal,
    TypeVar,
    Generic,
    Never,
    cast,
    NamedTuple,
    override,
    SupportsIndex,
)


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

    @override
    @staticmethod
    def _generate_next_value_(name: str, *args: Any, **kwargs: Any) -> str:
        return name.lower()

    @override
    def __str__(self: Self) -> str:
        return self.icon

    @override
    def __repr__(self: Self) -> str:
        return str(self)

    @override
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

    @classmethod
    def _str_enum_auto___new__(cls: type[Self], value: str, icon: str) -> Self:
        self = object.__new__(cls)
        self._value_ = value

        return self

    def __new__(cls: type[Self], value: str, icon: str) -> Self:
        return cls._str_enum_auto___new__(value, icon)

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


class Delta(NamedTuple):
    row: Literal[-1] | Literal[0] | Literal[1]
    col: Literal[-1] | Literal[0] | Literal[1]

    def __neg__(self: Self) -> Self:
        return self._replace(row=-self.row, col=-self.col)

    def __pos__(self: Self) -> Self:
        return self


class Dir(_str_enum_auto_):
    value: str
    icon: str
    delta: Delta
    _value_: str

    def __new__(cls: type[Self], value: str, icon: str, delta: Delta) -> Self:
        return cls._str_enum_auto___new__(value=value, icon=icon)

    def __init__(self: Self, value: str, icon: str, delta: Delta) -> None:
        super().__init__(value=value, icon=icon)
        self.delta = delta

    UP = enum.auto(), "▲", Delta(row=-1, col=0)
    DOWN = enum.auto(), "▼", Delta(row=1, col=0)
    LEFT = enum.auto(), "◀", Delta(row=0, col=-1)
    RIGHT = enum.auto(), "▶", Delta(row=0, col=1)

    def __neg__(self: Self) -> Self:
        match self:
            case Dir.UP:
                return Dir.DOWN
            case Dir.DOWN:
                return Dir.UP
            case Dir.LEFT:
                return Dir.RIGHT
            case Dir.RIGHT:
                return Dir.LEFT

    def __pos__(self: Self) -> Self:
        return self


UP = Dir.UP


class Fill(_str_enum_auto_):
    FILL = enum.auto(), "X"
    UNFILL = enum.auto(), " "

    def __neg__(self: Self) -> Fill:
        return self.reversed

    def __pos__(self: Self) -> Self:
        return self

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


F_co = TypeVar("F_co", Literal[Fill.FILL], Literal[Fill.UNFILL], Fill, covariant=True)
F = TypeVar("F", Literal[Fill.FILL], Literal[Fill.UNFILL], Fill)


class MutationABC(Generic[F_co], ABC):
    # color: Color | ANY_TYPE
    # fill: F_co

    @property
    @abstractmethod
    def color(self: Self) -> Color | ANY_TYPE:
        raise NotImplementedError

    @property
    @abstractmethod
    def fill(self: Self) -> F_co:
        raise NotImplementedError

    @abstractmethod
    def allowed(self, allowed: MutationABC[F] | None) -> bool:
        raise NotImplementedError


@dataclass(frozen=True, eq=True, order=True)
class FillM(MutationABC[Literal[Fill.FILL]]):
    color: Color | ANY_TYPE
    fill: Literal[Fill.FILL] = dataclasses.field(
        default=Fill.FILL, init=False, repr=False
    )

    @override
    def allowed(self, allowed: MutationABC[Fill] | None) -> bool:
        return isinstance(allowed, MutationABC) and (
            (self.fill is allowed.fill) and (self == allowed or allowed.color is ANY)
        )


@dataclass(frozen=True, eq=True, order=True)
class UnfillM(MutationABC[Literal[Fill.UNFILL]]):
    color: Color
    fill: Literal[Fill.UNFILL] = dataclasses.field(
        default=Fill.UNFILL, init=False, repr=False
    )

    def __neg__(self: Self) -> FillM:
        return FillM(color=self.color)

    def __pos__(self: Self) -> Self:
        return self

    @override
    def allowed(self, allowed: MutationABC[F] | None) -> bool:
        return self == allowed


type Mutation = FillM | UnfillM


class Coord(NamedTuple):
    row: int
    col: int

    @classmethod
    def new(cls: type[Self], *, row: int, col: int) -> Self:
        if row < 0:
            raise ValueError(f"Coord.new: Coord.row must be non-negative, got: {row=}")
        elif col < 0:
            raise ValueError(f"Coord.new: Coord.col must be non-negative, got: {col=}")

        return cls(row=row, col=col)

    @override
    def __add__(self: Self, other: object) -> Self:
        if isinstance(other, Delta):
            return self.__class__.new(
                row=self.row + other.row, col=self.col + other.col
            )
        elif isinstance(other, Dir):
            return self + other.delta
        elif isinstance(other, Chevron):
            return self + other.dir.delta

        return NotImplemented

    def __radd__(self: Self, other: object) -> Self:
        return self.__add__(other)

    def __sub__(self: Self, other: object) -> Self:
        if isinstance(other, Delta | Dir):
            return self + (-other)
        elif isinstance(other, Chevron):
            return self + (-other.dir.delta)

        return NotImplemented


def coord(*, row: int, col: int) -> Coord:
    return Coord.new(row=row, col=col)


class CellABC(ABC):

    # @property
    # @abstractmethod
    # def tgt(self: Self) -> Color: ...

    # @property
    # @abstractmethod
    # def color(self: Self) -> Color: ...

    # coord: Coord
    tgt: Color
    color: Color
    # frozen: bool = False

    # @property
    # @abstractmethod
    # def coord(self: Self) -> Coord:
    #    raise NotImplementedError

    @property
    @abstractmethod
    def frozen(self: Self) -> bool:
        return False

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
    ) -> Mutation | None:
        if self.frozen:
            return None
        elif self.is_filled:
            return UnfillM(self.color)

        else:
            return FillM(ANY)

    def can_mutate(self, mutation: MutationABC[F]) -> bool:
        return (
            mutation.allowed(allowed_mutation)
            if isinstance((allowed_mutation := self.allowed_mutation), MutationABC)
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
    @override
    def __repr__(self: Self) -> str:
        raise NotImplementedError


@dataclass(frozen=True)
class FrozenCellABC(CellABC, ABC):
    _: dataclasses.KW_ONLY
    color: Color = dataclasses.field(default=WHITE, kw_only=True)
    tgt: Color = dataclasses.field(default=WHITE, kw_only=True, repr=False)
    # coord: Coord = dataclasses.field(repr=False, kw_only=True)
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

    @override
    def __repr__(self: Self) -> str:
        return f"{self.__class__.__name__}({self.color}{self._repr_suffix_})"

    @property
    def _repr_suffix_(self: Self) -> str:
        return ""


@dataclass(frozen=True, repr=False)
class Chevron(FrozenCellABC):
    dir: Dir

    @override
    @property
    def _repr_suffix_(self: Self) -> str:
        return f"{self.dir}"


@dataclass(frozen=True, repr=False)
class Circle(FrozenCellABC):

    @override
    @property
    def _repr_suffix_(self: Self) -> str:
        return "○"


@dataclass(frozen=True, repr=False)
class FROZENWHITE(FrozenCellABC):
    color: Literal[Color.WHITE] = dataclasses.field(default=Color.WHITE, init=False)
    tgt: Literal[Color.WHITE] = dataclasses.field(default=Color.WHITE, init=False)

    # def __init__(self, coord: Coord, **kwargs: Any) -> None:
    #     super().__init__(color=WHITE, tgt=WHITE, coord=coord, **kwargs)
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(color=WHITE, tgt=WHITE, **kwargs)

    @override
    def __repr__(self: Self) -> str:
        return "⬜"


@dataclass(frozen=False, repr=False)
class Cell(CellABC):
    tgt: Color = dataclasses.field()
    _: dataclasses.KW_ONLY
    color: Color = dataclasses.field(default=WHITE, kw_only=True)
    # coord: Coord = dataclasses.field(repr=False, kw_only=True)
    frozen: Literal[False] = dataclasses.field(default=False, init=False, repr=False)

    @override
    def __repr__(self: Self) -> str:
        return f"{self.__class__.__name__}(t{self.tgt}{"c" if self.is_filled else "u"}{self.color})"


class GridRow(list[CellABC]):
    cells: int

    def __init__(
        self, iterable: Iterable[CellABC] | CellABC, /, *args: CellABC
    ) -> None:
        if isinstance(iterable, CellABC):
            iterable = [iterable]

        if args:
            iterable = chain(iterable, args)
        super().__init__(iterable)

        if not self:
            raise ValueError("GridRow must be non-empty")

        self.cells = len(self)


@dataclass(frozen=True, eq=True, order=True)
class Col:
    col: int


class Grid(list[GridRow]):
    rows: int
    cols: int

    @overload
    def __init__(
        self,
        iterable: Iterable[GridRow] | list[list[CellABC]],
        /,
    ) -> None: ...

    @overload
    def __init__(
        self,
        iterable: GridRow | list[CellABC],
        row2: GridRow | list[CellABC],
        /,
        *rows: GridRow | list[CellABC],
    ) -> None: ...

    def __init__(
        self,
        iterable: Iterable[GridRow] | list[list[CellABC]] | GridRow | list[CellABC],
        row2: GridRow | list[CellABC] | None = None,
        /,
        *rows: GridRow | list[CellABC],
    ) -> None:
        if row2 is not None:
            assert isinstance(iterable, GridRow | list) and isinstance(
                iterable[0], CellABC
            )
            super().__init__(
                chain(
                    [
                        (
                            iterable
                            if isinstance(iterable, GridRow)
                            else GridRow(cast(list[CellABC], iterable))
                        ),
                        row2 if isinstance(row2, GridRow) else GridRow(row2),
                    ],
                    (
                        (row if isinstance(row, GridRow) else GridRow(row))
                        for row in rows
                    ),
                )
            )
        else:
            super().__init__(iterable)

        #        it1: Iterator = (
        #            item if isinstance(item, GridRow) else GridRow(item)
        #            for item in chain(iterable, args)
        #        )
        #        it2: Iterable[GridRow] | list[list[CellABC]]
        #        if isinstance(iterable, GridRow | list) and isinstance(iterable[0], CellABC):
        #            it2 = [cast(GridRow | list[CellABC], iterable)]
        #        else:
        #            it2 = cast(Iterable[GridRow] | list[list[CellABC]], iterable)
        #        del iterable
        #
        #        if args:
        #            it2 = chain(cast(Iterable[GridRow], it2), args)

        if not self:
            raise ValueError("Grid must be non-empty")

        self.rows = len(self)
        self.cols = len(self[0])

        for row in self:
            if row.cells != self.cols:
                raise ValueError(
                    f"Grid must have all rows with the same number of cells {self.cols=}, got a row with {row.cells=} cells: {row}"
                )

    @overload
    def __getitem__(self, index: Col, /) -> Iterable[CellABC]: ...

    @overload
    def __getitem__(self, index: SupportsIndex, /) -> GridRow: ...

    @overload
    def __getitem__(self, index: slice[Any, Any, Any], /) -> list[GridRow]: ...

    @overload
    def __getitem__(self, coord: Coord, /) -> CellABC: ...

    @override
    def __getitem__(
        self, index: Col | SupportsIndex | slice[Any, Any, Any] | Coord, /
    ) -> Iterable[CellABC] | GridRow | list[GridRow] | CellABC:
        if isinstance(index, Col):
            return (row[index.col] for row in self)
        elif isinstance(index, Coord):
            return self[index.row][index.col]

        return super().__getitem__(index)

    @override
    def __repr__(self: Self) -> str:
        return "[\n  " + ",\n  ".join(repr(row) for row in self) + ",\n]"


_print_assert(RED, "🟥")
_print_assert(UP, "▲")
_print_assert(-UP, "▼")
_print_assert(FrozenCellABC(color=RED), "FrozenCellABC(🟥)")
_print_assert(Chevron(UP, color=RED), "Chevron(🟥▲)")
_print_assert(FROZENWHITE(), "⬜")
_print_assert(Cell(RED), "Cell(t🟥u⬜)")
_print_assert(Cell(RED, color=YELLOW), "Cell(t🟥c🟨)")
_print_assert(Cell(RED, color=RED), "Cell(t🟥c🟥)")
_print_assert(UP.delta, "Delta(row=-1, col=0)")
_print_assert(coord(row=1, col=1), "Coord(row=1, col=1)")
_print_assert(coord(row=1, col=1) + UP.delta, "Coord(row=0, col=1)")
try:
    (coord(row=1, col=1) + UP.delta) + UP.delta
except ValueError as e:
    _print_assert(
        repr(e), "ValueError('Coord.new: Coord.row must be non-negative, got: row=-1')"
    )

print(
    Grid(
        [
            [Cell(RED), Cell(YELLOW)],
            [Cell(YELLOW), Cell(RED)],
            [Circle(color=RED), Circle(color=RED)],
        ]
    ),
    # "[[Cell(t🟥u⬜), Cell(t🟨u⬜)], [Cell(t🟨u⬜), Cell(t🟥u⬜)]]",
)
_print_assert(
    Grid([GridRow([FROZENWHITE()]), GridRow([FROZENWHITE()])])[Coord(row=0, col=0)],
    "⬜",
)
