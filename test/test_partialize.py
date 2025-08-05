import pytest

from partialize import Pipe, lpartialize, pmap, rpartialize


def test_rpartialize():

    @rpartialize
    def test_func(a: int, b: int) -> tuple[int, int]:  
        return (a, b)

    p = test_func(5)

    assert p(10) == (10, 5)


def test_rpartialize_kwargs():
    @rpartialize
    def test_func(a, b, c='kwarg0'):
        return (a, b, c)


    p = test_func(10)

    assert p(5) == (5, 10, "kwarg0")

    p = test_func(c="c")

    assert p(5, 10) == (5, 10, "c")


def test_partialize_args_kwargs():
    @lpartialize
    def test_func(a, b, *args, c='kwarg0'):
        return (a, b, *args, c)

    p = test_func(0, 1, 2)
    assert p == (0, 1, 2, 'kwarg0')
    p = test_func(c="kwarg1")
    assert p(0, 1) == (0, 1, "kwarg1")


def test_partialize_args_required_kwarg():
    @lpartialize
    def test_func(a, *args, b, c="kwarg0"):
        return (a, *args, b, c)

    p = test_func(0, 1, b="foo")
    assert p == (0, 1, "foo", "kwarg0")
    p = test_func(b="foo", c="kwarg1")
    assert p(0) == (0, "foo", "kwarg1")


def test_partialize_required_kwarg():
    @lpartialize
    def test_func(a, b, *, d, c='kwarg0'):
        return (a, b, d, c)

    # we can call the function with full argument compliment
    p = test_func(0, 1, d="foo", c="bar")
    assert p == (0, 1, "foo", "bar")
    # we can call function without keyword arguments with defaults
    p = test_func(0, 1, d="foo")
    assert p == (0, 1, "foo", "kwarg0")

    # we can "lock in" parameters for later use.
    p = test_func(c="still")
    assert p(0, 1, d="here") == (0, 1, "here", "still")
    p = test_func(d="flames", c="slimes")
    p = p(0)
    assert p(1) == (0, 1, "flames", "slimes")


def test_pipe():
    assert (Pipe(5) | (lambda x: x + 5) | print) == Pipe(None)

    @rpartialize
    def add(lst, b):
        return (val + b for val in lst)

    assert (Pipe([0, 1, 2]) | add(5) | list) == Pipe([5, 6, 7])
    assert (Pipe([0, 1, 2]) | add(5) | sum | str) == Pipe("18")


def test_pmap():

    @rpartialize
    def add(a, b):
        return a + b

    assert (Pipe([0, 1, 2]) | pmap(add(10)) | list == Pipe([10, 11, 12]))