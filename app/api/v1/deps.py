from typing import Annotated

from fastapi import Query

LimitParam = Annotated[int, Query(ge=1, le=100, description="Максимальное количество элементов в ответе")]
OffsetParam = Annotated[int, Query(ge=0, description="Количество элементов для пропуска перед выдачей")]
