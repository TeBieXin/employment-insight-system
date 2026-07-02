# 基于招聘大数据与生成式 AI 的就业洞察系统——毕业设计材料

> 本文档根据仓库代码与结构整理，用于后续扩写为毕业论文（摘要、绪论、需求、设计、实现、测试、总结等章节）。文中 API Key、数据库密码等请在论文或附录中自行脱敏处理。

---

## 一、项目概述

### 1.1 项目名称与定位

**就业洞察系统（Employment Insight System）** 是一套面向求职者与就业指导场景的 Web 应用：以多平台招聘数据为基础，提供职位检索、多维度统计分析可视化，并集成阿里云通义千问（DashScope）大语言模型，实现就业问答、行业趋势解读、简历与岗位匹配分析、多轮模拟面试与评估报告。

### 1.2 建设目标

- **数据层**：汇聚结构化职位数据（薪资、城市、学历、经验、技能等），支撑统计与可视化。
- **应用层**：提供用户注册登录、权限标识（JWT）、业务 API 与统一响应封装。
- **智能层**：在真实统计数据之上叠加 LLM 的归纳、建议与对话能力，形成“数据 + AI”的就业辅助闭环。

### 1.3 仓库结构（逻辑划分）

| 目录 | 职责 |
|------|------|
| `frontend/` | Vue 3 + Vite 单页应用，Element Plus UI，ECharts / 词云等可视化 |
| `backend/employment-backend/` | Spring Boot 3 后端，REST API，MyBatis-Plus，JWT，文件解析与 AI 调用 |
| `crawler/` | Scrapy 爬虫工程，多数据源抓取，清洗与 MySQL 批量入库（含连接池、去重等） |

---

## 二、研究背景与意义（论文绪论可用）

### 2.1 背景

在线招聘平台数据规模大、字段异构，人工难以快速把握薪资分布、区域热度与技能需求结构。与此同时，生成式 AI 在自然语言理解与内容生成方面能力突出，适合用于报告撰写、简历点评与模拟面试等交互场景。

### 2.2 意义

- **对求职者**：一站式查看市场数据，获得针对性简历优化与面试练习反馈。
- **对教学与科研**：体现数据采集、清洗入库、统计分析、前后端分离与第三方 AI API 集成的完整工程链条，具备毕设/论文的完整叙事。

---

## 三、需求分析

### 3.1 用户角色

- **访客/注册用户**：注册、登录、退出；访问需登录的分析与 AI 功能（前端路由守卫 + Token）。

### 3.2 功能性需求

1. **用户与认证**：注册（用户名/邮箱唯一性校验）、登录（密码校验、账号状态）、JWT 签发与落库、退出时作废 Token。
2. **职位数据**：分页列表、关键词与城市/薪资/学历/经验筛选、详情查询、职位总数统计。
3. **统计分析 API**：城市职位分布、薪资区间分布、技能标签统计、城市平均薪资、学历/经验/公司类型与薪资关系、技能与薪资关系、区域明细、简化省份聚合等。
4. **可视化前端**：数据看板、职位列表、薪资分析、技能分析、区域分析等页面（ECharts 等）。
5. **AI 能力**：
   - 通用就业助手对话；
   - 指定行业：先由数据库聚合统计文本，再调用大模型生成结构化行业趋势报告；
   - 简历与 JD 匹配分析（支持上传 PDF/Word/TXT 解析正文）；
   - 多轮模拟面试（固定 5 轮）、每轮简短点评、结束生成 JSON 结构评估报告（解析失败时有默认报告兜底）。
6. **数据采集**：Scrapy 多蜘蛛（如前程无忧、智联、BOSS 等，以仓库内实现为准），管道写入 MySQL，批量缓冲与去重。

### 3.3 非功能性需求

- 接口统一结果封装、全局异常处理；跨域配置。
- 上传文件类型与大小限制；数据库连接池（HikariCP）；爬虫侧连接池与批量写入。
- 前端请求超时时间加长（AI 类接口耗时较高）。

---

## 四、系统总体设计

### 4.1 架构风格

**前后端分离 + RESTful API**。前端通过 `/api` 代理访问后端；后端负责业务逻辑、持久化与外部 AI 调用；爬虫独立运行，向同一 MySQL 业务库或约定库表写入数据。

### 4.2 逻辑架构（分层）

```
[ 浏览器 / Vue SPA ]
        | HTTP (JSON)
        v
[ Spring Boot 控制器层 ]
        |
        v
[ 服务层：用户 / 职位统计 / AI ]
        |
        +---> MyBatis-Plus / JdbcTemplate --> MySQL (job_data, user, user_token, skill_tag 等)
        |
        +---> RestTemplate --> 通义千问 DashScope HTTP API
```

