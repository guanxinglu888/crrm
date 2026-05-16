# CRM客户关系管理系统开发文档（完整版）

> 创建日期：2026-05-05\
> 最后更新：2026-05-07\
> 版本：v2.0\
> 适用公司：软硬件结合销售公司

***

## 一、项目概述

### 1.1 项目背景

本系统面向一家同时销售软件和硬件产品的公司，旨在构建一套完整的客户关系管理(CRM)系统，覆盖从线索获取到客户续费的全生命周期管理，同时支持业务员业绩考核和成本利润分析。

### 1.2 业务特点

- **软件+硬件双线销售**：产品包含软件系统和硬件设备，需要支持组合报价
- **硬件产品特性**：包含型号、规格、库存等硬件专属字段
- **交付复杂性**：软件交付和硬件交付流程不同，需要分别管理
- **售后维保**：硬件产品需要独立的售后维保管理

### 1.3 核心业务流

```
线索获取 → 线索分配 → 转化为客户 → 创建商机 → 报价 → 签订合同 
    ↓
交付管理 → 客户回访 → 续费管理 → 业绩统计 → 成本利润分析
```

***

## 二、系统架构

### 2.1 技术栈

| 层级   | 技术选型                 | 版本           |
| ---- | -------------------- | ------------ |
| 前端   | Vue3 + Element Plus  | 最新稳定版        |
| 后端   | FastAPI + SQLAlchemy | Python 3.10+ |
| 数据库  | MySQL                | 8.0+         |
| ORM  | SQLAlchemy + Alembic | 最新稳定版        |
| 移动端  | UniApp               | 最新稳定版        |
| 实时通信 | WebSocket            | -            |
| 消息推送 | 极光推送（可选）             | -            |
| 任务调度 | APScheduler          | 最新稳定版        |
| 数据验证 | Pydantic             | 最新稳定版        |

### 2.2 架构模式

```
┌─────────────────────┐
│   前端层(Vue3)       │
├─────────────────────┤
│   API网关           │
├─────────────────────┤
│   业务服务层         │
│   (FastAPI Routers) │
├─────────────────────┤
│   业务逻辑层         │
│   (Services)        │
├─────────────────────┤
│   数据访问层         │
│   (SQLAlchemy)      │
├─────────────────────┤
│   数据库(MySQL)      │
└─────────────────────┘
```

### 2.3 Python项目结构

```
crm-backend/
├── app/
│   ├── api/                    # API路由层
│   │   ├── v1/                 # API版本1
│   │   │   ├── customer.py     # 客户管理路由
│   │   │   ├── sea.py          # 公海管理路由
│   │   │   ├── lead.py         # 线索管理路由
│   │   │   ├── opportunity.py  # 商机管理路由
│   │   │   ├── quotation.py    # 报价管理路由
│   │   │   ├── contract.py     # 合同管理路由
│   │   │   ├── delivery.py     # 交付管理路由
│   │   │   ├── visit.py        # 回访管理路由
│   │   │   ├── renewal.py      # 续费管理路由
│   │   │   ├── performance.py  # 业绩管理路由
│   │   │   ├── profit.py       # 利润管理路由
│   │   │   ├── product.py      # 产品管理路由
│   │   │   ├── attendance.py   # 考勤打卡路由
│   │   │   ├── visit_log.py    # 拜访日志路由
│   │   │   ├── work_log.py     # 工作日志路由
│   │   │   ├── workload.py     # 工作量管理路由
│   │   │   ├── map.py          # 地图定位路由
│   │   │   └── mobile.py       # 移动端路由
│   │   └── deps.py             # 依赖注入
│   ├── core/                   # 核心配置
│   │   ├── config.py           # 配置文件
│   │   ├── security.py         # 安全相关
│   │   └── database.py         # 数据库连接
│   ├── crud/                   # 数据库操作层
│   │   ├── customer.py
│   │   ├── sea.py
│   │   └── ...
│   ├── models/                 # SQLAlchemy模型
│   │   ├── customer.py
│   │   ├── sea.py
│   │   └── ...
│   ├── schemas/                # Pydantic数据验证
│   │   ├── customer.py
│   │   ├── sea.py
│   │   └── ...
│   ├── services/               # 业务逻辑层
│   │   ├── customer_service.py
│   │   ├── sea_service.py
│   │   └── ...
│   ├── tasks/                  # 定时任务
│   │   ├── scheduler.py        # 调度器配置
│   │   ├── recycle_job.py      # 客户回收任务
│   │   ├── visit_job.py        # 回访计划任务
│   │   └── workload_job.py     # 工作量统计任务
│   ├── utils/                  # 工具类
│   │   ├── jwt_handler.py      # JWT处理
│   │   ├── excel_handler.py    # Excel处理
│   │   ├── pdf_handler.py      # PDF处理
│   │   ├── map_handler.py      # 地图服务
│   │   └── upload.py           # 文件上传
│   └── main.py                 # 应用入口
├── alembic/                    # 数据库迁移
├── tests/                      # 测试文件
├── requirements.txt            # 依赖列表
└── .env                        # 环境变量
```

***

## 三、功能模块设计

### 3.1 客户信息管理模块

#### 3.1.1 功能概述

管理客户基础信息，支持多维度搜索、筛选、导入导出，以及客户合并等功能。

#### 3.1.2 功能清单

| 功能      | 描述            | 优先级 |
| ------- | ------------- | --- |
| 客户列表    | 分页展示、排序、多条件筛选 | P0  |
| 客户详情    | 查看客户完整信息、关联数据 | P0  |
| 客户编辑    | 修改客户信息        | P0  |
| 客户删除    | 软删除，保留历史数据    | P0  |
| 客户新建    | 手动录入客户信息      | P0  |
| Excel导入 | 支持多数据源模板导入    | P0  |
| Excel导出 | 导出客户列表为Excel  | P0  |
| 客户合并    | 合并重复客户，迁移关联数据 | P1  |
| 客户释放    | 释放客户到公海池      | P0  |

#### 3.1.3 数据模型

**customer（客户表）**

> 基于爱企查导出模板设计，支持企业客户信息完整管理

| 字段                      | 类型           | 说明       | 备注                    |
| ----------------------- | ------------ | -------- | --------------------- |
| id                      | BIGINT       | 主键       | 自增                    |
| company\_name           | VARCHAR(300) | 企业名称     | 索引，对应"企业名称"列          |
| business\_status        | VARCHAR(50)  | 经营状态     | 开业/存续/注销/吊销           |
| legal\_person           | VARCHAR(100) | 法定代表人    | 对应"法定代表人"列            |
| registered\_capital     | VARCHAR(100) | 注册资本     | 如"3,000万(元)"          |
| paid\_capital           | VARCHAR(100) | 实缴资本     | 如"1万(元)"或"-"          |
| establish\_date         | DATE         | 成立日期     | <br />                |
| approval\_date          | DATE         | 核准日期     | <br />                |
| business\_period        | VARCHAR(200) | 营业期限     | 如"2014-12-18至无固定期限"   |
| province                | VARCHAR(50)  | 所属省份     | <br />                |
| city                    | VARCHAR(50)  | 所属城市     | <br />                |
| district                | VARCHAR(50)  | 所属区县     | <br />                |
| phone                   | VARCHAR(200) | 电话       | 主电话，对应"电话"列           |
| additional\_phones      | VARCHAR(500) | 更多电话     | 逗号分隔                  |
| email                   | VARCHAR(200) | 邮箱       | 主邮箱                   |
| additional\_emails      | VARCHAR(500) | 更多邮箱     | 逗号分隔                  |
| credit\_code            | VARCHAR(50)  | 统一社会信用代码 | 唯一索引                  |
| tax\_id                 | VARCHAR(50)  | 纳税人识别号   | <br />                |
| business\_reg\_no       | VARCHAR(50)  | 工商注册号    | <br />                |
| org\_code               | VARCHAR(50)  | 组织机构代码   | <br />                |
| insured\_count          | VARCHAR(50)  | 参保人数     | 如"50人"                |
| company\_type           | VARCHAR(100) | 企业类型     | 有限责任公司/个人独资等          |
| industry                | VARCHAR(100) | 所属行业     | 如"餐饮业"                |
| former\_name            | VARCHAR(200) | 曾用名      | <br />                |
| address                 | VARCHAR(500) | 注册地址     | <br />                |
| annual\_report\_address | VARCHAR(500) | 最新年报地址   | <br />                |
| website                 | VARCHAR(200) | 网址       | <br />                |
| business\_scope         | TEXT         | 经营范围     | <br />                |
| store\_name             | VARCHAR(200) | 门店名称     | 如该客户为门店则填写            |
| is\_chain               | INT          | 是否连锁     | 0-否 1-是               |
| contact\_person         | VARCHAR(100) | 联系人      | 实际业务联系人               |
| level                   | VARCHAR(10)  | 客户等级     | A/B/C/D，手动设置          |
| source                  | VARCHAR(100) | 来源渠道     | 爱企查/企查查/手动录入/其他       |
| tags                    | VARCHAR(500) | 标签       | 逗号分隔                  |
| owner\_id               | BIGINT       | 所属销售     | user.id               |
| status                  | INT          | 状态       | 0-公海 1-私有 2-已成交 3-已流失 |
| last\_follow\_time      | DATETIME     | 最后跟进时间   | 用于公海回收                |
| last\_deal\_time        | DATETIME     | 最后成交时间   | 用于公海回收                |
| remark                  | TEXT         | 备注       | <br />                |
| create\_time            | DATETIME     | 创建时间     | <br />                |
| update\_time            | DATETIME     | 更新时间     | <br />                |
| create\_by              | BIGINT       | 创建人      | <br />                |

***

### 3.2 公海客户管理模块

#### 3.2.1 功能概述

管理未分配销售的客户资源，支持销售领取和自动回收机制。

#### 3.2.2 功能清单

| 功能     | 描述            | 优先级 |
| ------ | ------------- | --- |
| 公海客户列表 | 展示所有公海客户      | P0  |
| 公海筛选搜索 | 多条件筛选         | P0  |
| 客户领取   | 销售领取公海客户      | P0  |
| 领取限制控制 | 控制每日领取数量和持有数量 | P0  |
| 公海配置   | 配置回收规则和领取限制   | P0  |
| 自动回收   | 定时任务回收未跟进客户   | P0  |
| 回收提醒   | 回收前提醒销售       | P1  |

#### 3.2.3 数据模型

**sea\_customer（公海客户表）**

> 与企业客户表结构一致，额外包含公海专属字段

| 字段                  | 类型           | 说明       | 备注       |
| ------------------- | ------------ | -------- | -------- |
| id                  | BIGINT       | 主键       | 自增       |
| company\_name       | VARCHAR(300) | 企业名称     | 索引       |
| business\_status    | VARCHAR(50)  | 经营状态     | <br />   |
| legal\_person       | VARCHAR(100) | 法定代表人    | <br />   |
| registered\_capital | VARCHAR(100) | 注册资本     | <br />   |
| phone               | VARCHAR(200) | 电话       | <br />   |
| additional\_phones  | VARCHAR(500) | 更多电话     | <br />   |
| email               | VARCHAR(200) | 邮箱       | <br />   |
| province            | VARCHAR(50)  | 所属省份     | <br />   |
| city                | VARCHAR(50)  | 所属城市     | <br />   |
| district            | VARCHAR(50)  | 所属区县     | <br />   |
| address             | VARCHAR(500) | 注册地址     | <br />   |
| industry            | VARCHAR(100) | 所属行业     | <br />   |
| company\_type       | VARCHAR(100) | 企业类型     | <br />   |
| credit\_code        | VARCHAR(50)  | 统一社会信用代码 | <br />   |
| source              | VARCHAR(100) | 来源渠道     | 爱企查/企查查等 |
| tags                | VARCHAR(500) | 标签       | <br />   |
| enter\_time         | DATETIME     | 进入公海时间   | <br />   |
| enter\_reason       | VARCHAR(100) | 进入原因     | 新建/回收/释放 |
| claim\_count        | INT          | 被领取次数    | <br />   |
| create\_time        | DATETIME     | 创建时间     | <br />   |

**sea\_config（公海配置表）**

| 字段            | 类型           | 说明   | 备注     |
| ------------- | ------------ | ---- | ------ |
| id            | BIGINT       | 主键   | <br /> |
| config\_key   | VARCHAR(50)  | 配置键  | <br /> |
| config\_value | VARCHAR(200) | 配置值  | <br /> |
| description   | VARCHAR(200) | 配置说明 | <br /> |

**claim\_record（领取记录表）**

