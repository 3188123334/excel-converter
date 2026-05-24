# CLAUDE.md

本项目是一个前后端分离的 Excel 转换工具。

用户通过 React 页面上传原始 Excel，后端使用 Python 读取、清洗、拆分、计算并生成标准 Excel，前端提供下载处理后文件的入口。

## 项目定位

本项目是普通 Web 工具，不是 Agent 项目。

严禁使用：

- Agent
- MCP
- LangChain
- LangGraph
- LLM 自动决策
- 数据库
- Celery
- Redis
- 异步任务队列

第一版只做同步转换：

```text
上传 Excel
    ↓
FastAPI 接收文件
    ↓
openpyxl 读取并转换
    ↓
生成处理后 Excel
    ↓
前端下载
```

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
- fetch API

第一版不引入复杂 UI 框架。

不要使用：

- Ant Design
- MUI
- Element Plus
- Tailwind
- Redux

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
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── convert_api.py
│   │   │   └── health_api.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── convert_service.py
│   │   └── core/
│   │       ├── __init__.py
│   │       ├── reader.py
│   │       ├── transformer.py
│   │       ├── parser.py
│   │       ├── calculator.py
│   │       ├── writer.py
│   │       ├── models.py
│   │       └── utils.py
│   └── tests/
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── index.html
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── api/
│       │   └── convert.ts
│       ├── components/
│       │   ├── UploadBox.tsx
│       │   ├── ConvertButton.tsx
│       │   ├── ResultCard.tsx
│       │   └── ErrorMessage.tsx
│       └── styles/
│           └── index.css
└── docs/
    └── transform_rules.md
```

## 后端接口

### GET /health

健康检查。

返回：

```json
{
  "status": "ok"
}
```

### POST /api/convert

上传 Excel 并转换。

请求：

```text
multipart/form-data
file: Excel 文件
```

响应：

```json
{
  "success": true,
  "filename": "处理后_xxx.xlsx",
  "download_url": "/api/download/处理后_xxx.xlsx"
}
```

### GET /api/download/{filename}

下载转换后的 Excel 文件。

## 文件存储规则

第一版不使用数据库。

上传文件保存到：

```text
data/input/
```

输出文件保存到：

```text
data/output/
```

文件名必须避免冲突，建议使用时间戳或 uuid。

不要覆盖用户上传的原始文件。

## 后端模块职责

### app/main.py

负责：

- 创建 FastAPI 应用
- 注册路由
- 配置 CORS
- 初始化必要目录

不要在 main.py 写 Excel 转换逻辑。

### app/config.py

负责：

- 项目路径配置
- 输入目录配置
- 输出目录配置
- 文件类型限制
- sheet 名配置

路径必须集中管理，不要在业务代码中到处写死。

### app/api/convert_api.py

负责：

- 接收上传文件
- 校验文件格式
- 保存上传文件
- 调用 convert_service
- 返回下载地址
- 提供下载接口

不要在 API 层写 Excel 转换细节。

### app/api/health_api.py

负责健康检查接口。

### app/services/convert_service.py

负责转换流程编排。

推荐流程：

```python
raw_rows = read_raw_excel(input_path)
output_rows = transform_rows(raw_rows)
write_output_excel(output_rows, output_path)
```

不要在 service 层写具体解析规则和公式。

### app/core/reader.py

负责读取原始 Excel。

职责：

- 打开 Excel
- 默认读取第一个 sheet
- 第 6 行作为表头
- 第 7 行开始读取数据
- 保留原始 Excel 行号
- 返回 RawRow 列表或 dict 列表

### app/core/transformer.py

负责核心转换流程。

职责：

- 判断行类型
- 过滤空行
- 过滤构件主行
- 过滤构件小计行
- 过滤合计行
- 维护当前构件编号
- 维护当前构件数
- 普通零件转换
- BH 拆分
- BOX 拆分
- 生成输出行

### app/core/parser.py

负责文本解析。

职责：

- 解析 PL 规格
- 解析 BH 规格
- 解析 BOX 规格
- 判断 s 类现场散件
- 判断型材或成品件

不要在 parser.py 中计算重量。

### app/core/calculator.py

负责计算。

职责：

- 总数
- 总长
- 下料长度
- 钢板理论重量
- s 类线密度重量
- 表净重
- 表毛重

所有公式必须集中放在这里。

### app/core/writer.py

负责输出 Excel。

职责：

- 创建 workbook
- 创建 sheet：整理
- 写入两行表头
- 写入 29 列数据
- 设置列宽
- 设置基础样式
- 保存文件

不要在 writer.py 里写转换规则。

### app/core/models.py

放数据结构。

可以使用 dataclass，例如：

- RawRow
- OutputRow
- ParsedPLSpec
- ParsedBHSpec
- ParsedBOXSpec

### app/core/utils.py

放通用工具函数。

例如：

- clean_text
- safe_int
- safe_float
- is_blank
- ensure_dir
- make_safe_filename

不要把业务规则放进 utils.py。

## Excel 转换规则

详细规则写在：

```text
docs/transform_rules.md
```

代码实现必须和该文档一致。

## 原始 Excel 结构

原始 Excel：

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

## 输出 Excel 结构

输出 sheet 名称：

```text
整理
```

正式字段共 29 列，顺序固定：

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

## 行过滤规则

### 构件主行

特点：

- 批次有值
- 构件编号有值
- 零件号为空
- 规格有值
- 数量有值

处理：

- 不输出
- 记录当前构件编号
- 记录当前构件数

### 零件明细行

特点：

- 零件号有值
- 规格有值
- 长度有值
- 数量有值

处理：

- 输出
- 继承当前构件编号
- 继承当前构件数

### 构件小计行

包含：

```text
构件小计
```

处理：

- 跳过

### 合计行

包含：

```text
合计
```

处理：

- 跳过

### 空行

主要字段为空时跳过。

## 序号规则

```text
序号 = 原始 Excel 行号 - 6
```

BH / BOX 拆分后的多行使用同一个序号。

## 普通零件规则

普通零件指规格不是 BH 开头，也不是 BOX 开头。

普通零件：

```text
1 行输入 → 1 行输出
```

规则：

```text
导入构件号 = 空
类型 = 空
导入零件号 = 零件号
截面型材 = 原始规格
左进 = 空
右进 = 空
下料长度 = 长度(mm)
```

## PL 解析规则

PL 格式：

```text
PL厚度*宽度
```

例如：

```text
PL8*96
```

处理：

```text
截面型材 = PL8*96
规格 = 8
宽度 = 96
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