### 4.3 模块划分

| 模块 | 后端主要类/包 | 前端主要视图 |
|------|----------------|--------------|
| 用户 | `UserController`, `UserServiceImpl`, `JwtUtil`, `PasswordUtil` | `Login.vue`, `Register.vue` |
| 职位与统计 | `JobDataController`, `JobDataServiceImpl` | `JobList.vue`, `Dashboard.vue`, `SalaryAnalysis.vue`, `SkillAnalysis.vue`, `RegionAnalysis.vue` |
| AI 对话与行业/简历 | `AIController`, `AIService`, `FileParseUtil` | `AIChat.vue`, `IndustryTrend.vue`, `ResumeMatch.vue` |
| 模拟面试 | `AIInterviewController`, `AIService`（面试流程） | `AIInterview.vue` |
| 数据采集 | `crawler/spiders/*`, `pipelines/mysql_pipeline.py` | （无，离线/独立运行） |

---

## 五、技术选型说明（论文“相关技术”章节）

### 5.1 后端

- **Java 17**，**Spring Boot 3.5.x**
- **MyBatis-Plus**：实体与 `job_data` 等表映射、分页查询
- **Spring JDBC `JdbcTemplate`**：复杂聚合统计 SQL，减少 XML 映射负担
- **MySQL**，**HikariCP** 连接池
- **JJWT**：HS512 等算法签发 Token（具体算法以 `JwtUtil` 为准）
- **Apache POI / PDFBox**：简历文件解析
- **Hutool、Fastjson2、Lombok**：工具与序列化

### 5.2 前端

- **Vue 3**，**Vue Router 5**，**Pinia**
- **Vite 7** 构建
- **Element Plus** 组件库
- **Axios** 请求封装（请求头携带 `Authorization`，统一处理 401 等）
- **ECharts 6**、**echarts-wordcloud**：图表与词云

### 5.3 爬虫

- **Scrapy**
- **PyMySQL**、**DBUtils 连接池**：批量写入与缓冲刷新
- 自定义 **UA**、**重试**、**代理** 等中间件（以 `crawler/middlewares/` 为准）

### 5.4 大模型（概要）

- **模型**：阿里云通义千问 **`qwen-plus`**（DashScope 文本生成服务）
- **调用方式**：`AIService` 通过 **RestTemplate** 调用 HTTP API，鉴权为 `Authorization: Bearer {api-key}`
- **接口地址**：`https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation`
- **是否训练/微调**：**否**。本项目仅做云端 **推理（Inference）**，未进行预训练、微调、SFT 或本地部署
- **消息结构**：请求体含 `model`、`input.messages`（`system` + `user` 角色）、`parameters.result_format: message`；响应解析 `output.choices[0].message.content`

实现类：`backend/employment-backend/src/main/java/com/employment/service/AIService.java`

---

## 六、大模型集成与提示词工程（论文「关键技术 / 系统实现」重点）

> 本系统 AI 部分的核心工作量在于：**分场景 Prompt 设计 + 业务上下文注入 + 输出格式约束 + API 返回后处理**，而非自研或训练大模型。

### 6.1 集成方式说明（答辩三句话可用）

1. **模型与用法**：未自研大模型，通过 Spring Boot 调用通义千问 `qwen-plus` 的 DashScope 文本生成 HTTP API，按业务场景使用不同 System/User 提示词。
2. **是否训练**：未对大模型做任何训练或微调，能力依赖云端通用模型，本系统负责 API 推理与业务编排。
3. **系统定位**：底座是招聘大数据采集、统计与可视化；大模型是叠在真实数据之上的智能分析与交互层，**提示词构建是 AI 子系统的核心工作之一**。

### 6.2 总体 Prompt 设计框架

采用业界常见的 **五要素模板**，在代码中映射为 `system` 与 `user` 两条消息（模拟面试部分步骤为单条 `user` 消息）：

| 模板要素 | 英文参考 | 在本项目中的体现 |
|----------|----------|------------------|
| 角色 | Role / Persona | 就业助手、行业分析师、HR 专家、岗位面试官 |
| 任务 | Task | 列出 3～4 条具体职责 |
| 约束 | Constraints | 客观、简洁、数据驱动、可执行、禁止废话等 |
| 上下文 | Context | SQL 统计摘要、简历+JD、对话历史、轮次与考察方向 |
| 输出格式 | Output Format | 固定章节、评分规则、仅 JSON、仅输出问题 |

