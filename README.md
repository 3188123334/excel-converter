# Excel Converter

Excel Converter 是一个前后端分离的 Excel 转换工具。

用户在前端页面上传原始 Excel，后端自动读取、清洗、拆分、计算，并生成标准格式的处理后 Excel。

## 项目功能

第一版支持：

- 上传原始 Excel
- 后端自动转换 Excel
- 下载处理后的 Excel
- 生成固定格式的 `整理` sheet
- 过滤构件主行、构件小计行、合计行
- 继承构件编号和构件数
- 普通零件直接输出
- BH 零件拆分为 BH腹、BH盖
- BOX 零件拆分为 BOX腹、BOX盖
- 计算总数、总长、理单重、理总重、表净重、表毛重

第一版暂不支持：

- 数据库
- 用户登录
- 转换历史
- 左进、右进查图
- 异步任务队列
- Agent / MCP / LangChain / LangGraph

## 技术栈

### 后端

- Python 3.11+
- uv
- FastAPI
- Uvicorn
- openpyxl
- python-multipart
- pydantic
- pytest
- ruff

### 前端

- React
- TypeScript
- Vite
- 普通 CSS

## 项目结构

```text
excel-converter/
├── CLAUDE.md
├── README.md
├── DEVELOPMENT.md
├── .gitignore
├── data/
│   ├── input/
│   ├── output/
│   └── samples/
├── backend/
│   ├── pyproject.toml
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/
│   │   ├── services/
│   │   └── core/
│   └── tests/
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── index.html
│   └── src/
└── docs/
    └── transform_rules.md
```

## 启动后端

进入后端目录：

```bash
cd backend
```

安装依赖：

```bash
uv sync
```

启动服务：

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端地址：

```text
http://localhost:8000
```

健康检查：

```text
http://localhost:8000/health
```

正常返回：

```json
{
  "status": "ok"
}
```

## 启动前端

进入前端目录：

```bash
cd frontend
```

安装依赖：

```bash
npm install
```

启动开发服务：

```bash
npm run dev
```

前端地址：

```text
http://localhost:5173
```

## 使用流程

1. 打开前端页面：

```text
http://localhost:5173
```

2. 点击上传区域，选择原始 Excel 文件。

3. 点击：

```text
开始转换
```

4. 等待后端处理。

5. 转换成功后，点击：

```text
下载处理后文件
```

## 后端 API

### 健康检查

```http
GET /health
```

响应：

```json
{
  "status": "ok"
}
```

### 上传并转换 Excel

```http
POST /api/convert
```

请求类型：

```text
multipart/form-data
```

请求字段：

```text
file: Excel 文件
```

响应示例：

```json
{
  "success": true,
  "filename": "处理后_20260524_153000.xlsx",
  "download_url": "/api/download/处理后_20260524_153000.xlsx"
}
```

### 下载文件

```http
GET /api/download/{filename}
```

返回处理后的 Excel 文件。

## 文件存储

第一版不使用数据库。

上传文件保存到：

```text
data/input/
```

处理后的文件保存到：

```text
data/output/
```

样例文件可以放到：

```text
data/samples/
```

注意：业务 Excel 文件可能包含敏感数据，默认不要提交到 Git。

## Excel 输入结构

原始 Excel 结构：

```text
第 1 行 ~ 第 5 行：说明信息
第 6 行：原始表头
第 7 行开始：正式数据
```

原始表头包含：

```text
批次
构件编号
零件号
规格
长度(mm)
材质
数量
单净重(kg)
总净重(kg)
单毛重(kg)
总毛重(kg)
单表面积(㎡)
总表面积(㎡)
长度(mm)
宽度(mm)
高度(mm)
版本
```

## Excel 输出结构

输出 Excel 只有一个 sheet：

```text
整理
```

输出表头两行：

- 第 1 行：字段来源或计算说明
- 第 2 行：正式字段名
- 第 3 行开始：数据

正式字段共 29 列：

