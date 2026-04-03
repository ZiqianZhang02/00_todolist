# ToDoList 项目

一个基于 FastAPI + SQLite 的任务管理应用，支持任务的新增、编辑、删除、附件上传、状态筛选和关键词搜索功能。

## 1. 系统架构

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Browser   │────▶│   FastAPI   │────▶│   SQLite    │
│   (HTML/CSS/│     │   Backend   │     │  Database   │
│    JS)      │◀────│             │◀────│             │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Uploads   │
                    │  Directory  │
                    └─────────────┘
```

- **前端**: 纯 HTML/CSS/JS，单页面应用
- **后端**: FastAPI (Python Web 框架)
- **数据库**: SQLite (文件数据库，重启后数据持久化)
- **文件存储**: 本地文件系统

## 2. API 接口设计

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/tasks | 获取任务列表（支持筛选和搜索） |
| POST | /api/tasks | 创建新任务 |
| PUT | /api/tasks/{id} | 更新任务 |
| DELETE | /api/tasks/{id} | 删除任务 |
| POST | /api/tasks/{id}/attachment | 上传附件 |
| GET | /api/tasks/{id}/attachment/{filename} | 下载附件 |
| DELETE | /api/tasks/{id}/attachment/{filename} | 删除附件 |

### 查询参数 (GET /api/tasks)
- `status`: 筛选状态 (all/pending/completed)
- `keyword`: 关键词搜索（搜索标题和描述）

## 3. 数据库表结构

### tasks 表
| 字段 | 类型 | 描述 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| title | VARCHAR(255) | 任务标题 |
| description | TEXT | 任务描述 |
| completed | BOOLEAN | 完成状态 |
| due_date | DATETIME | 截止日期 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### attachments 表
| 字段 | 类型 | 描述 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| task_id | INTEGER | 外键，关联任务 |
| filename | VARCHAR(255) | 文件名 |
| filepath | VARCHAR(500) | 文件路径 |
| created_at | DATETIME | 上传时间 |

## 4. 启动方式

### 后端
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 前端
打开浏览器访问 http://localhost:8000