**设计原则**：不同功能使用 **不同 System 提示词 + 不同 User 模板**，避免「万能 Prompt」导致回答发散、格式不统一或难以对接前端展示。

### 6.3 分场景提示词设计（与源码对应）

#### 6.3.1 AI 就业助手（通用对话）

- **入口**：`POST /api/ai/chat` → `AIService.chat(userMessage)` + `buildSystemPrompt()`
- **System 要点**：
  - 角色：专业就业指导助手，熟悉职位/薪资/技能市场
  - 任务：答疑、职业建议、趋势分析、学习路径推荐
  - 约束：专业准确、条理清晰、简洁、结合案例、态度友好
- **User**：用户输入的原始问题
- **特点**：开放式对话，**不强制固定章节**，靠 System 约束领域与风格

#### 6.3.2 行业趋势分析（数据 + 生成，Prompt 最关键）

- **入口**：`POST /api/ai/industry-trend` → 先 `getIndustryStatistics()`，再 `analyzeIndustryTrend()`
- **System**（`buildIndustryAnalysisPrompt()`）：
  - 角色：行业分析师 + 就业市场专家
  - 任务：基于**真实招聘数据**分析热招岗位、技能、薪酬，预测趋势并给建议
  - 约束：数据驱动、结构清晰、建议可执行、可用表格/列表
- **User**（`String.format` 动态拼接）：
  1. **上下文注入**：`industryData`（职位总量、热招 TOP5、技能 TOP8、薪资区间、热门城市等，来自 MySQL 聚合）
  2. **输出模板**：强制 5 段——行业概况 → 热招岗位 → 核心技能 → 薪酬分析 → 就业建议
- **价值**：可表述为 **「结构化统计文本 + 强格式 User Prompt」** 的轻量数据增强，降低模型脱离数据胡编的风险

#### 6.3.3 简历–JD 匹配分析

- **入口**：`upload-resume` 解析文件 → `resume-match` → `analyzeResumeMatch()`
- **System**（`buildResumeMatchPrompt()`）：
  - 角色：HR + 职业规划专家
  - 任务：匹配度分析、优劣势、简历优化、技能路径
  - 约束：评分客观、硬技能+软技能、建议可执行、学习路径循序渐进
- **User**：
  - 上下文：`【目标职位】`、`【职位描述 JD】`、`【候选人简历】`（经 POI/PDFBox 解析的纯文本）
  - **输出模板（8 节）**：匹配度 0–100 → 等级（90+/70–89/50–69/&lt;50）→ 已匹配技能 → 缺失技能 → 优势 → 优化建议 → 技能提升路径 → 面试准备建议

#### 6.3.4 AI 模拟面试（多段 Prompt + 流程编排）

面试流程在 `AIService` 中按步骤切换 **不同 User Prompt**（多数调用 `chat(prompt)`，未统一使用独立 System）：

| 步骤 | 方法/时机 | Prompt 设计要点 | 输出约束 |
|------|-----------|-----------------|----------|
| 开始面试 | `startInterview` | 资深【岗位】面试官 + JD + 第 1 题要求 | **只输出问题**，无其他内容 |
| 每轮反馈 | `continueInterview` | 评估候选人当前回答 | **2～3 句**点评 |
| 下一题 | `continueInterview` | 轮次、**对话历史**、不重复、可追问 + `getQuestionTypeByRound` | **只输出问题** |
| 结束报告 | 第 5 轮后 | 完整对话 + **严格 JSON 模板** | **仅 JSON**，禁止多余文字 |

**轮次与考察方向（业务规则写入 Prompt）**：

| 轮次 | 建议考察方向 |
|------|----------------|
| 1 | 自我介绍或基础知识 |
| 2 | 核心技术能力 |
| 3 | 项目经验深挖 |
| 4 | 场景题或问题解决能力 |
| 5 | 职业规划或综合素质 |

**API 调用后处理**：`extractJson()` 提取 JSON → Jackson 解析为 `InterviewReport`；失败则 `getDefaultReport()` 兜底，保证前端可展示。

### 6.4 调用 API 前后的系统工作（非「只调一次 API」）

```mermaid
flowchart LR
  A[调用前] --> B[DashScope API]
  B --> C[调用后]
  A --> A1[SQL 聚合 / 简历解析 / 多轮状态]
  C --> C1[文本展示 / JSON 解析 / 默认报告兜底]
```

| 阶段 | 典型工作 |
|------|----------|
| **调用前** | 行业：SQL 统计并拼接 `industryData`；简历：文件解析为文本；面试：维护轮次、历史、考察方向 |
| **调用中** | 组装 `messages`、设置 `model`、Bearer 鉴权、超时与异常处理 |
| **调用后** | 提取 `content`、面试 JSON 解析、解析失败兜底、封装 `Result` 返回前端 |

