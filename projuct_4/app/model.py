from sqlalchemy import Column,Integer,String,Text,ForeignKey
from .basemodel import Base

#这个是登录注册需要的用户类
class User(Base):
    __tablename__='user'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)

#这个是个人任务里面的任务需要的类
class Project(Base):
    __tablename__='project'
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    # todo(待办) / doing(进行中) / done(已完成)
    status = Column(String(20), default='todo')
    owner_id = Column[int](Integer, ForeignKey('user.id'), nullable=True)