| 字段                | 类型           | 说明     | 备注     |
| ----------------- | ------------ | ------ | ------ |
| id                | BIGINT       | 主键     | <br /> |
| user\_id          | BIGINT       | 领取用户ID | <br /> |
| user\_name        | VARCHAR(100) | 领取用户姓名 | 冗余     |
| sea\_customer\_id | BIGINT       | 公海客户ID | <br /> |
| customer\_name    | VARCHAR(100) | 客户姓名   | 冗余     |
| claim\_date       | DATE         | 领取日期   | <br /> |

#### 3.2.4 业务规则

| 规则        | 说明         |
| --------- | ---------- |
| 每人最大持有客户数 | 默认100个，可配置 |
| 每日领取上限    | 默认100个，可配置 |
| 未跟进回收天数   | 默认30天，可配置  |
| 未成交回收天数   | 默认90天，可配置  |
| 回收前提醒天数   | 默认3天，可配置   |

#### 3.2.5 爱企查模板导入字段映射

> 基于 `1.xlsx` 爱企查导出模板（表头在第三行）

**模板列 → 数据库字段映射：**

| Excel列名（第3行） | 数据库字段                   | 导入处理      |
| ------------ | ----------------------- | --------- |
| 企业名称         | company\_name           | 必填，去重依据   |
| 经营状态         | business\_status        | 直接导入      |
| 法定代表人        | legal\_person           | 直接导入      |
| 注册资本         | registered\_capital     | 直接导入      |
| 实缴资本         | paid\_capital           | 直接导入      |
| 成立日期         | establish\_date         | 日期格式转换    |
| 核准日期         | approval\_date          | 日期格式转换    |
| 营业期限         | business\_period        | 直接导入      |
| 所属省份         | province                | 直接导入      |
| 所属城市         | city                    | 直接导入      |
| 所属区县         | district                | 直接导入      |
| 电话           | phone                   | 主联系电话     |
| 更多电话         | additional\_phones      | 逗号分隔存储    |
| 邮箱           | email                   | 主邮箱       |
| 更多邮箱         | additional\_emails      | 逗号分隔存储    |
| 统一社会信用代码     | credit\_code            | 唯一索引，去重依据 |
| 纳税人识别号       | tax\_id                 | 直接导入      |
| 工商注册号        | business\_reg\_no       | 直接导入      |
| 组织机构代码       | org\_code               | 直接导入      |
| 参保人数         | insured\_count          | 直接导入      |
| 企业类型         | company\_type           | 直接导入      |
| 所属行业         | industry                | 直接导入      |
| 曾用名          | former\_name            | 直接导入      |
| 注册地址         | address                 | 直接导入      |
| 最新年报地址       | annual\_report\_address | 直接导入      |
| 网址           | website                 | 直接导入      |
| 经营范围         | business\_scope         | 直接导入      |
| —            | source                  | 固定值：爱企查   |
| —            | contact\_person         | 可留空，手动补充  |
| —            | level                   | 默认空，手动设置  |

**导入规则：**

| 规则    | 说明                 |
| ----- | ------------------ |
| 去重依据  | 统一社会信用代码 > 企业名称    |
| 数据源识别 | 自动设置source为"爱企查"   |
| 日期格式  | 支持"YYYY-MM-DD"格式   |
| 空值处理  | "-"或空字符串存为NULL     |
| 批量处理  | 每批500条，避免内存溢出      |
| 错误处理  | 记录失败行号及原因，支持跳过错误继续 |

***

### 3.3 线索管理模块

#### 3.3.1 功能概述

管理销售线索，支持线索分配、状态跟踪和转化为客户。

#### 3.3.2 功能清单

| 功能     | 描述          | 优先级 |
| ------ | ----------- | --- |
| 线索录入   | 手动录入线索      | P0  |
| 线索分配   | 分配线索给销售     | P0  |
| 线索列表   | 展示线索列表，支持筛选 | P0  |
| 线索状态跟踪 | 跟踪线索状态变化    | P0  |
| 线索转化   | 将线索转化为客户    | P0  |
| 重复检测   | 转化时检测重复客户   | P0  |
| 线索标记无效 | 标记无效线索      | P1  |

#### 3.3.3 数据模型

**sales\_lead（销售线索表）**

| 字段                      | 类型           | 说明      | 备注                                  |
| ----------------------- | ------------ | ------- | ----------------------------------- |
| id                      | BIGINT       | 主键      | 自增                                  |
| name                    | VARCHAR(200) | 线索名称    | 公司名称                                |
| contact                 | VARCHAR(100) | 联系人     | <br />                              |
| phone                   | VARCHAR(20)  | 联系电话    | <br />                              |
| company                 | VARCHAR(200) | 公司名称    | <br />                              |
| source                  | VARCHAR(100) | 来源渠道    | 爱企查/企查查/手动录入                        |
| status                  | VARCHAR(20)  | 状态      | pending/following/converted/invalid |
| assign\_to              | BIGINT       | 分配给     | user.id                             |
| converted\_customer\_id | BIGINT       | 转化后客户ID | customer.id                         |
| remark                  | TEXT         | 备注      | <br />                              |
| create\_time            | DATETIME     | 创建时间    | <br />                              |

***

### 3.4 商机管理模块

#### 3.4.1 功能概述

管理销售商机，支持阶段推进、成功概率评估和商机看板。

#### 3.4.2 功能清单

| 功能     | 描述            | 优先级 |
| ------ | ------------- | --- |
| 商机创建   | 创建新商机         | P0  |
| 商机列表   | 展示商机列表        | P0  |
| 商机阶段管理 | 推进商机阶段        | P0  |
| 成功率评估  | 评估商机成功率       | P0  |
| 预计成交日期 | 设置预计成交日期      | P0  |
| 商机看板   | 漏斗图展示商机分布     | P1  |
| 商机关闭   | 赢单或输单关闭商机     | P0  |
| 自动生成报价 | 方案报价阶段自动生成报价单 | P1  |

#### 3.4.3 数据模型

**business\_opportunity（商机表）**

| 字段             | 类型            | 说明     | 备注                |
| -------------- | ------------- | ------ | ----------------- |
| id             | BIGINT        | 主键     | 自增                |
| name           | VARCHAR(200)  | 商机名称   | <br />            |
| customer\_id   | BIGINT        | 关联客户ID | customer.id       |
| customer\_name | VARCHAR(100)  | 客户名称   | 冗余                |
| amount         | DECIMAL(18,2) | 预计金额   | <br />            |
| stage          | VARCHAR(50)   | 阶段     | 见阶段说明             |
| probability    | INT           | 成功率    | 10/30/50/70/100/0 |
| close\_date    | DATE          | 预计成交日期 | <br />            |
| status         | VARCHAR(20)   | 状态     | ongoing/won/lost  |
| owner\_id      | BIGINT        | 负责人    | user.id           |
| owner\_name    | VARCHAR(100)  | 负责人姓名  | 冗余                |
| remark         | TEXT          | 备注     | <br />            |
| create\_time   | DATETIME      | 创建时间   | <br />            |
| update\_time   | DATETIME      | 更新时间   | <br />            |

#### 3.4.4 商机阶段定义

| 阶段   | 成功率  | 说明      |
| ---- | ---- | ------- |
| 初步接触 | 10%  | 首次接触客户  |
| 需求确认 | 30%  | 确认客户需求  |
| 方案报价 | 50%  | 提供方案和报价 |
| 商务谈判 | 70%  | 商务谈判阶段  |
| 赢单   | 100% | 成功签约    |
| 输单   | 0%   | 失去商机    |

***

### 3.5 报价管理模块

#### 3.5.1 功能概述

管理报价单，支持产品明细添加、折扣设置、金额计算和PDF导出。

#### 3.5.2 功能清单

| 功能      | 描述          | 优先级 |
| ------- | ----------- | --- |
| 报价单创建   | 创建新报价单      | P0  |
| 报价单编辑   | 编辑报价单       | P0  |
| 产品明细添加  | 添加产品和数量     | P0  |
| 折扣设置    | 设置产品折扣      | P0  |
| 金额自动计算  | 实时计算报价总额    | P0  |
| 报价单编号生成 | 自动生成编号      | P0  |
| 报价单导出   | 导出PDF/Excel | P1  |
| 转为合同    | 确认后转为合同     | P0  |
| 利润计算    | 计算报价单利润     | P0  |

#### 3.5.3 数据模型

**quotation（报价单表）**

| 字段               | 类型            | 说明    | 备注                                    |
| ---------------- | ------------- | ----- | ------------------------------------- |
| id               | BIGINT        | 主键    | 自增                                    |
| quotation\_no    | VARCHAR(50)   | 报价单号  | QT+年月日+4位序号                           |
| customer\_id     | BIGINT        | 客户ID  | <br />                                |
| customer\_name   | VARCHAR(100)  | 客户名称  | 冗余                                    |
| opportunity\_id  | BIGINT        | 商机ID  | <br />                                |
| subtotal         | DECIMAL(18,2) | 小计    | <br />                                |
| discount\_amount | DECIMAL(18,2) | 折扣总额  | <br />                                |
| tax\_rate        | DECIMAL(5,2)  | 税率    | <br />                                |
| tax\_amount      | DECIMAL(18,2) | 税额    | <br />                                |
| total\_amount    | DECIMAL(18,2) | 总金额   | <br />                                |
| valid\_until     | DATE          | 有效期   | <br />                                |
| status           | VARCHAR(20)   | 状态    | draft/sent/confirmed/rejected/expired |
| remark           | TEXT          | 备注    | <br />                                |
| creator\_id      | BIGINT        | 创建人   | <br />                                |
| creator\_name    | VARCHAR(100)  | 创建人姓名 | 冗余                                    |
| create\_time     | DATETIME      | 创建时间  | <br />                                |
| update\_time     | DATETIME      | 更新时间  | <br />                                |

**quotation\_item（报价明细表）**

| 字段             | 类型            | 说明    | 备注                |
| -------------- | ------------- | ----- | ----------------- |
| id             | BIGINT        | 主键    | <br />            |
| quotation\_id  | BIGINT        | 报价单ID | <br />            |
| product\_id    | BIGINT        | 产品ID  | <br />            |
| product\_name  | VARCHAR(200)  | 产品名称  | 冗余                |
| product\_type  | VARCHAR(20)   | 产品类型  | software/hardware |
| specification  | VARCHAR(200)  | 规格型号  | 硬件特有              |
| quantity       | INT           | 数量    | <br />            |
| unit\_price    | DECIMAL(18,2) | 单价    | <br />            |
| discount\_rate | DECIMAL(5,2)  | 折扣率   | 0-1               |
| subtotal       | DECIMAL(18,2) | 小计    | <br />            |
| sort           | INT           | 排序    | <br />            |

***

### 3.6 合同管理模块

#### 3.6.1 功能概述

管理合同，支持从报价单转化、合同状态跟踪、回款管理。

#### 3.6.2 功能清单

| 功能     | 描述        | 优先级 |
| ------ | --------- | --- |
| 合同创建   | 手动或从报价单创建 | P0  |
| 合同编辑   | 编辑合同信息    | P0  |
| 合同状态跟踪 | 跟踪合同状态变化  | P0  |
| 合同附件   | 上传合同附件    | P0  |
| 合同到期提醒 | 定时任务提醒    | P0  |
| 合同编号生成 | 自动生成编号    | P0  |
| 回款计划   | 生成回款计划    | P0  |
| 回款记录   | 记录实际回款    | P0  |
| 利润计算   | 计算合同利润    | P0  |

#### 3.6.3 数据模型

**contract（合同表）**

| 字段              | 类型            | 说明    | 备注                                      |
| --------------- | ------------- | ----- | --------------------------------------- |
| id              | BIGINT        | 主键    | 自增                                      |
| contract\_no    | VARCHAR(50)   | 合同号   | CT+年月日+4位序号                             |
| contract\_name  | VARCHAR(200)  | 合同名称  | <br />                                  |
| customer\_id    | BIGINT        | 客户ID  | <br />                                  |
| customer\_name  | VARCHAR(100)  | 客户名称  | 冗余                                      |
| opportunity\_id | BIGINT        | 商机ID  | <br />                                  |
| quotation\_id   | BIGINT        | 报价单ID | <br />                                  |
| amount          | DECIMAL(18,2) | 合同金额  | <br />                                  |
| sign\_date      | DATE          | 签订日期  | <br />                                  |
| start\_date     | DATE          | 开始日期  | <br />                                  |
| end\_date       | DATE          | 结束日期  | <br />                                  |
| status          | VARCHAR(20)   | 状态    | draft/signing/active/expired/terminated |
| owner\_id       | BIGINT        | 负责人   | <br />                                  |
| attachment      | VARCHAR(500)  | 附件路径  | <br />                                  |
| remark          | TEXT          | 备注    | <br />                                  |
| create\_time    | DATETIME      | 创建时间  | <br />                                  |
| update\_time    | DATETIME      | 更新时间  | <br />                                  |

**payment\_record（回款记录表）**