### 6.5 系统核心定位（「基于大模型」如何表述）

建议论文表述为：

> **基于招聘大数据的就业洞察系统，以大语言模型 API 为智能分析与交互层；通过场景化提示词工程将通用模型约束为就业领域助手。**

| 层次 | 内容 | 是否依赖自研模型 |
|------|------|------------------|
| 数据核心 | 爬虫入库、`job_data` / `skill_tag`、聚合 SQL、ECharts 可视化 | 否 |
| 业务核心 | 职位检索、多维统计分析 | 否 |
| 智能增强 | Prompt 编排 + 上下文注入 + 格式约束 + 后处理 | 是（仅 API） |

**创新点可写**：分场景 Prompt 模板、行业分析「库内统计 + LLM 报告」、简历八段式结构化输出、面试多轮 Prompt 与 JSON 报告解析。

**不足与展望可写**：未采用向量 RAG、面试上下文可改为服务端 Session、JSON 输出可增加重试/Schema 校验、Prompt 版本管理与 A/B 测试等。

---

## 七、前后端交互、AI 对接与可视化实现（论文「系统实现」重点）

### 7.1 前后端如何交互

#### 7.1.1 通信方式与代理

- **架构**：前后端分离，浏览器只访问 Vue 开发服务器（默认 `5173`），业务请求统一走 **`/api` 前缀**。
- **开发代理**：`frontend/vite.config.js` 将 `/api` 代理到 `http://localhost:8080`，避免浏览器跨域问题。
- **生产部署**：构建后的静态资源由 Nginx 等托管，同样将 `/api` 反向代理到 Spring Boot（`8080`）。
- **跨域**：后端 `CorsConfig` 配置 `CorsFilter`，允许跨域方法与请求头（开发/联调备用）。

#### 7.1.2 统一请求封装

前端 `src/api/request.js` 基于 **Axios** 创建实例：

| 配置项 | 说明 |
|--------|------|
| `baseURL` | `'/api'`，与后端 `@RequestMapping("/api/...")` 对齐 |
| `timeout` | `120000` ms，适配 AI 类接口耗时较长 |
| 请求拦截 | 从 `localStorage` 读取 `token`，写入 Header `Authorization` |
| 响应拦截 | 判断 `res.code === 200` 为成功，否则 `ElMessage` 报错；HTTP 401 清 token 并跳转登录 |

#### 7.1.3 统一响应格式

后端 `Result<T>` 封装 JSON：

```json
{ "code": 200, "message": "success", "data": { ... } }
```

失败时 `code` 为 500 等，`message` 为错误说明。前端拦截器返回的已是 `response.data`（即整个 Result），业务代码使用 **`res.data`** 取载荷（如 `res.data.reply`、`res.data.token`）。

#### 7.1.4 API 模块划分（前端 → 后端）

| 前端模块 | 文件 | 后端 Controller | 典型用途 |
|----------|------|-----------------|----------|
| 用户 | `api/user.js` | `UserController` `/api/user/*` | 注册、登录、退出、用户信息 |
| 职位与统计 | `api/job.js` | `JobDataController` `/api/jobs/*` | 列表、详情、各类 `stats/*` |
| AI | `api/ai.js` | `AIController`、`AIInterviewController` | 对话、行业、简历、面试 |

#### 7.1.5 认证与路由守卫

```mermaid
sequenceDiagram
  participant U as 用户浏览器
  participant V as Vue Router
  participant A as Axios /api
  participant S as Spring Boot

  U->>V: 访问 /dashboard
  V->>V: requiresAuth ? 检查 localStorage.token
  alt 无 token
    V-->>U: 重定向 /login
  else 有 token
    U->>A: GET/POST + Authorization
    A->>S: HTTP 请求
    S-->>A: Result JSON
    A-->>U: res.data 渲染页面
  end
```

- **登录**：`Login.vue` 调用 `login()` → 将 `res.data.token`、`res.data` 用户信息存入 `localStorage` → `router.push('/dashboard')`。
- **路由**：`router/index.js` 中 `meta.requiresAuth: true` 的页面在 `beforeEach` 中校验 token；已登录用户访问 `/login` 会重定向到看板。
- **布局**：`App.vue` 登录/注册页全屏展示；其余页面为侧边栏菜单 + `router-view` 主内容区。

#### 7.1.6 典型交互流程示例

**职位看板（纯数据，不经 AI）**

