from pydantic import BaseModel, ConfigDict


class BaseAuth(BaseModel):
    model_config = ConfigDict(frozen=True)
    secret: str


class DanbooruAuth(BaseAuth):
    login: str


class MoebooruAuth(BaseAuth):
    login: str


class GelbooruAuth(BaseAuth):
    user_id: int