| 字段              | 类型            | 说明     | 备注                                |
| --------------- | ------------- | ------ | --------------------------------- |
| id              | BIGINT        | 主键     | <br />                            |
| contract\_id    | BIGINT        | 合同ID   | <br />                            |
| contract\_no    | VARCHAR(50)   | 合同号    | 冗余                                |
| customer\_id    | BIGINT        | 客户ID   | 冗余                                |
| customer\_name  | VARCHAR(100)  | 客户名称   | 冗余                                |
| plan\_date      | DATE          | 计划回款日期 | <br />                            |
| actual\_date    | DATE          | 实际回款日期 | <br />                            |
| plan\_amount    | DECIMAL(18,2) | 计划回款金额 | <br />                            |
| actual\_amount  | DECIMAL(18,2) | 实际回款金额 | <br />                            |
| payment\_method | VARCHAR(50)   | 付款方式   | 银行转账/现金/支票                        |
| status          | VARCHAR(20)   | 状态     | pending/partial/completed/overdue |
| handler\_id     | BIGINT        | 处理人    | <br />                            |
| handler\_name   | VARCHAR(100)  | 处理人姓名  | 冗余                                |
| remark          | TEXT          | 备注     | <br />                            |
| create\_time    | DATETIME      | 创建时间   | <br />                            |

***

### 3.7 交付管理模块

#### 3.7.1 功能概述

管理交付项目，支持阶段划分、任务分配、进度跟踪和文档管理。

#### 3.7.2 功能清单

| 功能      | 描述        | 优先级 |
| ------- | --------- | --- |
| 交付项目创建  | 从合同创建交付项目 | P0  |
| 项目负责人分配 | 分配项目经理    | P0  |
| 阶段划分    | 划分交付阶段    | P0  |
| 任务管理    | 分配和跟踪交付任务 | P0  |
| 进度跟踪    | 跟踪项目进度    | P0  |
| 文档管理    | 上传和管理交付文档 | P0  |
| 项目验收    | 客户验收确认    | P0  |
| 硬件发货管理  | 管理硬件发货流程  | P0  |
| 软件部署管理  | 管理软件部署流程  | P0  |

#### 3.7.3 数据模型

**delivery\_project（交付项目表）**

| 字段                  | 类型           | 说明     | 备注                                          |
| ------------------- | ------------ | ------ | ------------------------------------------- |
| id                  | BIGINT       | 主键     | <br />                                      |
| customer\_id        | BIGINT       | 客户ID   | <br />                                      |
| customer\_name      | VARCHAR(100) | 客户名称   | 冗余                                          |
| contract\_no        | VARCHAR(50)  | 合同号    | <br />                                      |
| name                | VARCHAR(200) | 项目名称   | <br />                                      |
| manager\_id         | BIGINT       | 项目经理   | user.id                                     |
| plan\_start\_date   | DATE         | 计划开始日期 | <br />                                      |
| plan\_end\_date     | DATE         | 计划结束日期 | <br />                                      |
| actual\_start\_date | DATE         | 实际开始日期 | <br />                                      |
| actual\_end\_date   | DATE         | 实际结束日期 | <br />                                      |
| status              | VARCHAR(20)  | 状态     | not\_started/in\_progress/completed/delayed |
| progress            | INT          | 进度百分比  | 0-100                                       |
| delivery\_type      | VARCHAR(20)  | 交付类型   | software/hardware/mixed                     |
| create\_time        | DATETIME     | 创建时间   | <br />                                      |
| update\_time        | DATETIME     | 更新时间   | <br />                                      |

**delivery\_stage（交付阶段表）**

| 字段                  | 类型           | 说明     | 备注                             |
| ------------------- | ------------ | ------ | ------------------------------ |
| id                  | BIGINT       | 主键     | <br />                         |
| project\_id         | BIGINT       | 项目ID   | <br />                         |
| stage\_name         | VARCHAR(100) | 阶段名称   | <br />                         |
| stage\_order        | INT          | 阶段顺序   | <br />                         |
| plan\_start\_date   | DATE         | 计划开始日期 | <br />                         |
| plan\_end\_date     | DATE         | 计划结束日期 | <br />                         |
| actual\_start\_date | DATE         | 实际开始日期 | <br />                         |
| actual\_end\_date   | DATE         | 实际结束日期 | <br />                         |
| status              | VARCHAR(20)  | 状态     | pending/in\_progress/completed |
| progress            | INT          | 阶段进度   | 0-100                          |

**delivery\_task（交付任务表）**

| 字段                  | 类型           | 说明     | 备注                                       |
| ------------------- | ------------ | ------ | ---------------------------------------- |
| id                  | BIGINT       | 主键     | <br />                                   |
| project\_id         | BIGINT       | 项目ID   | <br />                                   |
| stage\_id           | BIGINT       | 阶段ID   | <br />                                   |
| name                | VARCHAR(200) | 任务名称   | <br />                                   |
| description         | TEXT         | 任务描述   | <br />                                   |
| assignee\_id        | BIGINT       | 执行人    | user.id                                  |
| assignee\_name      | VARCHAR(100) | 执行人姓名  | 冗余                                       |
| plan\_start\_date   | DATE         | 计划开始日期 | <br />                                   |
| plan\_end\_date     | DATE         | 计划结束日期 | <br />                                   |
| actual\_start\_date | DATE         | 实际开始日期 | <br />                                   |
| actual\_end\_date   | DATE         | 实际结束日期 | <br />                                   |
| status              | VARCHAR(20)  | 状态     | pending/in\_progress/completed/cancelled |
| priority            | VARCHAR(20)  | 优先级    | high/medium/low                          |
| progress            | INT          | 任务进度   | 0-100                                    |

***

### 3.8 客户回访模块

#### 3.8.1 功能概述

管理客户回访，支持回访计划生成、回访记录、问题跟踪和满意度调查。

#### 3.8.2 功能清单

| 功能     | 描述           | 优先级 |
| ------ | ------------ | --- |
| 回访计划生成 | 定时任务自动生成回访计划 | P0  |
| 回访计划列表 | 展示回访计划       | P0  |
| 回访记录   | 记录回访情况       | P0  |
| 问题记录   | 记录回访发现的问题    | P0  |
| 满意度调查  | 记录客户满意度      | P0  |
| 新需求记录  | 记录客户新需求      | P1  |
| 续费意向评估 | 评估客户续费意向     | P0  |

#### 3.8.3 数据模型

**visit\_record（回访记录表）**

| 字段                      | 类型           | 说明     | 备注                                |
| ----------------------- | ------------ | ------ | --------------------------------- |
| id                      | BIGINT       | 主键     | <br />                            |
| customer\_id            | BIGINT       | 客户ID   | <br />                            |
| customer\_name          | VARCHAR(100) | 客户名称   | 冗余                                |
| delivery\_project\_id   | BIGINT       | 交付项目ID | <br />                            |
| delivery\_project\_name | VARCHAR(200) | 交付项目名称 | 冗余                                |
| visit\_date             | DATE         | 回访日期   | <br />                            |
| visit\_type             | VARCHAR(50)  | 回访类型   | first/second/third/regular/annual |
| status                  | VARCHAR(20)  | 状态     | pending/completed/cancelled       |
| method                  | VARCHAR(20)  | 回访方式   | phone/visit/online                |
| satisfaction            | INT          | 满意度评分  | 1-5                               |
| feedback                | TEXT         | 客户反馈   | <br />                            |
| problems                | TEXT         | 存在问题   | <br />                            |
| new\_requirements       | TEXT         | 新需求    | <br />                            |
| renewal\_intention      | VARCHAR(20)  | 续费意向   | strong/medium/weak/none           |
| visitor\_id             | BIGINT       | 回访人    | user.id                           |
| visitor\_name           | VARCHAR(100) | 回访人姓名  | 冗余                                |
| create\_time            | DATETIME     | 创建时间   | <br />                            |

***

### 3.9 客户续费模块

#### 3.9.1 功能概述

管理客户续费，支持续费提醒生成、续费跟进、续费统计和流失分析。

#### 3.9.2 功能清单

| 功能     | 描述        | 优先级 |
| ------ | --------- | --- |
| 续费提醒生成 | 定时任务自动生成  | P0  |
| 续费记录列表 | 展示续费记录    | P0  |
| 续费跟进   | 跟进续费情况    | P0  |
| 续费成功   | 续费成功创建新合同 | P0  |
| 续费统计   | 统计续费率、金额  | P0  |
| 流失分析   | 分析流失客户原因  | P1  |
| 硬件维保续费 | 管理硬件维保续费  | P0  |

#### 3.9.3 数据模型

**renewal\_record（续费记录表）**

| 字段                  | 类型            | 说明      | 备注                                         |
| ------------------- | ------------- | ------- | ------------------------------------------ |
| id                  | BIGINT        | 主键      | <br />                                     |
| customer\_id        | BIGINT        | 客户ID    | <br />                                     |
| customer\_name      | VARCHAR(100)  | 客户名称    | 冗余                                         |
| contract\_no        | VARCHAR(50)   | 原合同号    | <br />                                     |
| product             | VARCHAR(200)  | 续费产品名称  | <br />                                     |
| amount              | DECIMAL(18,2) | 续费金额    | <br />                                     |
| start\_date         | DATE          | 新合同开始日期 | <br />                                     |
| end\_date           | DATE          | 新合同结束日期 | <br />                                     |
| original\_end\_date | DATE          | 原合同到期日期 | <br />                                     |
| days\_remaining     | INT           | 剩余天数    | <br />                                     |
| status              | VARCHAR(20)   | 状态      | pending/negotiating/confirmed/renewed/lost |
| lost\_reason        | VARCHAR(200)  | 流失原因    | <br />                                     |
| owner\_id           | BIGINT        | 负责人     | <br />                                     |
| owner\_name         | VARCHAR(100)  | 负责人姓名   | 冗余                                         |
| handler\_id         | BIGINT        | 处理人     | <br />                                     |
| remark              | TEXT          | 备注      | <br />                                     |
| create\_time        | DATETIME      | 创建时间    | <br />                                     |

***

### 3.10 业务员业绩模块

#### 3.10.1 功能概述

管理业务员业绩，支持个人和团队业绩统计、目标考核和提成计算。

#### 3.10.2 功能清单

| 功能     | 描述        | 优先级 |
| ------ | --------- | --- |
| 业绩统计   | 统计个人和团队业绩 | P0  |
| 业绩排行   | 业务员业绩排行   | P0  |
| 目标管理   | 设置和管理销售目标 | P0  |
| 目标达成   | 统计目标达成率   | P0  |
| 提成计算   | 计算业务员提成   | P0  |
| 业绩趋势   | 展示业绩趋势图   | P1  |
| 客户开发统计 | 统计新客户开发情况 | P0  |

#### 3.10.3 数据模型

**sales\_performance（销售业绩表）**

| 字段                   | 类型            | 说明    | 备注      |
| -------------------- | ------------- | ----- | ------- |
| id                   | BIGINT        | 主键    | <br />  |
| user\_id             | BIGINT        | 业务员ID | <br />  |
| user\_name           | VARCHAR(100)  | 业务员姓名 | 冗余      |
| period               | VARCHAR(20)   | 统计周期  | 2026-05 |
| contract\_count      | INT           | 合同数量  | <br />  |
| contract\_amount     | DECIMAL(18,2) | 合同金额  | <br />  |
| payment\_amount      | DECIMAL(18,2) | 回款金额  | <br />  |
| new\_customer\_count | INT           | 新客户数量 | <br />  |
| renewal\_count       | INT           | 续费数量  | <br />  |
| renewal\_amount      | DECIMAL(18,2) | 续费金额  | <br />  |
| create\_time         | DATETIME      | 创建时间  | <br />  |

**sales\_target（销售目标表）**

| 字段                      | 类型            | 说明     | 备注      |
| ----------------------- | ------------- | ------ | ------- |
| id                      | BIGINT        | 主键     | <br />  |
| user\_id                | BIGINT        | 业务员ID  | <br />  |
| period                  | VARCHAR(20)   | 目标周期   | 2026-05 |
| target\_amount          | DECIMAL(18,2) | 目标金额   | <br />  |
| target\_contract\_count | INT           | 目标合同数  | <br />  |
| target\_new\_customer   | INT           | 目标新客户数 | <br />  |
| create\_time            | DATETIME      | 创建时间   | <br />  |

**commission\_rule（提成规则表）**

| 字段               | 类型            | 说明   | 备注        |
| ---------------- | ------------- | ---- | --------- |
| id               | BIGINT        | 主键   | <br />    |
| rule\_name       | VARCHAR(100)  | 规则名称 | <br />    |
| min\_amount      | DECIMAL(18,2) | 最低金额 | <br />    |
| max\_amount      | DECIMAL(18,2) | 最高金额 | NULL表示无上限 |
| commission\_rate | DECIMAL(5,2)  | 提成比例 | 百分比       |
| create\_time     | DATETIME      | 创建时间 | <br />    |