1. `Dashboard.vue` → `getJobCount()`、`getCityStats()`、`getSalaryStats()`  
2. GET `/api/jobs/count`、`/stats/city`、`/stats/salary`  
3. 后端 `JdbcTemplate` / MyBatis 查 MySQL → `Result.success(list)`  
4. 前端 `res.data` 驱动 ECharts `setOption`

**行业趋势（数据 + AI）**

1. `IndustryTrend.vue` → `analyzeIndustryTrend(industry)`  
2. POST `/api/ai/industry-trend`，body `{ industry }`  
3. 后端先 SQL 聚合再调 DashScope → `ChatResponse(reply, timestamp)`  
4. 前端 `analysisResult = res.data.reply`，`v-html` 格式化展示

---

### 7.2 后端如何与 AI 交互

#### 7.2.1 调用链路

```mermaid
sequenceDiagram
  participant C as AIController / AIInterviewController
  participant S as AIService
  participant D as JobDataService / FileParseUtil
  participant API as DashScope API

  C->>S: 业务方法(chat / analyzeIndustryTrend / ...)
  opt 需要库内数据
    S->>D: getIndustryStatistics / 解析简历
    D-->>S: 统计文本 / 简历正文
  end
  S->>S: 组装 system + user Prompt
  S->>API: RestTemplate POST JSON
  API-->>S: 原始 JSON 字符串
  S->>S: 解析 output.choices[0].message.content
  S-->>C: 文本或 InterviewResponse
  C-->>前端: Result.success(data)
```

- **入口**：`AIController`（`/api/ai/*`）、`AIInterviewController`（`/api/ai/interview/*`）。
- **核心类**：`AIService`，读取 `application.yml` 中 `dashscope.api-key`、`dashscope.model`。
- **HTTP 客户端**：`RestTemplate.exchange`，非流式；一次请求等待完整响应。

#### 7.2.2 请求体结构（发往 DashScope）

| 字段 | 内容 |
|------|------|
| `model` | 如 `qwen-plus` |
| `input.messages` | `[{role: system, content}, {role: user, content}]` 或面试场景仅 user |
| `parameters.result_format` | `message` |
| Header | `Content-Type: application/json`，`Authorization: Bearer {apiKey}` |

#### 7.2.3 各业务在后端的 AI 调用差异

| 功能 | 后端入口 | AI 调用前 | AIService 方法 |
|------|----------|-----------|----------------|
| 就业助手 | `POST /ai/chat` | 无 | `chat(message)` + 默认 system |
| 行业趋势 | `POST /ai/industry-trend` | `getIndustryStatistics` | `analyzeIndustryTrend` |
| 简历匹配 | `POST /ai/resume-match` | 可选先 `upload-resume` 解析 | `analyzeResumeMatch` |
| 模拟面试 | `POST /ai/interview/start|continue` | 前端维护对话历史字符串 | `startInterview` / `continueInterview` |

---

### 7.3 AI 返回数据的处理（后端 + 前端）

#### 7.3.1 后端：从 DashScope 原始响应到业务对象

**步骤 1 — 解析 HTTP 响应体（`AIService.chat`）**

1. `ObjectMapper.readTree(responseBody)` 得到 `JsonNode`。  
2. 若存在错误 `code` 字段 → 返回友好错误文案字符串。  
3. 否则取 `output.choices[0].message.content` → **纯文本 `String`**。  
4. 网络异常或非 2xx → catch 后返回「服务不可用」类提示，不抛到前端 500（由 Controller 再包一层）。

**步骤 2 — 封装为统一 VO 返回前端**

| 场景 | 封装类型 | 字段说明 |
|------|----------|----------|
| 对话 / 行业 / 简历 | `ChatResponse` | `reply`：模型全文；`timestamp`：服务端生成时间戳 |
| 模拟面试进行中 | `InterviewResponse` | `question`、`feedback`、`currentRound`、`totalRounds`、`isFinished` |
| 面试结束 | `InterviewResponse` | 上述 + `report`（嵌套对象） |

Controller 统一：`return Result.success(response)`。

**步骤 3 — 面试报告的特殊后处理（结构化数据）**

模型被要求**只输出 JSON**，后端再处理：

1. `generateInterviewReport` 得到模型返回字符串。  
2. `extractJson(text)`：截取第一个 `{` 到最后一个 `}` 之间的子串，去除模型多余说明。  
3. `ObjectMapper.readTree` → 映射到 `InterviewResponse.InterviewReport`（`overallScore`、`overallEvaluation`、`strengths`、`weaknesses`、`suggestions`）。  
4. 解析失败 → `getDefaultReport()` 默认分数与文案，保证接口始终有可展示结构。

