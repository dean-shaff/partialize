from dataclasses import dataclass
from enum import StrEnum
import functools
import inspect
import logging
from typing import Any, Self
from collections.abc import Callable


__all__ = [
    "lpartialize",
    "rpartialize"
]

__version__ = "0.2.0"

module_logger = logging.getLogger(__name__)


class Bind(StrEnum):
    Right = "right"
    Left = "left"


@dataclass(frozen=True)
class Pipe:
    obj: Any
    def __or__(self, func: Callable) -> Self:
        return self.__class__(func(self.obj))



@dataclass
class Partial:
    func: Callable
    args: tuple[Any, ...]
    kwargs: dict[str, Any]
    bind: Bind

    def __call__(self, *args, **kwargs):
        match self.bind:
            case Bind.Right:
                new_args = args + self.args
            case Bind.Left:
                new_args = self.args + args
        new_kwargs = self.kwargs | kwargs 
        try:
            return self.func(*new_args, **new_kwargs)
        except TypeError: 
            return self.init_args_kwargs(self.func, new_args, new_kwargs, self.bind)


    @classmethod
    def init_args_kwargs(cls, func, args, kwargs, bind):
        return functools.wraps(func)(cls(func, args, kwargs, bind))

    @classmethod
    def init(cls, func, bind: Bind):
        sig = inspect.signature(func)
        ba = sig.bind_partial()
        ba.apply_defaults()
        kwargs = ba.kwargs
        if "args" in kwargs and sig.parameters["args"].kind is inspect.Parameter.VAR_POSITIONAL:
            del kwargs["args"]
        return cls.init_args_kwargs(func, ba.args, kwargs, bind)


def rpartialize(func):
    return Partial.init(func, Bind.Right)


def lpartialize(func):
    return Partial.init(func, Bind.Left)


def pmap(func):
    def _inner(it):
        return map(func, it)
    return _inner