**commission\_record（提成记录表）**

| 字段                 | 类型            | 说明    | 备注           |
| ------------------ | ------------- | ----- | ------------ |
| id                 | BIGINT        | 主键    | <br />       |
| user\_id           | BIGINT        | 业务员ID | <br />       |
| user\_name         | VARCHAR(100)  | 业务员姓名 | 冗余           |
| period             | VARCHAR(20)   | 统计周期  | 2026-05      |
| base\_amount       | DECIMAL(18,2) | 提成基数  | <br />       |
| commission\_rate   | DECIMAL(5,2)  | 提成比例  | <br />       |
| commission\_amount | DECIMAL(18,2) | 提成金额  | <br />       |
| status             | VARCHAR(20)   | 状态    | pending/paid |
| create\_time       | DATETIME      | 创建时间  | <br />       |

***

### 3.11 成本利润管理模块

#### 3.11.1 功能概述

管理产品成本和项目成本，支持报价单和合同的利润计算、利润分析和成本统计。

#### 3.11.2 功能清单

| 功能     | 描述          | 优先级 |
| ------ | ----------- | --- |
| 产品成本管理 | 管理产品单位成本    | P0  |
| 报价单利润  | 计算报价单利润     | P0  |
| 合同利润   | 计算合同利润      | P0  |
| 利润分析   | 多维度利润分析     | P0  |
| 成本统计   | 统计产品成本      | P0  |
| 项目成本   | 管理项目额外成本    | P1  |
| 毛利率排行  | 产品和业务员毛利率排行 | P1  |

#### 3.11.3 数据模型

**product\_cost（产品成本表）**

| 字段           | 类型            | 说明   | 备注     |
| ------------ | ------------- | ---- | ------ |
| id           | BIGINT        | 主键   | <br /> |
| product\_id  | BIGINT        | 产品ID | <br /> |
| unit\_cost   | DECIMAL(18,2) | 单位成本 | <br /> |
| create\_time | DATETIME      | 创建时间 | <br /> |
| update\_time | DATETIME      | 更新时间 | <br /> |

**quotation\_profit（报价单利润表）**

| 字段                  | 类型            | 说明    | 备注     |
| ------------------- | ------------- | ----- | ------ |
| id                  | BIGINT        | 主键    | <br /> |
| quotation\_id       | BIGINT        | 报价单ID | <br /> |
| quotation\_no       | VARCHAR(50)   | 报价单号  | <br /> |
| total\_amount       | DECIMAL(18,2) | 报价总额  | <br /> |
| total\_cost         | DECIMAL(18,2) | 总成本   | <br /> |
| gross\_profit       | DECIMAL(18,2) | 毛利润   | <br /> |
| gross\_profit\_rate | DECIMAL(5,2)  | 毛利率   | <br /> |
| calculate\_time     | DATETIME      | 计算时间  | <br /> |

**contract\_profit（合同利润表）**

| 字段                  | 类型            | 说明   | 备注     |
| ------------------- | ------------- | ---- | ------ |
| id                  | BIGINT        | 主键   | <br /> |
| contract\_id        | BIGINT        | 合同ID | <br /> |
| contract\_no        | VARCHAR(50)   | 合同号  | <br /> |
| total\_amount       | DECIMAL(18,2) | 合同金额 | <br /> |
| total\_cost         | DECIMAL(18,2) | 总成本  | <br /> |
| gross\_profit       | DECIMAL(18,2) | 毛利润  | <br /> |
| gross\_profit\_rate | DECIMAL(5,2)  | 毛利率  | <br /> |
| calculate\_time     | DATETIME      | 计算时间 | <br /> |

**project\_cost（项目成本表）**

| 字段           | 类型            | 说明   | 备注                   |
| ------------ | ------------- | ---- | -------------------- |
| id           | BIGINT        | 主键   | <br />               |
| project\_id  | BIGINT        | 项目ID | delivery\_project.id |
| cost\_type   | VARCHAR(50)   | 成本类型 | labor/travel/other   |
| amount       | DECIMAL(18,2) | 成本金额 | <br />               |
| description  | VARCHAR(500)  | 成本说明 | <br />               |
| create\_time | DATETIME      | 创建时间 | <br />               |

***

### 3.12 产品信息管理模块

#### 3.12.1 功能概述

管理产品信息，支持产品分类、价格管理、库存管理和硬件专属字段。

#### 3.12.2 功能清单

| 功能     | 描述       | 优先级 |
| ------ | -------- | --- |
| 产品分类   | 树形结构分类管理 | P0  |
| 产品列表   | 展示产品信息   | P0  |
| 产品编辑   | 编辑产品信息   | P0  |
| 产品上下架  | 控制产品可见性  | P0  |
| 价格管理   | 管理产品价格   | P0  |
| 成本管理   | 管理产品成本   | P0  |
| 硬件规格管理 | 管理硬件规格字段 | P0  |
| 库存管理   | 管理产品库存   | P0  |
| 产品编码生成 | 自动生成产品编码 | P0  |

#### 3.12.3 数据模型

**product\_category（产品分类表）**

| 字段          | 类型           | 说明    | 备注     |
| ----------- | ------------ | ----- | ------ |
| id          | BIGINT       | 主键    | <br /> |
| name        | VARCHAR(100) | 分类名称  | <br /> |
| parent\_id  | BIGINT       | 父分类ID | 0表示顶级  |
| level       | INT          | 层级    | 1/2/3  |
| sort        | INT          | 排序    | <br /> |
| description | TEXT         | 描述    | <br /> |

**product（产品表）**

| 字段               | 类型            | 说明   | 备注                |
| ---------------- | ------------- | ---- | ----------------- |
| id               | BIGINT        | 主键   | <br />            |
| code             | VARCHAR(50)   | 产品编码 | PROD+5位序号         |
| name             | VARCHAR(200)  | 产品名称 | <br />            |
| category\_id     | BIGINT        | 分类ID | <br />            |
| type             | VARCHAR(20)   | 产品类型 | software/hardware |
| unit             | VARCHAR(20)   | 单位   | 个/套/年/月           |
| price            | DECIMAL(18,2) | 标准价格 | <br />            |
| cost\_price      | DECIMAL(18,2) | 成本价  | <br />            |
| specification    | VARCHAR(500)  | 规格型号 | 硬件特有              |
| brand            | VARCHAR(100)  | 品牌   | 硬件特有              |
| model            | VARCHAR(100)  | 型号   | 硬件特有              |
| warranty\_period | VARCHAR(50)   | 保修期  | 硬件特有              |
| stock\_quantity  | INT           | 库存数量 | 硬件特有              |
| min\_stock       | INT           | 最小库存 | 预警值               |
| is\_active       | INT           | 是否上架 | 1-上架 0-下架         |
| description      | TEXT          | 产品描述 | <br />            |
| image            | VARCHAR(500)  | 产品图片 | <br />            |
| create\_time     | DATETIME      | 创建时间 | <br />            |
| update\_time     | DATETIME      | 更新时间 | <br />            |

***

### 3.13 业务员工作量管理模块

#### 3.13.1 功能概述

管理业务员日常工作量，支持外勤打卡、拜访记录、工作日志、工作量统计与考核。

#### 3.13.2 功能清单

| 功能     | 描述            | 优先级 |
| ------ | ------------- | --- |
| 外勤打卡   | 业务员外勤签到打卡，含定位 | P0  |
| 拜访记录   | 记录客户拜访情况      | P0  |
| 工作日志   | 每日工作日志填写      | P0  |
| 工作量统计  | 统计业务员工作量数据    | P0  |
| 拜访路线规划 | 规划最优拜访路线      | P1  |
| 考勤管理   | 业务员考勤统计       | P0  |
| 工作量考核  | 工作量考核指标设置     | P0  |
| 工作量排行  | 业务员工作量排行      | P1  |

#### 3.13.3 数据模型

**attendance\_record（考勤打卡表）**

| 字段             | 类型            | 说明     | 备注                                |
| -------------- | ------------- | ------ | --------------------------------- |
| id             | BIGINT        | 主键     | <br />                            |
| user\_id       | BIGINT        | 业务员ID  | user.id                           |
| user\_name     | VARCHAR(100)  | 业务员姓名  | 冗余                                |
| check\_type    | VARCHAR(20)   | 打卡类型   | check\_in/check\_out/field\_visit |
| check\_time    | DATETIME      | 打卡时间   | <br />                            |
| latitude       | DECIMAL(10,6) | 纬度     | 地图定位                              |
| longitude      | DECIMAL(10,6) | 经度     | 地图定位                              |
| address        | VARCHAR(500)  | 打卡地址   | 地理编码解析                            |
| customer\_id   | BIGINT        | 关联客户ID | 拜访打卡时关联                           |
| customer\_name | VARCHAR(100)  | 客户名称   | 冗余                                |
| photo          | VARCHAR(500)  | 打卡照片   | 现场照片                              |
| remark         | TEXT          | 备注     | <br />                            |
| create\_time   | DATETIME      | 创建时间   | <br />                            |

**visit\_log（拜访日志表）**

| 字段             | 类型            | 说明     | 备注                                  |
| -------------- | ------------- | ------ | ----------------------------------- |
| id             | BIGINT        | 主键     | <br />                              |
| user\_id       | BIGINT        | 业务员ID  | user.id                             |
| user\_name     | VARCHAR(100)  | 业务员姓名  | 冗余                                  |
| customer\_id   | BIGINT        | 客户ID   | customer.id                         |
| customer\_name | VARCHAR(100)  | 客户名称   | 冗余                                  |
| visit\_date    | DATE          | 拜访日期   | <br />                              |
| start\_time    | TIME          | 开始时间   | <br />                              |
| end\_time      | TIME          | 结束时间   | <br />                              |
| visit\_type    | VARCHAR(20)   | 拜访类型   | new/renewal/maintenance/negotiation |
| latitude       | DECIMAL(10,6) | 纬度     | 拜访定位                                |
| longitude      | DECIMAL(10,6) | 经度     | 拜访定位                                |
| address        | VARCHAR(500)  | 拜访地址   | <br />                              |
| content        | TEXT          | 拜访内容   | <br />                              |
| result         | TEXT          | 拜访结果   | <br />                              |
| next\_plan     | TEXT          | 下次拜访计划 | <br />                              |
| photos         | TEXT          | 现场照片   | 多张，逗号分隔                             |
| satisfaction   | INT           | 客户满意度  | 1-5                                 |
| create\_time   | DATETIME      | 创建时间   | <br />                              |

**work\_log（工作日志表）**

| 字段               | 类型           | 说明      | 备注      |
| ---------------- | ------------ | ------- | ------- |
| id               | BIGINT       | 主键      | <br />  |
| user\_id         | BIGINT       | 业务员ID   | user.id |
| user\_name       | VARCHAR(100) | 业务员姓名   | 冗余      |
| log\_date        | DATE         | 日志日期    | <br />  |
| work\_summary    | TEXT         | 工作总结    | <br />  |
| completed\_tasks | TEXT         | 完成的任务   | JSON格式  |
| pending\_tasks   | TEXT         | 待完成任务   | JSON格式  |
| issues           | TEXT         | 遇到的问题   | <br />  |
| tomorrow\_plan   | TEXT         | 明日计划    | <br />  |
| check\_in\_count | INT          | 今日打卡次数  | <br />  |
| visit\_count     | INT          | 今日拜访客户数 | <br />  |
| travel\_km       | DECIMAL(8,2) | 今日行程公里数 | <br />  |
| create\_time     | DATETIME     | 创建时间    | <br />  |

**workload\_statistics（工作量统计表）**

| 字段                   | 类型            | 说明         | 备注      |
| -------------------- | ------------- | ---------- | ------- |
| id                   | BIGINT        | 主键         | <br />  |
| user\_id             | BIGINT        | 业务员ID      | user.id |
| user\_name           | VARCHAR(100)  | 业务员姓名      | 冗余      |
| period               | VARCHAR(20)   | 统计周期       | 2026-05 |
| total\_check\_in     | INT           | 总打卡次数      | <br />  |
| total\_visit         | INT           | 总拜访次数      | <br />  |
| total\_new\_customer | INT           | 新开发客户数     | <br />  |
| total\_follow\_up    | INT           | 跟进次数       | <br />  |
| total\_travel\_km    | DECIMAL(10,2) | 总行程公里数     | <br />  |
| avg\_visit\_duration | DECIMAL(5,2)  | 平均拜访时长(小时) | <br />  |
| workload\_score      | DECIMAL(5,2)  | 工作量评分      | <br />  |
| create\_time         | DATETIME      | 创建时间       | <br />  |

**workload\_target（工作量考核表）**