拆成：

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

拆成：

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

## 数量计算

```text
总数 = 构件数 × 数量
总长 = 总数 × 长度(mm)
```

## 理论重量计算

### PL / BH / BOX 板件

```text
理单重 = 规格 × 宽度 × 长度(mm) × 7.85 / 1000000
理总重 = 理单重 × 总数
```

### s 类现场散件

零件号类似：

```text
b7-s-47
```

规则：

```text
规格 = 去掉 PL 前缀后的规格
宽度 = 空
比重 = 根据规格查表
理单重 = 比重 × 长度(mm) / 1000
理总重 = 理单重 × 总数
```

如果查不到比重：

- 比重为空
- 理单重取原始单毛重
- 记录 warning

### 型材 / 成品件

例如：

```text
C5
HN350*175*7*11
HW200*200*8*12
L80*5
```

规则：

```text
截面型材 = 原始规格
规格 = 原始规格
宽度 = 空
理单重 = 原始单毛重
理总重 = 理单重 × 总数
```

## 净重、毛重规则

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

保留原始净重、毛重、表面积。

```text
表净重 = 原始总净重 × 构件数
表毛重 = 原始总毛重 × 构件数
```

### BH / BOX 盖板行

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

## 前端要求

前端只负责：

- 上传文件
- 调用后端接口
- 显示转换状态
- 显示错误信息
- 下载结果文件

前端不负责：

- 解析 Excel
- 计算重量
- 判断 BH / BOX
- 处理业务规则

页面风格：

- 单页
- 浅灰背景
- 中间白色卡片
- 上传框
- 转换按钮
- 下载按钮
- 错误提示

## 测试要求

必须测试：

- PL 解析
- BH 解析
- BOX 解析
- s 类判断
- 总数计算
- 总长计算
- 理单重计算
- 构件主行过滤
- 构件编号继承
- 小计行过滤
- BH 拆分成两行
- BOX 拆分成两行

## 代码风格

- 函数名使用小写下划线
- 变量名表达业务含义
- 不要使用 a、b、tmp 这类模糊变量名
- 业务函数要有类型注解
- 复杂规则写注释
- 不要直接 print，使用 logging
- 不要硬编码绝对路径
- 不要静默吞掉异常