```text
序号
构件编号
构件数
导入构件号
类型
零件号
导入零件号
截面型材
规格
宽度
长度(mm)
左进
右进
下料长度
材质
数量
总数
总长
比重
理单重
理总重
单净重(kg)
总净重(kg)
表净重
单毛重(kg)
总毛重(kg)
表毛重
单表面积(㎡)
总表面积(㎡)
```

## 转换逻辑概览

### 1. 跳过说明行和表头

程序从原始 Excel 第 7 行开始读取数据。

第 1 到第 5 行是说明信息，第 6 行是原始表头，不进入输出表。

### 2. 构件主行

构件主行特点：

```text
批次有值
构件编号有值
零件号为空
规格有值
数量有值
```

处理方式：

```text
不输出
记录当前构件编号
记录当前构件数
```

后续零件明细行会继承当前构件编号和构件数。

### 3. 零件明细行

零件明细行特点：

```text
零件号有值
规格有值
长度有值
数量有值
```

处理方式：

```text
输出到处理后 Excel
构件编号 = 当前构件编号
构件数 = 当前构件数
```

### 4. 构件小计行

包含：

```text
构件小计
```

处理方式：

```text
跳过，不输出
```

### 5. 合计行

包含：

```text
合计
```

处理方式：

```text
跳过，不输出
```

## 序号规则

输出序号规则：

```text
序号 = 原始 Excel 行号 - 6
```

如果一条原始数据被拆成多条输出行，例如 BH 或 BOX，拆分后的多条输出行使用同一个序号。

## 普通零件规则

普通零件指规格不是 BH 开头，也不是 BOX 开头的零件。

普通零件：

```text
1 行输入 → 1 行输出
```

字段规则：

```text
导入构件号 = 空
类型 = 空
导入零件号 = 零件号
截面型材 = 原始规格
左进 = 空
右进 = 空
下料长度 = 长度(mm)
```

## PL 板件规则

PL 规格格式：

```text
PL厚度*宽度
```

例如：

```text
PL8*96
```

处理后：

```text
截面型材 = PL8*96
规格 = 8
宽度 = 96
```

理论重量：

```text
理单重 = 规格 × 宽度 × 长度(mm) × 7.85 / 1000000
理总重 = 理单重 × 总数
```

## BH 拆分规则

BH 格式：

```text
BH高度*翼缘宽度*腹板厚度*翼缘厚度
```

例如：

```text
BH300*200*8*14
```

拆成两行：

```text
BH腹
BH盖
```

### BH腹

```text
类型 = BH腹
导入构件号 = 构件编号
导入零件号 = 零件号 + BH腹
规格 = 腹板厚度
宽度 = 高度 - 2 × 翼缘厚度
数量 = 原始数量
```

### BH盖

```text
类型 = BH盖
导入构件号 = 构件编号
导入零件号 = 零件号 + BH盖
规格 = 翼缘厚度
宽度 = 翼缘宽度
数量 = 原始数量 × 2
```

## BOX 拆分规则

BOX 格式：

```text
BOX高度*宽度*腹板厚度*盖板厚度
```

例如：

```text
BOX600*600*24*24
```

拆成两行：

```text
BOX腹
BOX盖
```

### BOX腹

```text
类型 = BOX腹
导入构件号 = 构件编号
导入零件号 = 零件号 + BOX腹
规格 = 腹板厚度
宽度 = 高度 - 2 × 盖板厚度
数量 = 原始数量 × 2
```

### BOX盖

```text
类型 = BOX盖
导入构件号 = 构件编号
导入零件号 = 零件号 + BOX盖
规格 = 盖板厚度
宽度 = 宽度
数量 = 原始数量 × 2
```

## 左进、右进、下料长度

第一版不处理左进和右进。

统一规则：

```text
左进 = 空
右进 = 空
下料长度 = 长度(mm)
```

## 数量、总数、总长

### 数量

```text
普通零件：数量 = 原始数量
BH腹：数量 = 原始数量
BH盖：数量 = 原始数量 × 2
BOX腹：数量 = 原始数量 × 2
BOX盖：数量 = 原始数量 × 2
```

