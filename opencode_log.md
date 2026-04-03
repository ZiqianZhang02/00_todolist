# ToDoList 项目日志

## 2024-04-03

### 项目初始化
- 创建项目目录结构
- 设计系统架构 (FastAPI + SQLite + 纯HTML前端)
- 设计API接口和数据库表结构

### 后端实现
- `database.py`: 数据库配置
- `models.py`: SQLAlchemy 模型定义
- `main.py`: FastAPI 主程序

### 前端实现
- `frontend/index.html`: 单页面应用

### 运行
- 后端运行命令: `python -m uvicorn main:app --host 0.0.0.0 --port 8000`
- 访问地址: http://localhost:8000