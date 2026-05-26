# 武大电信教师评价平台

## 本地运行

```bash
python app.py
```

默认访问：`http://127.0.0.1:8000`

## 云部署（Render，推荐）

项目已内置以下部署文件：

- `Dockerfile`
- `.dockerignore`
- `render.yaml`

### 步骤

1. 把项目推到 GitHub 仓库
2. 登录 Render，选择 `New +` -> `Blueprint`
3. 选择你的 GitHub 仓库
4. Render 会自动读取 `render.yaml` 并创建服务
5. 在 Render 控制台把 `ADMIN_PASSWORD` 设置为你自己的强密码
6. 等待构建完成，打开 Render 提供的公网 URL

## 关键环境变量

- `HOST`：默认 `0.0.0.0`
- `PORT`：云平台会注入（本项目支持读取）
- `DB_PATH`：数据库文件路径（Render 建议 `/var/data/data.db`）
- `ADMIN_USERNAME`：管理员账号（默认 `admin`）
- `ADMIN_PASSWORD`：管理员密码（强烈建议在云端重设）

## 数据持久化说明

本项目使用 SQLite。已在 `render.yaml` 配置持久化磁盘挂载到 `/var/data`。
如果不挂载持久化磁盘，重建服务时评价数据会丢失。

## 项目结构

- `app.py`：后端服务 + API + SQLite 初始化
- `static/index.html`：首页
- `static/teacher.html`：教师详情页
- `static/index.js`：首页逻辑
- `static/teacher.js`：详情逻辑
- `static/styles.css`：样式