| 字段                    | 类型            | 说明       | 备注      |
| --------------------- | ------------- | -------- | ------- |
| id                    | BIGINT        | 主键       | <br />  |
| user\_id              | BIGINT        | 业务员ID    | user.id |
| period                | VARCHAR(20)   | 考核周期     | 2026-05 |
| target\_visit         | INT           | 目标拜访次数   | <br />  |
| target\_new\_customer | INT           | 目标新开发客户数 | <br />  |
| target\_check\_in     | INT           | 目标打卡次数   | <br />  |
| target\_travel\_km    | DECIMAL(10,2) | 目标行程公里数  | <br />  |
| actual\_visit         | INT           | 实际拜访次数   | <br />  |
| actual\_new\_customer | INT           | 实际新开发客户数 | <br />  |
| actual\_check\_in     | INT           | 实际打卡次数   | <br />  |
| actual\_travel\_km    | DECIMAL(10,2) | 实际行程公里数  | <br />  |
| achievement\_rate     | DECIMAL(5,2)  | 达成率      | 百分比     |
| create\_time          | DATETIME      | 创建时间     | <br />  |

***

### 3.14 地图定位模块

#### 3.14.1 功能概述

提供地图定位服务，支持客户位置标记、拜访路线规划、外勤轨迹记录、客户分布热力图。

#### 3.14.2 功能清单

| 功能     | 描述         | 优先级 |
| ------ | ---------- | --- |
| 客户地图标记 | 在地图上标记客户位置 | P0  |
| 定位打卡   | 基于定位的外勤打卡  | P0  |
| 拜访路线规划 | 规划最优拜访路线   | P0  |
| 外勤轨迹记录 | 记录业务员外勤轨迹  | P0  |
| 客户分布图  | 展示客户地理分布   | P0  |
| 热力图展示  | 客户密度热力图    | P1  |
| 附近客户   | 查找附近的客户    | P1  |
| 导航功能   | 导航到客户地址    | P0  |
| 地理编码   | 地址与经纬度互转   | P0  |

#### 3.14.3 数据模型

**customer\_location（客户位置表）**

| 字段              | 类型            | 说明     | 备注                     |
| --------------- | ------------- | ------ | ---------------------- |
| id              | BIGINT        | 主键     | <br />                 |
| customer\_id    | BIGINT        | 客户ID   | customer.id            |
| latitude        | DECIMAL(10,6) | 纬度     | <br />                 |
| longitude       | DECIMAL(10,6) | 经度     | <br />                 |
| address         | VARCHAR(500)  | 详细地址   | <br />                 |
| geocode\_status | VARCHAR(20)   | 地理编码状态 | pending/success/failed |
| create\_time    | DATETIME      | 创建时间   | <br />                 |
| update\_time    | DATETIME      | 更新时间   | <br />                 |

**track\_record（轨迹记录表）**

| 字段           | 类型            | 说明       | 备注      |
| ------------ | ------------- | -------- | ------- |
| id           | BIGINT        | 主键       | <br />  |
| user\_id     | BIGINT        | 业务员ID    | user.id |
| track\_date  | DATE          | 轨迹日期     | <br />  |
| latitude     | DECIMAL(10,6) | 纬度       | <br />  |
| longitude    | DECIMAL(10,6) | 经度       | <br />  |
| speed        | DECIMAL(5,2)  | 速度(km/h) | <br />  |
| direction    | INT           | 方向(角度)   | 0-360   |
| accuracy     | DECIMAL(5,2)  | 精度(米)    | <br />  |
| record\_time | DATETIME      | 记录时间     | <br />  |
| create\_time | DATETIME      | 创建时间     | <br />  |

***

### 3.15 安卓手机端模块

#### 3.15.1 功能概述

基于UniApp开发安卓手机端App，支持外勤打卡、客户管理、拜访记录、消息推送等移动端核心功能。

#### 3.15.2 功能清单

| 功能    | 描述         | 优先级 |
| ----- | ---------- | --- |
| 用户登录  | 手机号/用户名登录  | P0  |
| 首页仪表盘 | 展示核心数据概览   | P0  |
| 客户列表  | 查看和搜索客户    | P0  |
| 客户详情  | 查看客户详细信息   | P0  |
| 外勤打卡  | 基于GPS定位打卡  | P0  |
| 拜访记录  | 移动端快速记录拜访  | P0  |
| 工作日志  | 移动端填写工作日志  | P0  |
| 日程提醒  | 日程提醒推送     | P0  |
| 消息通知  | 系统消息推送     | P0  |
| 地图导航  | 导航到客户地址    | P0  |
| 拍照上传  | 现场拍照上传     | P0  |
| 语音输入  | 语音转文字输入    | P1  |
| 离线缓存  | 支持离线查看客户信息 | P1  |
| 指纹登录  | 指纹/面部识别登录  | P1  |

#### 3.15.3 技术架构

**前端技术栈：**

| 技术         | 用途    | 版本    |
| ---------- | ----- | ----- |
| UniApp     | 跨平台框架 | 最新稳定版 |
| Vue3       | 前端框架  | 最新稳定版 |
| uView UI   | UI组件库 | 最新稳定版 |
| Vuex/Pinia | 状态管理  | 最新稳定版 |

**移动端专属API：**

| API                          | 用途   | 说明      |
| ---------------------------- | ---- | ------- |
| uni.getLocation              | 获取定位 | GPS定位   |
| uni.chooseImage              | 选择图片 | 拍照或相册   |
| uni.openLocation             | 打开地图 | 查看位置    |
| uni.makePhoneCall            | 拨打电话 | 一键拨号    |
| uni.scanCode                 | 扫码   | 二维码/条形码 |
| uni.startSoterAuthentication | 生物识别 | 指纹/面部   |

#### 3.15.4 数据同步策略

| 场景   | 策略    | 说明         |
| ---- | ----- | ---------- |
| 客户数据 | 增量同步  | 仅同步增量数据    |
| 打卡记录 | 实时上传  | 打卡后立即上传    |
| 拜访记录 | 实时上传  | 拜访后立即上传    |
| 工作日志 | 实时上传  | 保存后立即上传    |
| 离线数据 | 本地缓存  | SQLite本地存储 |
| 冲突处理 | 服务器优先 | 以服务器数据为准   |

***

## 四、定时任务设计

| 任务名称                | 执行时间     | 功能描述        | 关联模块  |
| ------------------- | -------- | ----------- | ----- |
| CustomerRecycleJob  | 每天凌晨2点   | 回收未跟进/未成交客户 | 公海管理  |
| VisitPlanJob        | 每天凌晨3点   | 生成回访计划      | 客户回访  |
| RenewalReminderJob  | 每天凌晨4点   | 生成续费提醒      | 客户续费  |
| RecycleReminderJob  | 每天上午9点   | 发送回收前提醒     | 公海管理  |
| ScheduleReminderJob | 每5分钟     | 检查并发送日程提醒   | 日程管理  |
| PerformanceCalcJob  | 每天凌晨1点   | 计算昨日业绩      | 业绩管理  |
| CommissionCalcJob   | 每月1日凌晨1点 | 计算上月提成      | 业绩管理  |
| StockAlertJob       | 每天上午10点  | 检查库存预警      | 产品管理  |
| WorkloadCalcJob     | 每天凌晨1:30 | 计算昨日工作量统计   | 工作量管理 |
| TrackCleanJob       | 每周日凌晨3点  | 清理过期轨迹数据    | 地图定位  |

***

## 五、数据库表总览

### 5.1 客户相关（5张）

- customer（客户表）
- sea\_customer（公海客户表）
- follow\_record（跟进记录表）
- sea\_config（公海配置表）
- claim\_record（领取记录表）

### 5.2 销售相关（4张）

- sales\_lead（销售线索表）
- business\_opportunity（商机表）
- product（产品表）
- product\_category（产品分类表）

### 5.3 报价合同（4张）

- quotation（报价单表）
- quotation\_item（报价明细表）
- contract（合同表）
- payment\_record（回款记录表）

### 5.4 交付回访（7张）

- delivery\_project（交付项目表）
- delivery\_stage（交付阶段表）
- delivery\_task（交付任务表）
- delivery\_document（交付文档表）
- visit\_record（回访记录表）
- visit\_problem（回访问题表）
- visit\_plan（回访计划表）

### 5.5 续费日程（5张）

- renewal\_record（续费记录表）
- renewal\_reminder（续费提醒表）
- renewal\_followup（续费跟进表）
- schedule（日程表）
- schedule\_reminder（日程提醒表）

### 5.6 业绩成本（6张）

- sales\_performance（销售业绩表）
- sales\_target（销售目标表）
- commission\_rule（提成规则表）
- commission\_record（提成记录表）
- product\_cost（产品成本表）
- quotation\_profit（报价单利润表）
- contract\_profit（合同利润表）

### 5.7 系统相关（5张）

- user（用户表）
- role（角色表）
- user\_role（用户角色关联表）
- menu（菜单表）
- role\_menu（角色菜单关联表）

### 5.8 工作量管理（5张）

- attendance\_record（考勤打卡表）
- visit\_log（拜访日志表）
- work\_log（工作日志表）
- workload\_statistics（工作量统计表）
- workload\_target（工作量考核表）

### 5.9 地图定位（2张）

- customer\_location（客户位置表）
- track\_record（轨迹记录表）

***

## 六、API接口设计

### 6.1 客户管理API

| 方法     | 路径                    | 说明      | 权限        |
| ------ | --------------------- | ------- | --------- |
| GET    | /api/customer/list    | 客户列表    | 销售/经理/管理员 |
| POST   | /api/customer         | 创建客户    | 销售/经理/管理员 |
| PUT    | /api/customer/{id}    | 更新客户    | 销售/经理/管理员 |
| DELETE | /api/customer/{id}    | 删除客户    | 经理/管理员    |
| GET    | /api/customer/{id}    | 客户详情    | 销售/经理/管理员 |
| POST   | /api/customer/import  | Excel导入 | 经理/管理员    |
| GET    | /api/customer/export  | Excel导出 | 销售/经理/管理员 |
| POST   | /api/customer/release | 释放到公海   | 销售        |
| POST   | /api/customer/merge   | 合并客户    | 经理/管理员    |

### 6.2 公海管理API

| 方法   | 路径                       | 说明     | 权限        |
| ---- | ------------------------ | ------ | --------- |
| GET  | /api/sea-customer/list   | 公海客户列表 | 销售/经理/管理员 |
| POST | /api/sea-customer/claim  | 领取公海客户 | 销售        |
| GET  | /api/sea-customer/config | 获取公海配置 | 经理/管理员    |
| PUT  | /api/sea-customer/config | 更新公海配置 | 经理/管理员    |

### 6.3 线索管理API

| 方法   | 路径                           | 说明    | 权限        |
| ---- | ---------------------------- | ----- | --------- |
| GET  | /api/sales-lead/list         | 线索列表  | 销售/经理/管理员 |
| POST | /api/sales-lead              | 创建线索  | 销售/经理/管理员 |
| PUT  | /api/sales-lead/{id}/assign  | 分配线索  | 经理/管理员    |
| POST | /api/sales-lead/{id}/convert | 转化为客户 | 销售        |
| PUT  | /api/sales-lead/{id}/invalid | 标记无效  | 销售        |

### 6.4 商机管理API

| 方法   | 路径                            | 说明   | 权限        |
| ---- | ----------------------------- | ---- | --------- |
| GET  | /api/opportunity/list         | 商机列表 | 销售/经理/管理员 |
| POST | /api/opportunity              | 创建商机 | 销售/经理/管理员 |
| PUT  | /api/opportunity/{id}         | 更新商机 | 销售/经理/管理员 |
| POST | /api/opportunity/{id}/advance | 推进阶段 | 销售        |
| POST | /api/opportunity/{id}/close   | 关闭商机 | 销售        |
| GET  | /api/opportunity/dashboard    | 商机看板 | 经理/管理员    |

### 6.5 报价管理API

| 方法   | 路径                          | 说明      | 权限        |
| ---- | --------------------------- | ------- | --------- |
| GET  | /api/quotation/list         | 报价单列表   | 销售/经理/管理员 |
| POST | /api/quotation              | 创建报价单   | 销售/经理/管理员 |
| PUT  | /api/quotation/{id}         | 更新报价单   | 销售/经理/管理员 |
| GET  | /api/quotation/{id}         | 报价单详情   | 销售/经理/管理员 |
| POST | /api/quotation/{id}/confirm | 确认报价单   | 销售        |
| POST | /api/quotation/{id}/convert | 转为合同    | 销售        |
| GET  | /api/quotation/{id}/profit  | 获取报价单利润 | 销售/经理/管理员 |
| GET  | /api/quotation/export/{id}  | 导出报价单   | 销售/经理/管理员 |

### 6.6 合同管理API

