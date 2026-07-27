# LangGraph 自部署镜像
# 基于 python:3.12-slim + uv 安装依赖，uvicorn 启动 FastAPI
FROM python:3.12-slim

# 安装 uv（Astral 官方推荐方式，不污染 site-packages）
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

WORKDIR /app

# 先复制依赖清单，利用 Docker 层缓存
COPY pyproject.toml uv.lock ./

# 安装运行时依赖（不含 dev 组的 pytest 等）
# --frozen 锁定 uv.lock，--no-dev 跳过 dev 依赖，--no-install-project 不把当前项目当包装
RUN uv sync --frozen --no-dev --no-install-project

# 复制项目源码与运行时所需资产
COPY src ./src
COPY config ./config
COPY assets ./assets
COPY scripts ./scripts

# 运行时环境变量
# HOST=0.0.0.0 让 uvicorn 监听容器外可访问；COZE_WORKSPACE_PATH 用于定位 config/assets
ENV HOST=0.0.0.0 \
    COZE_WORKSPACE_PATH=/app \
    PYTHONPATH=/app/src \
    PORT=5050

EXPOSE 5050

# 直接用 uvicorn 启动（绕过 scripts/http_run.sh 的 load_env，自部署不依赖 coze_workload_identity）
CMD ["uv", "run", "python", "src/main.py", "-m", "http", "-p", "5050"]
