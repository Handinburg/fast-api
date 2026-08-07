from fastapi import FastAPI
import routers

app = FastAPI()

app.include_router(routers.router)

#错误处理 规范返回错误 400 参数错误404 资源不存在409 数据冲突500 服务器错误 见查询单个练手

#项目拆分

#依赖注入

#ORM

#第二学期：用户注册 登录密码 哈希 JWT权限 PostgreSQL Alembic 数据库迁移 Docker 测试 部署……