| 方法   | 路径                        | 说明     | 权限        |
| ---- | ------------------------- | ------ | --------- |
| GET  | /api/contract/list        | 合同列表   | 销售/经理/管理员 |
| POST | /api/contract             | 创建合同   | 销售/经理/管理员 |
| PUT  | /api/contract/{id}        | 更新合同   | 销售/经理/管理员 |
| GET  | /api/contract/{id}        | 合同详情   | 销售/经理/管理员 |
| POST | /api/contract/{id}/active | 激活合同   | 经理/管理员    |
| GET  | /api/contract/{id}/profit | 获取合同利润 | 销售/经理/管理员 |

### 6.7 回款管理API

| 方法   | 路径                | 说明     | 权限        |
| ---- | ----------------- | ------ | --------- |
| GET  | /api/payment/list | 回款记录列表 | 销售/经理/管理员 |
| POST | /api/payment      | 创建回款记录 | 销售/经理/管理员 |
| PUT  | /api/payment/{id} | 更新回款记录 | 销售/经理/管理员 |
| GET  | /api/payment/plan | 回款计划列表 | 销售/经理/管理员 |

### 6.8 交付管理API

| 方法   | 路径                                | 说明     | 权限     |
| ---- | --------------------------------- | ------ | ------ |
| GET  | /api/delivery-project/list        | 交付项目列表 | 经理/管理员 |
| POST | /api/delivery-project             | 创建交付项目 | 经理/管理员 |
| PUT  | /api/delivery-project/{id}        | 更新交付项目 | 经理/管理员 |
| GET  | /api/delivery-project/{id}        | 交付项目详情 | 经理/管理员 |
| POST | /api/delivery-project/{id}/accept | 项目验收   | 经理/管理员 |
| GET  | /api/delivery-task/list           | 交付任务列表 | 经理/管理员 |
| POST | /api/delivery-task                | 创建交付任务 | 经理/管理员 |

### 6.9 回访管理API

| 方法   | 路径              | 说明     | 权限        |
| ---- | --------------- | ------ | --------- |
| GET  | /api/visit/list | 回访记录列表 | 销售/经理/管理员 |
| POST | /api/visit      | 创建回访记录 | 销售/经理/管理员 |
| PUT  | /api/visit/{id} | 更新回访记录 | 销售/经理/管理员 |
| GET  | /api/visit/{id} | 回访记录详情 | 销售/经理/管理员 |

### 6.10 续费管理API

| 方法   | 路径                        | 说明     | 权限        |
| ---- | ------------------------- | ------ | --------- |
| GET  | /api/renewal/list         | 续费记录列表 | 销售/经理/管理员 |
| POST | /api/renewal              | 创建续费记录 | 销售/经理/管理员 |
| PUT  | /api/renewal/{id}         | 更新续费记录 | 销售/经理/管理员 |
| POST | /api/renewal/{id}/confirm | 确认续费   | 销售/经理/管理员 |
| GET  | /api/renewal/statistics   | 续费统计   | 经理/管理员    |

### 6.11 业绩管理API

| 方法   | 路径                        | 说明   | 权限        |
| ---- | ------------------------- | ---- | --------- |
| GET  | /api/performance/list     | 业绩列表 | 销售/经理/管理员 |
| GET  | /api/performance/ranking  | 业绩排行 | 经理/管理员    |
| GET  | /api/performance/trend    | 业绩趋势 | 销售/经理/管理员 |
| GET  | /api/sales-target/list    | 目标列表 | 销售/经理/管理员 |
| POST | /api/sales-target         | 创建目标 | 经理/管理员    |
| GET  | /api/commission/list      | 提成列表 | 销售/经理/管理员 |
| POST | /api/commission/calculate | 计算提成 | 管理员       |

### 6.12 利润管理API

| 方法   | 路径                         | 说明      | 权限        |
| ---- | -------------------------- | ------- | --------- |
| GET  | /api/profit/quotation/{id} | 报价单利润   | 销售/经理/管理员 |
| POST | /api/profit/quotation/{id} | 计算报价单利润 | 销售/经理/管理员 |
| GET  | /api/profit/contract/{id}  | 合同利润    | 销售/经理/管理员 |
| POST | /api/profit/contract/{id}  | 计算合同利润  | 销售/经理/管理员 |
| GET  | /api/profit/statistics     | 利润统计    | 经理/管理员    |

### 6.13 产品管理API

| 方法     | 路径                         | 说明     | 权限        |
| ------ | -------------------------- | ------ | --------- |
| GET    | /api/product/list          | 产品列表   | 销售/经理/管理员 |
| POST   | /api/product               | 创建产品   | 经理/管理员    |
| PUT    | /api/product/{id}          | 更新产品   | 经理/管理员    |
| DELETE | /api/product/{id}          | 删除产品   | 管理员       |
| GET    | /api/product/category/list | 分类列表   | 销售/经理/管理员 |
| POST   | /api/product/category      | 创建分类   | 管理员       |
| GET    | /api/product/cost          | 获取产品成本 | 经理/管理员    |
| PUT    | /api/product/cost          | 更新产品成本 | 经理/管理员    |

### 6.14 工作量管理API

| 方法   | 路径                        | 说明     | 权限        |
| ---- | ------------------------- | ------ | --------- |
| POST | /api/attendance/check-in  | 打卡     | 所有用户      |
| GET  | /api/attendance/list      | 打卡记录列表 | 销售/经理/管理员 |
| POST | /api/visit-log            | 创建拜访记录 | 销售/经理/管理员 |
| GET  | /api/visit-log/list       | 拜访记录列表 | 销售/经理/管理员 |
| POST | /api/work-log             | 创建工作日志 | 销售/经理/管理员 |
| GET  | /api/work-log/list        | 工作日志列表 | 销售/经理/管理员 |
| GET  | /api/workload/statistics  | 工作量统计  | 销售/经理/管理员 |
| GET  | /api/workload/ranking     | 工作量排行  | 经理/管理员    |
| GET  | /api/workload/target/list | 考核目标列表 | 销售/经理/管理员 |
| POST | /api/workload/target      | 创建考核目标 | 经理/管理员    |

### 6.15 地图定位API

| 方法   | 路径                          | 说明       | 权限        |
| ---- | --------------------------- | -------- | --------- |
| GET  | /api/map/customer-locations | 获取客户位置列表 | 销售/经理/管理员 |
| POST | /api/map/customer-location  | 更新客户位置   | 销售/经理/管理员 |
| GET  | /api/map/nearby-customers   | 查找附近客户   | 销售/经理/管理员 |
| POST | /api/map/track              | 上传轨迹点    | 销售/经理/管理员 |
| GET  | /api/map/track/list         | 获取轨迹列表   | 销售/经理/管理员 |
| GET  | /api/map/route              | 规划拜访路线   | 销售/经理/管理员 |
| POST | /api/map/geocode            | 地址转经纬度   | 所有用户      |
| POST | /api/map/reverse-geocode    | 经纬度转地址   | 所有用户      |

### 6.16 移动端API

| 方法   | 路径                                  | 说明      | 权限   |
| ---- | ----------------------------------- | ------- | ---- |
| POST | /api/mobile/login                   | 移动端登录   | 所有用户 |
| GET  | /api/mobile/dashboard               | 移动端首页数据 | 所有用户 |
| GET  | /api/mobile/customer/list           | 移动端客户列表 | 所有用户 |
| GET  | /api/mobile/customer/{id}           | 移动端客户详情 | 所有用户 |
| POST | /api/mobile/sync                    | 数据同步    | 所有用户 |
| GET  | /api/mobile/notifications           | 获取消息通知  | 所有用户 |
| PUT  | /api/mobile/notifications/{id}/read | 标记消息已读  | 所有用户 |

***

## 七、安全设计

### 7.1 认证授权

- JWT Token认证
- 密码BCrypt加密存储
- 会话超时控制

### 7.2 权限控制

| 角色    | 权限范围           |
| ----- | -------------- |
| 超级管理员 | 所有权限           |
| 销售经理  | 团队数据查看、编辑，客户分配 |
| 销售员   | 个人数据查看、编辑      |
| 客服专员  | 回访、续费相关权限      |

### 7.3 数据安全

- SQL注入防护（参数化查询）
- XSS防护（输入过滤）
- 操作日志记录
- 敏感数据加密存储

***

## 八、性能优化

### 8.1 数据库优化

- 合理索引设计
- 分页查询优化
- 冗余字段减少JOIN

### 8.2 缓存策略

- 字典数据缓存
- 公海配置缓存
- 产品信息缓存

### 8.3 并发控制

- 数据库事务保证一致性
- 乐观锁处理并发更新
- 分布式锁处理领取公海

***

## 九、扩展性设计

### 9.1 多态关联

- schedule表使用target\_id + target\_type实现多态关联
- reminder\_record表使用多态关联

### 9.2 插件化设计

- 第三方数据源导入插件
- 消息推送插件
- 报表导出插件

***

## 十、开发规范

### 10.1 命名规范

- 数据库表：小写下划线
- Python类：大驼峰（PascalCase）
- Python函数/方法：小写下划线（snake\_case）
- 常量：全大写下划线
- 文件名：小写下划线

### 10.2 代码规范

- API层（api/）：路由定义，依赖注入，请求验证
- 服务层（services/）：业务逻辑处理
- CRUD层（crud/）：数据库操作
- 模型层（models/）：SQLAlchemy数据模型
- 验证层（schemas/）：Pydantic数据验证

**遵循PEP 8编码规范：**

- 使用ruff或flake8进行代码检查
- 使用black进行代码格式化
- 使用isort进行导入排序

### 10.3 事务管理

- 使用SQLAlchemy Session管理事务
- 使用`@contextmanager`或依赖注入管理Session生命周期
- 多表操作必须使用`session.commit()`和`session.rollback()`

### 10.4 FastAPI最佳实践

- 使用`APIRouter`组织路由
- 使用依赖注入管理公共逻辑（如数据库Session、当前用户）
- 使用Pydantic模型进行请求/响应数据验证
- 使用`async def`处理I/O密集型操作
- 使用`BackgroundTasks`处理异步任务
- 使用`HTTPException`处理错误响应

### 10.5 数据验证

- 所有请求参数使用Pydantic模型验证
- 使用`Field`定义字段约束
- 使用`validator`装饰器自定义验证逻辑
- 响应模型使用`response_model`定义
- 涉及多表操作的方法必须使用@Transactional
- 公海领取、客户回收等关键操作必须保证原子性

***

## 十一、部署方案

### 11.1 环境要求

- Python 3.10+
- MySQL 8.0+
- pip/pipenv/poetry
- Node.js 18+（前端）

### 11.2 依赖安装

```bash
# 安装Python依赖
pip install -r requirements.txt

# 或使用poetry
poetry install
```

### 11.3 数据库迁移

```bash
# 初始化Alembic
alembic init alembic

# 生成迁移脚本
alembic revision --autogenerate -m "init"

# 执行迁移
alembic upgrade head
```

### 11.4 启动命令