**步骤 4 — 非 AI 的「上传简历」**

`upload-resume` 不走大模型：仅 `FileParseUtil.parseFile` → `Result.success(纯文本)`，供前端填入表单后再调 `resume-match`。

#### 7.3.2 前端：如何消费 AI 返回数据

| 页面 | 取用字段 | 展示方式 |
|------|----------|----------|
| `AIChat.vue` | `res.data.reply`、`res.data.timestamp` | 推入 `messages[]`，`formatMessage` 将 `**粗体**`、换行转为 HTML |
| `IndustryTrend.vue` | `res.data.reply` | `analysisResult`，`formatAnalysis` + `v-html` 渲染报告 |
| `ResumeMatch.vue` | `res.data.reply` | 同上，长文本分析报告 |
| `AIInterview.vue` | `question`、`feedback`、`isFinished`、`report` | 聊天气泡展示问答；结束时卡片展示分数、评价、优劣势列表 |

**面试对话状态（前端维护）**

- `conversationHistory` 字符串：每轮拼接「面试官 / 候选人 / 反馈」文本。  
- 提交 `continueInterview` 时把 `position`、`jdContent`、`userAnswer`、`currentRound`、`conversationHistory` 一并 POST 给后端，供下一轮 Prompt 使用（**会话状态在前端，非服务端 Session**）。

#### 7.3.3 错误与加载态

- 前端：`loading` 控制按钮禁用与「思考中」动画；`catch` 中 `ElMessage.error`。  
- 行业分析页另有**模拟进度条**（与真实请求并行，仅 UX）。  
- Axios 超时 120s，避免 AI 慢响应过早中断。

---

### 7.4 可视化如何实现

#### 7.4.1 技术栈

- **ECharts 6**：柱状图、饼图、折线、渐变柱等（`Dashboard`、`SalaryAnalysis`、`RegionAnalysis` 等）。  
- **echarts-wordcloud**：技能词云（`SkillAnalysis.vue` 中 `import 'echarts-wordcloud'`）。  
- **Element Plus**：`el-card`、`el-table`、`el-progress` 等布局与表格，图表放在 `ref` 绑定的 `div` 容器内。

#### 7.4.2 通用实现模式

```text
onMounted → 调用 api/job.js 统计接口
         → res.data 得到 List<Map> 或数组
         → echarts.init(domRef)
         → chart.setOption({ xAxis, yAxis, series, tooltip, ... })
onUnmounted → chart.dispose()  // 防止内存泄漏
window.resize → chart.resize()  // 部分页面监听
```

- **数据来源**：全部为后端 **聚合 SQL 接口**（`/api/jobs/stats/*`），**不经过大模型**。  
- **字段映射**：如城市统计 `{ city, count }` → 柱状图 category / value；薪资区间 `{ range, count }` → 饼图；技能 `{ name, count }` 或 `{ skillName, avgSalary }` → 词云与条形图。

#### 7.4.3 各页面可视化要点

| 页面 | 接口 | 图表类型 |
|------|------|----------|
| `Dashboard.vue` | `count`、`stats/city`、`stats/salary`、`stats/city-salary` | TOP10 城市柱状图、薪资分布饼图、顶部统计卡片 |
| `SalaryAnalysis.vue` | `education-salary`、`experience-salary`、`company-salary` 等 | 多维薪资对比柱状/折线 |
| `SkillAnalysis.vue` | `stats/skills`、`stats/skill-salary` | 词云 + TOP15 排行 + 技能薪资对比 |
| `RegionAnalysis.vue` | `region-detail`、`province` | 地图/柱状等区域分布（以页面实现为准） |
| `JobList.vue` | `list`、`filters` | **表格 + 筛选**，非图表 |

**看板补充逻辑**：`calculateAvgSalary` 用 `city-salary` 列表按 `avgSalary * count` 加权求整体平均薪资，展示在统计卡片上。

#### 7.4.4 空数据与降级

- `SkillAnalysis` 等：若 `skillRes.data` 为空，使用 `generateMockSkillData()` 本地模拟数据渲染，避免空白页（论文中可写为「演示降级」或改为提示无数据）。

#### 7.4.5 AI 结果 vs 统计图表

| 类型 | 数据路径 | 渲染组件 |
|------|----------|----------|
| 统计可视化 | MySQL → JdbcTemplate → `/jobs/stats/*` → ECharts | 结构化 JSON 数组 |
| AI 报告/对话 | DashScope → `ChatResponse.reply` 字符串 | 文本 / Markdown 风格 HTML（`v-html`），**非 ECharts** |

