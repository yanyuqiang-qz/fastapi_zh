from pydantic import BaseModel,Field,constr
from typing import Optional

#接下来是用户相关的类

#这个是注册的验证
class UserRegister(BaseModel):
    username:str=Field(
        ...,
        pattern=r'^[a-zA-Z0-9\u4e00-\u9fa5]+$',
        min_length=6,
        description='用户名至少6位，包含字母、数字或中文'
    )
    password:str=constr(min_length=8)

#这个是登录的验证
class UserLogin(BaseModel):
    username: str
    password: str

#这个是登录注册的统一响应
class ResponseModel(BaseModel):
    code:int
    message:str
    data:Optional[dict]=None

#接下来是任务的增删改查的相关类

#这个是基类
class ProjectBase(BaseModel):
    title: str = Field(
        ...,
        max_length=100
    )
    description: Optional[str] = None
    status: Optional[str] = Field(
        'todo',
        pattern=r'^(todo|doing|done)$'
    )

#这个是创建类
class ProjectCreate(ProjectBase):
    pass

#这个是更新类
class ProjectUpdate(BaseModel):
    title: Optional[str]=None
    description: Optional[str] = None
    status: Optional[str] = Field(
        None,
        pattern=r'^(todo|doing|done)$'
    )

#这个是任务的响应类
class ProjectOut(ProjectBase):
    id:int

    #这个是增删改查在响应时必须要加的Config类
    class Config:
        from_attributes=True

#接下来是大模型的相关类

#这个是调用大模型对应的类
class Monnshot(BaseModel):
    msg:str=Field(
        ...,
        max_length=50,
        example="你好"
    )
    max_tokens: int = Field(
        2000,
        ge=100,
        le=8000
    )
    temperature: float = Field(
        0.6,
        ge=0,
        le=1
    )

#这个是大模型的响应类
class Report(BaseModel):
    code:int
    message:str
    data:Optional[str]=None