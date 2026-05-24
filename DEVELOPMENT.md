# DEVELOPMENT.md

本文档定义 Excel Converter 项目的开发规范。

## 项目类型

本项目是一个前后端分离的 Excel 转换工具。

- 前端：React + TypeScript + Vite
- 后端：FastAPI + openpyxl
- 包管理：后端使用 uv，前端使用 npm
- 第一版不使用数据库
- 第一版不使用异步任务队列
- 第一版不处理左进、右进查图

## 禁止事项

严禁引入：

- Agent
- MCP
- LangChain
- LangGraph
- LLM 自动决策
- 数据库
- Celery
- Redis
- 复杂 UI 框架

## 目录职责

### backend/app/api

只负责 HTTP 接口。

禁止在这里写 Excel 转换规则。

### backend/app/services

负责流程编排。

推荐流程：

```python
raw_rows = read_raw_excel(input_path)
output_rows = transform_rows(raw_rows)
write_output_excel(output_rows, output_path)
```

### backend/app/core

负责 Excel 转换核心逻辑。

- reader.py：读取 Excel
- parser.py：解析规格和零件类型
- calculator.py：计算重量、数量、长度
- transformer.py：转换主逻辑
- writer.py：写出 Excel
- models.py：数据模型
- utils.py：通用工具

## 代码规范

- 函数使用小写下划线命名
- 变量名必须表达业务含义
- 函数应有类型注解
- 复杂业务逻辑必须写注释
- 不能用 print 调试，应使用 logging
- 不能硬编码绝对路径
- 不能静默吞掉异常

## Excel 规则维护

所有业务转换规则必须写在：

```text
docs/transform_rules.md
```

代码实现必须与规则文档保持一致。

## 测试要求

至少覆盖：

- PL 规格解析
- BH 规格解析
- BOX 规格解析
- s 类零件判断
- 总数计算
- 总长计算
- 理论重量计算
- 构件主行过滤
- 构件编号继承
- 构件数继承
- 小计行过滤
- BH 拆分
- BOX 拆分

## 后端启动

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 前端启动

```bash
cd frontend
npm install
npm run dev
```

## 验收标准

- 前端可以上传 `.xlsx`
- 后端可以接收文件
- 后端可以生成处理后 Excel
- 前端可以下载结果文件
- 输出 sheet 名称为“整理”
- 输出字段顺序固定为 29 列
- 核心转换规则测试通过