论文中应区分：**可视化模块体现数据分析能力；AI 模块体现自然语言生成与交互能力**，二者数据源与展示方式不同。

---

## 八、数据设计

### 8.1 核心表：job_data（实体字段摘要）

与 `JobData` 实体对应的主要字段包括：

- 职位与公司：`jobTitle`, `companyName`, `companyType`, `companySize`, `industry`
- 地理：`city`, `district`
- 薪资：`salaryMin`, `salaryMax`, `salaryAvg`, `salaryText`, `salaryMonths`
- 要求：`experience`, `education`, `jobType`, `skills`, `description`, `welfare`
- 溯源：`source`, `sourceUrl`, `sourceId`
- 时间：`publishTime`, `crawlTime`, `createdAt`, `updatedAt`

### 8.2 技能相关：skill_tag

统计接口与行业分析中会查询 `skill_tag`（如 `skill_name`, `job_count`）。该表通常由爬虫管道在入库时维护或单独任务生成，用于高频技能热度与薪资关联分析。

### 8.3 用户与 Token

- 用户表：用户名、加密密码、昵称、邮箱、状态等（见 `User` 实体）
- Token 表：关联用户、Token 字符串、过期时间，登出时删除记录

### 8.4 数据库名

配置示例：`employment_insight`（以 `application.yml` 为准）。

---

## 九、核心功能与实现要点（论文“系统实现”章节素材）

> 行业趋势、简历匹配、模拟面试的 Prompt 见 **第六节**；前后端交互、AI 数据处理、可视化见 **第七节**。

### 9.1 职位列表与筛选

- `GET /api/jobs/list`：MyBatis-Plus `QueryWrapper` 动态条件 + 分页，关键词支持职位名或公司名模糊匹配，按发布时间降序。
- `GET /api/jobs/list-simple`：原生 SQL 拼接 WHERE + `LIMIT/OFFSET`，返回 `records` 与 `total`。

### 9.2 统计分析

代表性接口（均在 `JobDataController`）：

- `/api/jobs/stats/city`：城市职位数 TOP20
- `/api/jobs/stats/salary`：薪资区间分段统计
- `/api/jobs/stats/skills`：`skill_tag` TOP50
- `/api/jobs/stats/city-salary`：城市平均薪资
- `/api/jobs/stats/education-salary`、`experience-salary`、`company-salary`：维度与薪资交叉分析
- `/api/jobs/stats/skill-salary`：技能与薪资（主 SQL 失败时有拆分 skills 字段的备用 SQL）
- `/api/jobs/stats/region-detail`、`province`：区域与简化省份聚合

### 9.3 行业趋势（数据 + LLM）

1. `JobDataServiceImpl.getIndustryStatistics(industry)`：按行业关键词在 `job_title/industry/description` 上过滤，拼接文本块：职位量、热招岗位 TOP5、技能 TOP8（读 `skill_tag`）、薪资均值与范围、热门城市 TOP5。
2. `AIService.analyzeIndustryTrend`：将上述文本作为 User 消息，配合 `buildIndustryAnalysisPrompt()`，按 **第六节 6.3.2** 的五段式模板生成报告。

### 9.4 简历匹配

1. `POST /api/ai/upload-resume`：`FileParseUtil` 校验类型与 5MB 大小限制，解析 PDF/Word/TXT 为纯文本。
2. `POST /api/ai/resume-match`：`analyzeResumeMatch` + `buildResumeMatchPrompt()`，输出 **8 节结构化分析**（见 **第六节 6.3.3**）。

### 9.5 AI 模拟面试

- `POST /api/ai/interview/start`：首轮出题 Prompt（见 **第六节 6.3.4**）。
- `POST /api/ai/interview/continue`：点评 → 下一题或结束；第 5 轮后 JSON 报告 + `extractJson` 解析（见 **第六节 6.3.4、6.4、第七节 7.3**）。

### 9.6 爬虫与入库

- `JobItem` 定义与库表字段对齐的抓取结构。
- `MySQLPipeline`：连接池、`buffer` 批量刷新、`source_id` 缺失时基于职位名+公司+城市生成短哈希；写入时去重统计等（详见管道实现）。

---

## 十、安全与配置注意事项

- 生产环境必须替换配置文件中的 **数据库账号密码**、**JWT secret**、**DashScope API Key**，并避免提交到公开仓库。
- 密码存储使用编码/校验工具类（如 BCrypt 风格，以 `PasswordUtil` 实现为准）。
- 前端敏感页面通过 `requiresAuth` 与 `localStorage` 中 token 做路由守卫；AI 模拟面试路由在代码中未统一加 `requiresAuth`，可在论文“改进展望”中讨论一致鉴权策略。