```bash
# 开发环境
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产环境
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

***

## 十二、操作手册

### 12.1 客户管理操作

1. **新增客户**：进入客户管理页面，点击"新建"按钮，填写客户信息表单，保存
2. **导入客户**：下载Excel模板，填写客户数据，上传导入
3. **释放客户到公海**：在客户列表选择客户，点击"释放"按钮
4. **合并客户**：选择需要合并的两个客户，点击"合并"按钮
5. **查看企业详情**：在客户列表、公海客户列表、线索列表中，如果企业有entid，点击企业名称可跳转至RiskBird企业详情页面（https://www.riskbird.com/ent/）

### 12.2 公海管理操作

1. **领取公海客户**：进入公海池页面，选择客户，点击"领取"按钮
2. **配置公海规则**：进入公海配置页面，修改回收规则和领取限制

### 12.3 商机管理操作

1. **创建商机**：在客户详情页点击"创建商机"，填写商机信息
2. **推进阶段**：在商机详情页点击"推进"按钮
3. **商机关闭**：在商机详情页选择"赢单"或"输单"

### 12.4 报价管理操作

1. **创建报价单**：在商机详情页点击"创建报价单"，选择产品，设置数量和折扣
2. **导出报价单**：在报价单列表选择报价单，点击"导出PDF"
3. **转为合同**：在报价单详情页点击"转为合同"

### 12.5 合同管理操作

1. **创建合同**：从报价单转化或手动创建
2. **回款计划**：合同签订后自动生成回款计划，也可手动添加
3. **记录回款**：在回款列表点击"记录回款"，填写实际回款信息

### 12.6 交付管理操作

1. **创建交付项目**：合同审批通过后自动创建，或手动创建
2. **分配任务**：在交付项目详情页添加阶段和任务
3. **项目验收**：任务完成后点击"验收"按钮

### 12.7 回访管理操作

1. **查看回访计划**：进入回访管理页面，查看系统自动生成的回访计划
2. **执行回访**：选择待回访记录，点击"执行"按钮，填写回访内容
3. **记录问题**：在回访记录中添加问题

### 12.8 续费管理操作

1. **查看续费提醒**：进入续费管理页面，查看系统生成的续费提醒
2. **跟进续费**：选择续费记录，点击"跟进"按钮
3. **确认续费**：续费成功后点击"确认"按钮，系统自动创建新合同

### 12.9 业绩管理操作

1. **查看业绩**：进入业绩管理页面，查看个人和团队业绩
2. **查看排行**：查看业务员业绩排行
3. **设置目标**：经理可设置业务员月度目标

### 12.10 利润管理操作

1. **查看产品利润**：在产品列表查看产品利润率
2. **查看报价单利润**：在报价单列表或详情页查看利润数据
3. **查看合同利润**：在合同列表或详情页查看利润数据

### 12.11 产品管理操作

1. **新增产品**：进入产品管理页面，点击"新建"按钮，填写产品信息
2. **设置成本**：在产品列表点击"设置成本"按钮
3. **管理库存**：在产品列表查看和修改库存数量

***

## 十三、开发风险与注意事项

### 13.1 技术风险

| 风险     | 影响    | 解决方案       |
| ------ | ----- | ---------- |
| 并发领取公海 | 数据不一致 | 数据库事务+分布式锁 |
| 大数据量导入 | 性能问题  | 分批处理，异步执行  |
| 定时任务冲突 | 数据错误  | 任务调度控制     |
| 多态关联查询 | 性能下降  | 冗余字段优化     |

### 13.2 业务风险

| 风险      | 影响     | 解决方案       |
| ------- | ------ | ---------- |
| 客户重复    | 数据混乱   | 导入和转化时重复检测 |
| 成本数据不准确 | 利润计算错误 | 成本变更审计     |
| 业绩统计错误  | 提成计算错误 | 定期核对，异常检测  |

### 13.3 注意事项

1. 产品成本需要先在产品管理模块中设置
2. 如果产品没有设置成本，则该产品成本按0计算
3. 利润计算基于当前最新的产品成本
4. 查看报价单/合同详情时会自动加载利润数据
5. 毛利率计算公式：毛利润 / 合同金额 × 100%
6. 硬件产品需要单独管理库存
7. 业绩统计按回款金额计算，而非合同金额

***

## 十四、版本历史

| 版本   | 日期         | 内容               |
| ---- | ---------- | ---------------- |
| v1.0 | 2026-04-22 | 初始版本，基础CRM功能     |
| v2.0 | 2026-05-05 | 完整版，新增业绩、成本、硬件支持 |
| v2.1 | 2026-05-07 | 修复API路径、数据验证、操作日志等问题 |
| v2.2 | 2026-05-08 | 新增RiskBird企业详情跳转功能，添加entid字段 |

***

## 十五、开发实施日志

### 15.0 2026-05-08 开发日志

#### 15.0.1 新增功能：RiskBird企业详情跳转

**功能描述**：
在客户列表、公海客户列表、线索列表中，点击企业名称可直接跳转至RiskBird企业详情页面

**实现方案**：

1. **数据库修改**：
   - 在`customer`表中添加`entid`字段（VARCHAR(100)），用于存储RiskBird企业唯一标识
   - 在`sea_customer`表中添加`entid`字段（VARCHAR(100)）
   - 在`lead`表中添加`entid`字段（VARCHAR(100)）

2. **后端Schema修改**：
   - 在`CustomerBase`中添加`entid: Optional[str] = None`
   - 在`LeadBase`和`LeadUpdate`中添加`entid: Optional[str] = None`

3. **前端修改**：
   - 修改`CustomerList.vue`：将企业名称列改为可点击链接
   - 修改`SeaCustomerList.vue`：将企业名称列改为可点击链接
   - 修改`LeadList.vue`：将企业名称列改为可点击链接
   - 添加链接样式，鼠标悬停时显示下划线

4. **跳转URL格式**：
   ```
   https://www.riskbird.com/ent/{URL编码的企业名称}.html?entid={entid}
   ```
   - 企业名称使用`encodeURIComponent`进行URL编码
   - 仅当`entid`存在时显示为可点击链接
   - 点击后在新标签页打开（`target="_blank"`）

**修改文件清单**：
- `d:\ys\crrm\crm-backend\app\models\__init__.py`（数据库模型）
- `d:\ys\crrm\crm-backend\app\schemas\__init__.py`（Schema验证）
- `d:\ys\crrm\crm-frontend\src\views\customer\CustomerList.vue`（客户列表）
- `d:\ys\crrm\crm-frontend\src\views\customer\SeaCustomerList.vue`（公海客户列表）
- `d:\ys\crrm\crm-frontend\src\views\lead\LeadList.vue`（线索列表）
- `d:\ys\crrm\spec\spec.md`（开发文档）

**数据库迁移SQL**：
```sql
ALTER TABLE customer ADD COLUMN entid VARCHAR(100) COMMENT 'RiskBird企业ID';
ALTER TABLE sea_customer ADD COLUMN entid VARCHAR(100) COMMENT 'RiskBird企业ID';
ALTER TABLE lead ADD COLUMN entid VARCHAR(100) COMMENT 'RiskBird企业ID';
```

**注意事项**：
- 如果企业没有entid，企业名称显示为普通文本，不可点击
- 需要手动或通过导入功能录入entid数据
- URL编码确保中文企业名称在URL中正确传输

***

### 15.1 2026-05-05 开发日志

#### 15.1.1 环境搭建

**后端环境配置**
- 技术栈: FastAPI + SQLAlchemy + MySQL
- 依赖安装: 使用`pip install -r requirements.txt`完成安装
- 数据库: MySQL 8.0，数据库名`crm_system`，用户`root`，密码`123456`
- 数据库初始化: 执行`python init_db.py`成功创建17张数据表
- 服务启动: `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload`
- 服务地址: http://localhost:8000
- API文档: http://localhost:8000/docs

**前端环境配置**
- 技术栈: Vue3 + Element Plus + Vite
- 依赖安装: 使用`npm install`完成安装
- 服务启动: `npm run dev`
- 服务地址: http://localhost:3001

#### 15.1.2 已完成功能模块

| 模块         | 后端API                          | 前端页面                    | 状态   |
| ---------- | ------------------------------ | ----------------------- | ---- |
| 客户管理       | `/api/customer/*`              | `/customer`             | ✅ 已完成 |
| 公海客户       | `/api/sea-customer/*`          | `/sea`                  | ✅ 已完成 |
| 线索管理       | `/api/lead/*`                  | `/lead`                 | ✅ 已完成 |
| 商机管理       | `/api/opportunity/*`           | `/opportunity`          | ✅ 已完成 |
| 报价管理       | `/api/quotation/*`             | 待开发                     | ✅ API完成 |
| 合同管理       | `/api/contract/*`              | `/contract`             | ✅ 已完成 |
| 交付管理       | `/api/delivery/*`              | `/delivery`             | ✅ 已完成 |
| 客户回访       | `/api/follow-up/*`             | `/follow-up`            | ✅ 已完成 |
| 续费管理       | `/api/renewal/*`               | `/renewal`              | ✅ 已完成 |
| 业绩统计       | `/api/performance/*`           | `/performance`          | ✅ 已完成 |
| 成本利润分析     | `/api/cost-profit/*`           | `/cost-profit`          | ✅ 已完成 |
| 日程提醒       | `/api/reminder/*`              | `/reminder`             | ✅ 已完成 |
| 产品管理       | `/api/product/*`               | 待开发                     | ✅ API完成 |
| 跟进记录       | `/api/follow-record/*`         | 待开发                     | ✅ API完成 |
| 地图定位       | `/api/map/*`                   | 待开发                     | ✅ API完成 |
| Excel导入导出  | `/api/excel/*`                 | 待开发                     | ✅ API完成 |
| 业务流自动化    | `/api/workflow/*`              | 待开发                     | ✅ API完成 |
| Android移动端API | `/api/mobile/*`                | -                       | ✅ 已完成 |

#### 15.1.3 数据库表清单

| 表名                 | 说明      | 状态   |
| ------------------ | ------- | ---- |
| customer           | 客户表     | ✅ 已创建 |
| user               | 用户表     | ✅ 已创建 |
| sea_customer       | 公海客户表   | ✅ 已创建 |
| lead               | 线索表     | ✅ 已创建 |
| opportunity        | 商机表     | ✅ 已创建 |
| product            | 产品表     | ✅ 已创建 |
| quotation          | 报价表     | ✅ 已创建 |
| quotation_item     | 报价明细表   | ✅ 已创建 |
| contract           | 合同表     | ✅ 已创建 |
| delivery           | 交付表     | ✅ 已创建 |
| delivery_item      | 交付明细表   | ✅ 已创建 |
| follow_up          | 回访表     | ✅ 已创建 |
| renewal            | 续费表     | ✅ 已创建 |
| reminder           | 日程提醒表   | ✅ 已创建 |
| performance        | 业绩表     | ✅ 已创建 |
| cost_profit        | 成本利润表   | ✅ 已创建 |

#### 15.1.4 默认账号

- 用户名: admin
- 密码: admin123
- 角色: 超级管理员

#### 15.1.5 问题与解决

| 问题                  | 解决方案                | 状态   |
| ------------------- | ------------------- | ---- |
| pandas编译错误            | 更新requirements使用预编译版本  | ✅ 已解决 |
| pydantic-core编译失败     | 更新版本号使用预编译wheel包       | ✅ 已解决 |
| SQLite不兼容BigInteger    | 改用Integer类型           | ✅ 已解决 |
| 密码中@符号导致MySQL连接失败     | 改用.env配置变量            | ✅ 已解决 |
| bcrypt版本兼容性问题          | 使用原生bcrypt模块替代passlib | ✅ 已解决 |

#### 15.1.6 自动单据与日程提醒功能

**业务流自动单据生成:**
- 线索转化为客户: 线索状态更新为"已转化",自动创建客户记录
- 商机成交: 自动创建合同,生成日程提醒
- 合同签订: 自动创建交付记录,生成回款计划
- 交付完成: 自动生成回访计划
- 合同到期前30天: 自动生成续费提醒

**日程提醒自动生成规则:**
- 合同到期提醒: 到期前30天、15天、7天、1天
- 回访提醒: 根据回访计划自动生成
- 续费提醒: 到期前60天、30天、15天、7天
- 商机跟进提醒: 根据预计成交日期生成
- 交付提醒: 根据交付日期生成

#### 15.1.7 Android移动端API

**已实现的移动端专属API:**
- `/api/mobile/login` - 移动端登录
- `/api/mobile/dashboard` - 首页数据统计
- `/api/mobile/my-customers` - 我的客户列表
- `/api/mobile/today-reminders` - 今日提醒
- `/api/mobile/follow-up-calendar` - 回访日历
- `/api/mobile/my-opportunities` - 我的商机
- `/api/mobile/update-reminder-status/{id}` - 更新提醒状态

#### 15.1.8 技术亮点

1. **FastAPI异步架构**: 高性能异步IO,支持高并发
2. **SQLAlchemy ORM**: 优雅的数据库操作,类型安全
3. **Pydantic数据验证**: 请求参数自动验证,错误提示友好
4. **JWT认证**: 无状态认证,支持移动端
5. **Vue3组合式API**: 响应式编程,组件复用
6. **Element Plus组件库**: 企业级UI组件,开箱即用
7. **RESTful API设计**: 规范统一,易于扩展
8. **CORS跨域支持**: 前后端分离开发
9. **多租户数据隔离**: 销售只能看到自己的数据
10. **自动单据生成**: 业务流自动化,减少人工操作

### 15.2 2026-05-05 第二轮开发日志

#### 15.2.1 新增模块开发

本次开发完成了以下高优先级和中优先级模块:

**1. 报价管理模块** ✅
- 后端API: `/api/quotation/*`
- 功能: 报价单CRUD、报价明细管理、报价状态流转(草稿/已发送/已接受/已拒绝/已过期)
- 自动功能: 报价接受后自动创建合同、交付记录、回访计划
- 明细管理: 支持产品明细、数量、单价、小计计算
- 统计功能: 报价统计数据(总数/草稿/已发送/已接受/已拒绝/已过期)

**2. 产品信息管理** ✅
- 后端API: `/api/product/*`
- 功能: 产品CRUD、产品分类、价格管理、库存管理
- 字段: 产品编码、名称、分类、规格、成本价、销售价、库存数量、状态

**3. 自动单据生成与业务流自动化** ✅
- 后端API: `/api/workflow/*`
- 服务层: `app/services/workflow_service.py`
- 自动化流程:
  - 线索转化: 自动创建客户和商机
  - 报价接受: 自动创建合同
  - 合同签订: 自动创建交付记录和回访计划
  - 合同到期: 自动创建续费提醒
  - 日程提醒: 合同到期前30/15/7/1天自动创建提醒

**4. 日程提醒自动生成系统** ✅
- 提醒类型: 合同到期、回访、交付、续费、商机跟进
- 自动规则:
  - 合同到期提醒: 30天、15天、7天、1天
  - 续费提醒: 60天前
  - 回访提醒: 根据回访计划
  - 交付提醒: 根据交付日期
- 定时任务: 每日自动检查并发送提醒

**5. Excel导入导出功能** ✅
- 后端API: `/api/excel/*`
- 导入功能: 支持爱企查模板导入客户数据
  - 自动识别: 企业名称、统一社会信用代码、法定代表人、电话、行业、省份、城市
  - 门店信息: 门店名称、是否连锁
  - 数据验证: 自动检测重复统一社会信用代码
- 导出功能: 导出客户数据为Excel格式

**6. 地图定位功能** ✅
- 后端API: `/api/map/*`
- 功能:
  - 客户地图位置数据获取
  - 附近客户查询(支持半径筛选)
  - 拜访路线规划
- 技术: 支持集成高德/百度地图API(需配置API Key)

**7. 数据权限细化** ✅
- 角色权限: admin(全部)/sales_manager(团队)/sales(个人)
- 数据隔离: 销售只能看到自己负责的客户/线索/商机/合同
- 经理权限: 可查看团队成员数据
- 管理员权限: 查看所有数据

**8. 客户跟进记录功能** ✅
- 后端API: `/api/follow-record/*`
- 功能: 跟进记录CRUD、跟进类型、下次跟进时间
- 自动更新: 创建跟进记录时自动更新客户最后跟进时间
- 提醒功能: 支持下次跟进提醒

#### 15.2.2 API路由注册

所有新模块已注册到`app/main.py`:
```python
app.include_router(quotation.router)
app.include_router(product.router)
app.include_router(workflow.router)
app.include_router(follow_record.router)
app.include_router(map_location.router)
app.include_router(excel_import.router)
```

#### 15.2.3 服务层架构

新增服务层模块:
- `app/services/workflow_service.py` - 业务流自动化服务
  - 线索转化服务
  - 合同自动生成服务
  - 交付记录自动生成服务
  - 回访计划自动生成服务
  - 续费提醒自动生成服务
  - 合同到期提醒服务

#### 15.2.4 当前系统状态

**服务运行状态:**
- 后端服务: http://localhost:8000 ✅
- 前端服务: http://localhost:3001 ✅
- API文档: http://localhost:8000/docs ✅

**数据库状态:**
- 17张表全部创建完成 ✅
- 默认管理员账号: admin/admin123 ✅

**开发进度:**
- 总体进度: 约80% ✅
- 核心业务流: 90% ✅
- 基础功能: 100% ✅
- 高级功能: 60% (待完善)

### 15.3 2026-05-07 修复日志

#### 15.3.1 修复的Bug列表

| 序号 | 问题描述 | 修复方案 | 涉及文件 | 状态 |
|------|---------|---------|---------|------|
| 1 | backup.js删除备份路径缺少`/delete/`段 | 路径改为`/backup/delete/${filename}` | crm-frontend/src/api/backup.js | ✅ |
| 2 | backup.js恢复备份参数名`filename`与后端`backup_file`不一致 | 参数名改为`backup_file` | crm-frontend/src/api/backup.js | ✅ |
| 3 | CustomerMap.vue使用`/customer`而非地图API | 改用`getCustomerLocations`地图API | crm-frontend/src/views/map/CustomerMap.vue | ✅ |
| 4 | CustomerMap.vue字段名`company_name`与地图API返回的`name`不匹配 | 兼容两种字段名 | crm-frontend/src/views/map/CustomerMap.vue | ✅ |
| 5 | QuotationList.vue调用`/quotation`导致FastAPI路由冲突 | 改为`/quotation/list` | crm-frontend/src/views/quotation/QuotationList.vue | ✅ |
| 6 | QuotationList.vue下拉数据调用`/customer`、`/opportunity`、`/product`缺少`/list` | 全部改为带`/list`后缀 | crm-frontend/src/views/quotation/QuotationList.vue | ✅ |
| 7 | ProductList.vue调用`/product`缺少`/list` | 改为`/product/list` | crm-frontend/src/views/product/ProductList.vue | ✅ |
| 8 | quotation.js API封装调用`/quotation`缺少`/list` | 改为`/quotation/list` | crm-frontend/src/api/quotation.js | ✅ |
| 9 | product.js API封装调用`/product`缺少`/list` | 改为`/product/list` | crm-frontend/src/api/product.js | ✅ |

#### 15.3.2 FastAPI路由匹配问题说明

**问题根因**: FastAPI中当同时存在 `GET /` 和 `GET /{id}` 路由时，访问不带尾部斜杠的路径（如`/api/quotation`）会被FastAPI匹配到`/{id}`路由，将空字符串作为路径参数，导致认证失败返回401。

**解决方案**: 前端所有列表查询统一使用`/list`后缀路径（如`/api/quotation/list`），避免路由冲突。

#### 15.3.3 端到端测试结果

| 模块 | 测试结果 | 备注 |
|------|---------|------|
| 登录认证 | ✅ 通过 | Token正常生成和验证 |
| 我的客户 | ✅ 通过 | 9条客户数据正常显示 |
| 公海客户 | ✅ 通过 | 4条公海客户数据正常 |
| 线索管理 | ✅ 通过 | 空列表正常显示 |
| 商机管理 | ✅ 通过 | 1条商机数据正常 |
| 合同管理 | ✅ 通过 | 空列表正常显示 |
| 报价管理 | ✅ 通过 | 修复后正常显示 |
| 产品信息 | ✅ 通过 | 修复后正常显示 |
| 交付管理 | ✅ 通过 | 空列表正常显示 |
| 客户回访 | ✅ 通过 | 空列表正常显示 |
| 续费管理 | ✅ 通过 | 空列表正常显示 |
| 业绩统计 | ✅ 通过 | 统计卡片正常显示 |
| 成本利润 | ✅ 通过 | 统计卡片正常显示 |
| 报表分析 | ✅ 通过 | ECharts图表正常渲染 |
| 审批流程 | ✅ 通过 | 我的申请/待我审批正常 |
| 系统集成 | ✅ 通过 | 短信/邮件/微信发送正常 |
| 企业微信 | ✅ 通过 | OAuth/消息推送/部门管理正常 |
| Excel导入导出 | ✅ 通过 | 模板说明和上传组件正常 |
| 数据备份恢复 | ✅ 通过 | 备份列表和设置正常 |
| 系统日志 | ✅ 通过 | 290+条日志记录正常显示 |
| 客户地图 | ✅ 通过 | 修复后客户分布统计正常 |

#### 15.3.4 当前系统状态

**服务运行状态:**
- 后端服务: http://localhost:8000 ✅
- 前端服务: http://localhost:3000 ✅
- API文档: http://localhost:8000/docs ✅

**开发进度:**
- 总体进度: 95% ✅
- 核心业务流: 100% ✅
- 基础功能: 100% ✅
- 高级功能: 85% ✅

***

## 十五、开发实施日志

### 15.1 2026-05-05 开发日志

#### 15.1.1 环境搭建

**后端环境配置**

- 技术栈: FastAPI + SQLAlchemy + MySQL
- 依赖安装: 使用`pip install -r requirements.txt`完成安装
- 数据库: MySQL 8.0，数据库名`crm_system`，用户`root`，密码`123456`
- 数据库初始化: 执行`python init_db.py`成功创建17张数据表
- 服务启动: `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload`
- 服务地址: <http://localhost:8000>
- API文档: <http://localhost:8000/docs>

**前端环境配置**

- 技术栈: Vue3 + Element Plus + Vite
- 依赖安装: 使用`npm install`完成安装
- 服务启动: `npm run dev`
- 服务地址: <http://localhost:5173>

#### 15.1.2 已完成功能模块

| 模块            | 后端API                 | 前端页面           | 状态    |
| ------------- | --------------------- | -------------- | ----- |
| 客户管理          | `/api/customer/*`     | `/customer`    | ✅ 已完成 |
| 公海客户          | `/api/sea-customer/*` | `/sea`         | ✅ 已完成 |
| 线索管理          | `/api/lead/*`         | `/lead`        | ✅ 已完成 |
| 商机管理          | `/api/opportunity/*`  | `/opportunity` | ✅ 已完成 |
| 合同管理          | `/api/contract/*`     | `/contract`    | ✅ 已完成 |
| 交付管理          | `/api/delivery/*`     | `/delivery`    | ✅ 已完成 |
| 客户回访          | `/api/follow-up/*`    | `/follow-up`   | ✅ 已完成 |
| 续费管理          | `/api/renewal/*`      | `/renewal`     | ✅ 已完成 |
| 业绩统计          | `/api/performance/*`  | `/performance` | ✅ 已完成 |
| 成本利润分析        | `/api/cost-profit/*`  | `/cost-profit` | ✅ 已完成 |
| 日程提醒          | `/api/reminder/*`     | `/reminder`    | ✅ 已完成 |
| Android移动端API | `/api/mobile/*`       | -              | ✅ 已完成 |

#### 15.1.3 数据库表清单

| 表名              | 说明    | 状态    |
| --------------- | ----- | ----- |
| customer        | 客户表   | ✅ 已创建 |
| user            | 用户表   | ✅ 已创建 |
| sea\_customer   | 公海客户表 | ✅ 已创建 |
| lead            | 线索表   | ✅ 已创建 |
| opportunity     | 商机表   | ✅ 已创建 |
| product         | 产品表   | ✅ 已创建 |
| quotation       | 报价表   | ✅ 已创建 |
| quotation\_item | 报价明细表 | ✅ 已创建 |
| contract        | 合同表   | ✅ 已创建 |
| delivery        | 交付表   | ✅ 已创建 |
| delivery\_item  | 交付明细表 | ✅ 已创建 |
| follow\_up      | 回访表   | ✅ 已创建 |
| renewal         | 续费表   | ✅ 已创建 |
| reminder        | 日程提醒表 | ✅ 已创建 |
| performance     | 业绩表   | ✅ 已创建 |
| cost\_profit    | 成本利润表 | ✅ 已创建 |

#### 15.1.4 默认账号

- 用户名: admin
- 密码: admin123
- 角色: 超级管理员

#### 15.1.5 问题与解决

| 问题                  | 解决方案                  | 状态    |
| ------------------- | --------------------- | ----- |
| pandas编译错误          | 更新requirements使用预编译版本 | ✅ 已解决 |
| pydantic-core编译失败   | 更新版本号使用预编译wheel包      | ✅ 已解决 |
| SQLite不兼容BigInteger | 改用Integer类型           | ✅ 已解决 |
| 密码中@符号导致MySQL连接失败   | 改用.env配置变量            | ✅ 已解决 |
| bcrypt版本兼容性问题       | 使用原生bcrypt模块替代passlib | ✅ 已解决 |

#### 15.1.6 自动单据与日程提醒功能

**业务流自动单据生成:**

- 线索转化为客户: 线索状态更新为"已转化",自动创建客户记录
- 商机成交: 自动创建合同,生成日程提醒
- 合同签订: 自动创建交付记录,生成回款计划
- 交付完成: 自动生成回访计划
- 合同到期前30天: 自动生成续费提醒

**日程提醒自动生成规则:**

- 合同到期提醒: 到期前30天、15天、7天、1天
- 回访提醒: 根据回访计划自动生成
- 续费提醒: 到期前60天、30天、15天、7天
- 商机跟进提醒: 根据预计成交日期生成
- 交付提醒: 根据交付日期生成

#### 15.1.7 Android移动端API

**已实现的移动端专属API:**

- `/api/mobile/login` - 移动端登录
- `/api/mobile/dashboard` - 首页数据统计
- `/api/mobile/my-customers` - 我的客户列表
- `/api/mobile/today-reminders` - 今日提醒
- `/api/mobile/follow-up-calendar` - 回访日历
- `/api/mobile/my-opportunities` - 我的商机
- `/api/mobile/update-reminder-status/{id}` - 更新提醒状态

#### 15.1.8 技术亮点

1. **FastAPI异步架构**: 高性能异步IO,支持高并发
2. **SQLAlchemy ORM**: 优雅的数据库操作,类型安全
3. **Pydantic数据验证**: 请求参数自动验证,错误提示友好
4. **JWT认证**: 无状态认证,支持移动端
5. **Vue3组合式API**: 响应式编程,组件复用
6. **Element Plus组件库**: 企业级UI组件,开箱即用
7. **RESTful API设计**: 规范统一,易于扩展
8. **CORS跨域支持**: 前后端分离开发
9. **多租户数据隔离**: 销售只能看到自己的数据
10. **自动单据生成**: 业务流自动化,减少人工操作