### 总数

```text
总数 = 构件数 × 数量
```

### 总长

```text
总长 = 总数 × 长度(mm)
```

## s 类现场散件

零件号类似：

```text
b7-s-47
```

这类零件特殊处理。

规则：

```text
规格 = 去掉 PL 前缀后的规格
宽度 = 空
比重 = 根据规格查表
理单重 = 比重 × 长度(mm) / 1000
理总重 = 理单重 × 总数
```

例如：

```text
PL6*30
```

处理为：

```text
规格 = 6*30
宽度 = 空
```

比重通过程序内置字典维护，例如：

```python
SECTION_WEIGHT_TABLE = {
    "6*30": 1.413,
}
```

如果找不到比重，第一版可以：

```text
比重为空
理单重取原始单毛重
记录 warning
```

## 型材 / 成品件

例如：

```text
C5
HN350*175*7*11
HW200*200*8*12
L80*5
```

这类不按 PL 板件公式计算。

规则：

```text
截面型材 = 原始规格
规格 = 原始规格
宽度 = 空
理单重 = 原始单毛重
理总重 = 理单重 × 总数
```

## 净重和毛重

### 普通零件

```text
单净重(kg) = 原始单净重
总净重(kg) = 原始总净重
表净重 = 总净重 × 构件数

单毛重(kg) = 原始单毛重
总毛重(kg) = 原始总毛重
表毛重 = 总毛重 × 构件数

单表面积(㎡) = 原始单表面积
总表面积(㎡) = 原始总表面积
```

### BH / BOX 腹板行

BH腹、BOX腹保留原始净重、毛重、表面积：

```text
单净重(kg) = 原始单净重
总净重(kg) = 原始总净重
表净重 = 原始总净重 × 构件数

单毛重(kg) = 原始单毛重
总毛重(kg) = 原始总毛重
表毛重 = 原始总毛重 × 构件数

单表面积(㎡) = 原始单表面积
总表面积(㎡) = 原始总表面积
```

### BH / BOX 盖板行

BH盖、BOX盖不继承原始净重、毛重、表面积：

```text
单净重(kg) = 空
总净重(kg) = 空
表净重 = 0

单毛重(kg) = 空
总毛重(kg) = 空
表毛重 = 0

单表面积(㎡) = 空
总表面积(㎡) = 空
```

## 后端开发

进入后端目录：

```bash
cd backend
```

安装依赖：

```bash
uv sync
```

启动：

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

运行测试：

```bash
uv run pytest
```

代码检查：

```bash
uv run ruff check .
```

## 前端开发

进入前端目录：

```bash
cd frontend
```

安装依赖：

```bash
npm install
```

启动：

```bash
npm run dev
```

构建：

```bash
npm run build
```

## 验收标准

项目完成时应满足：

- 后端可以启动
- 前端可以启动
- 前端可以上传 `.xlsx`
- 后端可以保存上传文件
- 后端可以生成处理后 Excel
- 前端可以下载处理后 Excel
- 输出 sheet 名称为 `整理`
- 输出字段顺序固定为 29 列
- 构件主行不输出
- 构件小计行不输出
- 合计行不输出
- 零件明细行继承构件编号
- 零件明细行继承构件数
- 普通零件输出 1 行
- BH 输出 2 行：BH腹、BH盖
- BOX 输出 2 行：BOX腹、BOX盖
- 左进为空
- 右进为空
- 下料长度等于长度(mm)
- 总数计算正确
- 总长计算正确
- 理单重计算正确
- 理总重计算正确
- BH/BOX 盖板行净重、毛重、表面积为空或 0

## 注意事项

1. 本项目第一版不使用数据库。
2. 前端不处理 Excel 业务逻辑。
3. 后端所有 Excel 处理逻辑都应放在 `backend/app/core/`。
4. 转换规则必须与 `docs/transform_rules.md` 保持一致。
5. 不要覆盖原始上传文件。
6. 不要把业务 Excel 文件提交到 Git。
7. 不要引入 Agent、MCP、LangChain、LangGraph。
