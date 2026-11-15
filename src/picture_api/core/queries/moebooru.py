from typing import NotRequired

from picture_api.core.queries.base import PoolDetailQuery


class MoebooruPoolDetailQuery(PoolDetailQuery):
    page: NotRequired[int]
