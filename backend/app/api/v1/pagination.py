"""The shared page shape.

One paging shape for every list (DEV-API-09); no route invents its own.
"""

from fastapi import Query
from pydantic import BaseModel


class Page[Item](BaseModel):
    """One page of a list."""

    items: list[Item]
    page: int
    page_size: int
    total: int


class PageParams(BaseModel):
    """The paging parameters of a list."""

    page: int = 1
    page_size: int = 20


def page_params(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> PageParams:
    """Read the paging parameters from the query string."""
    return PageParams(page=page, page_size=page_size)
