# AGENTS.md

本仓库是 IE6700 课程项目的 MongoDB 版本(`ie6700-mongo`),与 `IE6700-py`(MySQL 版)对应。面向人的说明见 `README.md`,这里只写 agent 需要知道的部分。

## 目录

- `src/ie6700_mongo/`:CLI 与加载、查询代码。入口是 `cli.py`(`ie6700-mongo` 与 `python -m ie6700_mongo`)。
- `mongo/seed/*.json`:5 个集合的种子数据(users、items、purchase_requests、orders、reviews,共 43 条文档)。`mongo/reset.sh`、`mongo/db.sh` 是沙箱辅助脚本,说明见 `mongo/README.md`。
- `queries/*.yaml`:每个查询一个文件,包含 MongoDB 聚合管道和它必须返回的结果。覆盖 E0 与 P1 至 P6。
- `docs/`:`DocumentModel.md`(集合与字段)、`problems/`(六个问题的说明与状态表)、`Submission.md`(课程提交稿)。
- `tests/`:单元测试在顶层;`tests/integration/` 需要已加载的数据库。
- `docker-compose.yaml`、`Dockerfile`:MongoDB 8.0 沙箱与 app 镜像。
- `Prompts/`:生成本应用结构时用过的提示词和 OpenSpec 记录。只是记录,应用不使用它。

## 命令

```bash
python -m pip install -e ".[test]"          # 在 .venv 中安装
python -m pytest tests                      # 单元测试(不需要数据库)
python -m pytest tests/integration -v       # 需要 MONGODB_URI 且数据库已加载
docker compose up -d --wait mongo           # 启动沙箱
ie6700-mongo load                           # 只能在空数据库上运行
ie6700-mongo status
ie6700-mongo run queries/                   # 运行全部查询文件并检查结果
```

CI 在 `.github/workflows/`:`ci.yml` 在 Linux、Windows、macOS 上测试 Python 3.10 与 3.13;`mongo-validation.yml` 启动 MongoDB 容器,加载数据并运行全部查询。

## 约定与陷阱

- **不要改 `mongo/seed/*.json` 的数据,除非任务明确要求**。改动后要同步更新 `tests/expected/row_counts.json`,以及受影响的查询结果(`queries/*.yaml`)。
- 查询文件中的 `expect` 是检查基准。改查询时要重新核对结果,不要为了通过而改 `expect`。
- `load` 拒绝在已有数据的数据库上运行。要重新加载,先用 `mongo/reset.sh --load` 重建沙箱。
- 只支持 `mongodb://`,不支持 `mongodb+srv://`。`.env` 中的密码不要打印,错误信息里显示为 `***`。
- `docs/Submission.md` 含有小组成员的联系方式。不要把它的内容复制到其他文件、日志或外部服务中。
- `docs/problems/README.md` 中的状态表与 `queries/` 目录的文件并不总是同步。修改时以两者的真实内容为准,不要只改一处。

## 提交与推送

- 工作流形态是 `local-hub-source-2way`(见 mono 根目录 `.hagicode/monospecs.yaml`)。默认分支是 `main`。
- 提交前先 `git pull --rebase origin main`,再推送到 `origin`。GitHub 上的 `main` 由机器人也会提交,`.gitea/workflows/sync-main-2way.yml` 负责双向同步。
- 不要 force push,不要直接推送到 `github` 远端。
- 提交和推送只在用户要求时进行。提交信息遵循 Conventional Commits 加范围。
