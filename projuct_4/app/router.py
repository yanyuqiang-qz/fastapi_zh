from fastapi import APIRouter,Depends,File,UploadFile
from sqlalchemy.orm import Session
from .model import User,Project
from .utils import pass_wod,jwt_response,decode_msg
from datetime import timedelta
from .basemodel import get_db
from .pymodel import UserRegister,UserLogin,ResponseModel,ProjectCreate,ProjectUpdate,ProjectOut,Monnshot, Report
import os
from typing import List,Optional

#首先获取到jwt配置中的时间配置
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES') or 30)

#创建接口
router=APIRouter(
    prefix="/api",
    tags=["api"],
)

#接下来是有关用户的接口

#注册接口
@router.post("/register",response_model=ResponseModel)
def register(
        user: UserRegister,
        db: Session = Depends(get_db)
):
    user_name = db.query(User).filter(User.username == user.username).first()
    if user_name:
        return ResponseModel(code=400, message="该用户名已经存在")
    password_hash = pass_wod.hash(user.password)
    user_x = User(
        username=user.username,
        password=password_hash
    )
    db.add(user_x)
    db.commit()
    db.refresh(user_x)

    return ResponseModel(
        code=200,
        message="注册成功"
    )

#登录接口
@router.post("/login",response_model=ResponseModel)
def Login(
        user:UserLogin,
        db: Session = Depends(get_db)
):
    user_name = db.query(User).filter(User.username == user.username).first()
    if (not user_name) or (not pass_wod.verify(user.password, user_name.password)):
        return ResponseModel(
            code=400,
            message="用户名或者密码错误"
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt_response(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )

    return ResponseModel(
        code=200,
        message="登录成功",
        data={
            "access_token": access_token,
            "token_type": "Bearer"
        }
    )

#接下来是有关任务的增删改查的接口

#创建任务的接口
@router.post("/projects",response_model=ProjectOut)
def create_project(
        project: ProjectCreate,
        db: Session = Depends(get_db)
):
    project_x = Project(
        title=project.title,
        description=project.description,
        status=project.status
    )
    db.add(project_x)
    db.commit()
    db.refresh(project_x)

    return project_x

#查找任务的接口，这个是查找多个任务用的
#有两个参数:skip=0,limit=100
#注意，因为是查找多个任务，所以在定义响应时需要使用到List
@router.get("/projects",response_model=List[ProjectOut])
def get_project(
        skip:int=0,
        limit:int=100,
        db: Session = Depends(get_db)
):
    projects = db.query(Project).offset(skip).limit(limit).all()
    return projects

#更新任务的接口
@router.put("/projects/{project_id}",response_model=ProjectOut)
def update_project(
        project_id:int,
        project: ProjectUpdate,
        db: Session = Depends(get_db)
):
    project_x = db.query(Project).filter(Project.id == project_id).first()
    if not project_x:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="没有找到任何任务，请添加任务")
    x = project.model_dump(exclude_unset=True)
    for key, value in x.items():
        setattr(project_x, key, value)
    db.add(project_x)
    db.commit()
    db.refresh(project_x)

    return project_x

#这个是删除任务的接口
@router.delete("/projects/{project_id}",response_model=ResponseModel)
def delete_project(
        project_id:int,
        db: Session = Depends(get_db)
):
    project_x = db.query(Project).filter(Project.id == project_id).first()
    if not project_x:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="没有找到任何任务，请添加任务")
    db.delete(project_x)
    db.commit()

    return ResponseModel(code=200, message="删除成功")

#接下来是与大模型调用有关的接口

#调用大模型的接口
@router.get("/chat",response_model=Report)
def chat(
        msg: str,
        max_tokens: int = 2000,
        temperature: float = 0.6
):
    chat_x = Monnshot(
        msg=msg,
        max_tokens=max_tokens,
        temperature=temperature
    )
    chat_x_x = decode_msg(chat_x)

    return Report(
        code=200,
        message="调用成功",
        data=chat_x_x
    )

#接下来是文件上传的接口

#文件上传的接口
@router.post("/relevant",response_model=ResponseModel)
async def get_relevant(
        file: UploadFile = File(...),
        filename:Optional[str] = None,
):
    wen = "file_wenjian"
    if not os.path.exists(wen):
        os.makedirs(wen)
    file_filename = filename if filename else file.filename
    file_filename = os.path.basename(file_filename)
    file_path = os.path.join(wen, file_filename)
    with open(file_path, 'wb') as f:
        f.write(await file.read())

    return ResponseModel(
        code=200,
        message='文件上传成功'
    )