---

## 十一、创新点与可写进“总结/展望”的内容

1. **统计与生成式 AI 结合**：行业分析先由 SQL 聚合真实库内数据，再通过 **分场景 Prompt** 生成结构化报告，提高分析可信度。
2. **场景化提示词工程**：就业对话、行业分析、简历匹配、模拟面试四套 Prompt 模板（角色—任务—约束—上下文—输出格式），面试多轮编排与 JSON 报告解析。
3. **端到端闭环**：采集 → 入库 → 可视化 → 简历解析与匹配 → 模拟面试报告，覆盖“看市场—改简历—练面试”链条。
4. **工程完整性**：爬虫管道批量与去重、后端分层、统一异常与校验、前端组件化与图表展示。

**不足与展望**（可展开为论文）：反爬与数据合规、技能词表标准化、向量 RAG、Prompt 版本管理、面试上下文 Session 化、JSON 输出 Schema 校验与重试、接口级鉴权与限流等（详见 **第六节 6.5**）。

---

## 十二、环境依赖与运行（附录可用）

### 12.1 后端

- JDK 17，Maven，MySQL（创建库 `employment_insight` 及表结构，需与实体/爬虫一致）
- 配置 `application.yml` 中数据源与 `dashscope` 项
- 默认服务端口：**8080**（以配置为准）

### 12.2 前端

- Node.js 版本建议见 `frontend/package.json` 的 `engines`
- `npm install`，`npm run dev` / `npm run build`
- 开发环境需将 `/api` 代理到后端（见 `vite.config.js`）

### 12.3 爬虫

- Python 环境，安装 Scrapy 及 `settings.py` 中声明的依赖
- 配置 `MYSQL_CONFIG`，按项目文档或 `run_spider.py` 方式启动对应蜘蛛

---

## 十三、建议论文目录与本文档映射

| 论文章节 | 本文档对应部分 |
|----------|----------------|
| 绪论 / 背景意义 | 第二节 |
| 相关技术 | 第五节（含 5.4 大模型概要） |
| 需求分析 | 第三节 |
| 总体设计 / 架构 | 第四节 |
| **大模型集成与提示词设计** | **第六节（重点）** |
| **前后端交互 / AI 对接 / 可视化** | **第七节（重点）** |
| 数据库设计 | 第八节 |
| 详细设计与实现 | 第九节（可按模块拆成多小节） |
| 系统测试 | 需补充：功能测试用例、接口测试、性能简述 |
| 总结与展望 | 第十一节 |

---

## 十四、主要 API 一览（便于写“接口设计”小节）

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/user/register` | 注册 |
| POST | `/api/user/login` | 登录，返回用户信息含 token |
| POST | `/api/user/logout` | 退出（Header 带 Authorization） |
| GET | `/api/user/info/{userId}` | 用户信息 |
| GET | `/api/jobs/list` | 分页职位列表 |
| GET | `/api/jobs/{id}` | 职位详情 |
| GET | `/api/jobs/count` | 职位总数 |
| GET | `/api/jobs/stats/*` | 各类统计 |
| GET | `/api/jobs/filters` | 筛选项枚举 |
| POST | `/api/ai/chat` | AI 对话 |
| POST | `/api/ai/industry-trend` | 行业趋势分析 |
| POST | `/api/ai/upload-resume` | 简历上传解析 |
| POST | `/api/ai/resume-match` | 简历-JD 匹配 |
| GET | `/api/ai/test` | AI 服务探活 |
| POST | `/api/ai/interview/start` | 开始模拟面试 |
| POST | `/api/ai/interview/continue` | 继续面试 / 结束报告 |

---

## 十五、图表与截图建议（论文排版）

可在定稿前截取并编号：

1. 系统总体架构图 / 用例图  
2. 数据库 ER 图（`job_data`、`user`、`user_token`、`skill_tag`）  
3. 数据看板与各类 ECharts 页面  
4. 行业趋势 / 简历匹配 / 模拟面试交互流程图  
5. **Prompt 五要素与分场景调用流程图**（第六节 6.2、6.4）  
6. **前后端时序图、AI 调用链、ECharts 数据流**（第七节 7.1～7.4）  
7. 爬虫流程：Request → Spider → Pipeline → MySQL  

---

*文档生成说明：内容依据仓库 `frontend`、`backend/employment-backend`、`crawler` 源码归纳；若代码后续有变更，请以实际接口与表结构为准更新本文档。*
