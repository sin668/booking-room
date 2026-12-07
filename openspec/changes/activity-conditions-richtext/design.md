## Context

参见 `proposal.md` 的 Why 与 What Changes。当前实现约束：

- `activities` 表（`br-server/app/models/activity.py`）无任何参与门槛字段；`claim_activity_coupon` 只校验上架、库存、时间与限领。
- 签到数据在 `checkin_records`，`checkin_service._calculate_streak` 已实现"今天已签从今天起算，未签从昨天起算"的连续天数口径；`total_days` 为历史累计天数。
- 学习统计在 `study_record_service`，`get_monthly_summary` 返回 `max_streak_days`（历史最长连续学习天数）与 `total_hours`（累计学习总时长），并复用同一套 `_collect_items` 记录口径。
- 管理端富文本使用 `@vueup/vue-quill@1.2.0`（Quill 1.3.7），当前工具栏未配置颜色项，默认 image handler 插入 base64；后端 `_RichTextSanitizer` 的 URL 白名单不包含 `data:`，保存时图片 `src` 被剥离。
- 统一 OSS 上传接口 `POST /api/v1/admin/upload/` 已支持 `activity-cover`、`common` 等 scope（`UPLOAD_SCOPES`），br-admin 已有 `uploadImage(file, scope)` 客户端。

## Goals / Non-Goals

**Goals**

- 活动条件落库、可配置、可在用户端展示进度并作为领券硬门槛，后端强制校验。
- 富文本图片走 OSS 并以 https URL 落库；工具栏支持字体颜色。
- 存量活动默认"无限制"，行为与现状一致。

**Non-Goals**

- 不支持一个活动配置多个条件组合（AND/OR）或按卡券分别配置门槛。
- 不迁移历史 `content_html` 中已失效的 base64 图片。
- 不新增独立的"活动条件状态"查询接口，进度随活动详情一次性返回。

## Decisions

### 1. 条件字段内联在 `activities` 表（新增 `condition_type` + `condition_value`）

单活动单条件，列存储查询简单、可加约束、迁移可回滚；替代方案（JSON 扩展字段或独立条件表）对本需求过重。

- `condition_type`：`VARCHAR(32)`，非空，`server_default='none'`。
- `condition_value`：`Integer`，可空，`ge=1` 校验。
- Alembic 迁移：add column（含 server_default）与 downgrade drop column。

### 2. 条件评估归一为 `activity_condition_service`

新增 `br-server/app/services/activity_condition_service.py`，暴露：

```python
CONDITION_TYPES = {"none", "consecutive_checkin", "total_checkin", "consecutive_study_days", "total_study_hours"}

async def evaluate_condition(db, activity, user_id) -> ConditionEvaluation | None
# ConditionEvaluation: met: bool, progress: float | int | None
```

- `none` 或 `user_id` 为空时返回 `None`（无门槛/不可评估）。
- 打卡类：直接查询 `checkin_records` 的签到日期集合，复用与签到页一致的连续天数口径；`total_checkin` 取日期集合大小。
- 学习类：在 `study_record_service` 增加轻量公共函数 `get_condition_metrics(db, user_id)`，复用既有 `_collect_items` 口径返回 `(max_streak_days, total_hours)`，避免复制统计逻辑；`consecutive_study_days` 用 `max_streak_days`，`total_study_hours` 用 `total_hours`。
- 详情与领券共用同一评估函数，保证展示与校验一致。

### 3. 活动详情响应：条件放顶层，卡券可领取状态继承条件结果

`ActivityDetailResponse` 增加 `condition_type`、`condition_value`、`condition_progress`、`condition_met`。评估结果未达成时，`_activity_coupon_to_public_response` 的 `is_claimable` 强制为 false（`claim_status` 保持原有库存/时间/限领判定，避免引入新状态值）。未登录用户不评估条件，`condition_*` 进度/达成返回 null，`is_claimable` 保持现状（点击后走登录引导）。

替代方案：新增 `claim_status="condition_not_met"`。需同步修改前端状态映射且影响所有消费方，收益低。

### 4. 领券校验在服务层，条件不满足返回 409

`claim_activity_coupon` 在既有状态校验之后、创建记录之前调用评估函数，未达成抛 `ActivityCouponClaimError("您未完成{条件名称}{数值}{单位}")`，沿用路由既有错误映射（409），并新增集成测试。

### 5. 管理端校验双保险

- Pydantic：`condition_type` 使用 `Literal` 限定枚举；`condition_value: int | None = Field(None, ge=1)`。
- 服务层：create/update 合并最终状态后校验——类型非 `none` 时必须有值；类型为 `none` 时清空数值。违规抛 `ActivityCouponError` → 管理端 422。

### 6. 富文本：沿用 vue-quill，自定义工具栏与图片处理器（不换编辑器）

- 工具栏增加 `[{ color: [] }]`（Quill snow 内置调色板）。
- `@ready` 拿到 Quill 实例后覆盖 image handler：选择文件 → `uploadImage(file, 'activity-cover')` → `insertEmbed(index, 'image', url)`；失败提示且不插入。
- 监听编辑器 paste：剪贴板含图片文件时阻止默认 base64 插入，走同一上传流程后插入 URL。
- 后端 `_RichTextSanitizer` 已允许 `img[src]`（https）与 `span/div/p[style]`，颜色内联样式可直接通过，无需改造清洗器。

替代方案：替换 wangEditor/Tiptap。现有编辑器已满足能力，替换会引入新依赖且需重做封面外全部编辑交互，放弃。

### 7. App 领取交互

`detail.vue` 以 `condition_met === false` 为唯一拦截条件：领取按钮置灰禁用（不发请求），卡券区上方展示提示文案，点击提示按条件类型跳转 `/pages-sub/checkin/index` 或 `/pages-sub/study-record/index`。`condition_met` 为 true/null 时保持现有逻辑。UI 沿用 `prototype/checkin.html`、`prototype/study-record.html` 的卡片与提示风格，与现有详情页样式变量保持一致。

## 关键流程

```mermaid
sequenceDiagram
    participant App as br-app 活动详情
    participant API as br-server activity API
    participant Cond as activity_condition_service
    participant Checkin as checkin_records
    participant Study as study_record_service

    App->>API: GET /api/v1/activities/{id}（登录态）
    API->>API: 读取活动与卡券配置
    alt condition_type != none 且已登录
        API->>Cond: evaluate_condition(activity, user_id)
        Cond->>Checkin: 查询签到日期（打卡类）
        Cond->>Study: get_condition_metrics（学习类）
        Cond-->>API: met / progress
        API->>API: 未达成时将全部卡券 is_claimable=false
    else 未登录或无限制
        API->>API: condition_met=null，按既有规则计算 is_claimable
    end
    API-->>App: 活动详情（含条件字段与卡券状态）

    App->>API: POST /claim（用户点击领取）
    API->>API: 既有校验（上架/时间/库存/限领）
    API->>Cond: evaluate_condition(activity, user_id)
    alt 未达成
        Cond-->>API: met=false
        API-->>App: 409 未达成活动条件
    else 达成
        API->>API: 创建用户卡券并累加已领取数量
        API-->>App: 201 领取成功
    end
```

## Risks / Trade-offs

- [活动详情 GET 引入统计查询，增加响应耗时] → 仅当活动配置了非 `none` 条件且请求已登录时才评估；学习统计复用既有聚合函数，避免全表扫描外的额外口径。
- [学习统计复用 `_collect_items` 会触发既有进行中订单状态同步] → 与学习记录页行为一致且幂等；仅限制在条件评估路径触发。
- [历史富文本中的 base64 图片仍无法显示] → 属存量脏数据，编辑保存时会被清洗；本次不迁移，运营重新上传即可。
- [前端表单与后端校验口径不一致] → 前端必填校验 + 后端 Pydantic/服务双层校验，测试覆盖 422 场景。
- [条件评估性能随签到/学习记录增长] → 单用户日期集合查询有索引（`ix_checkin_records_user_date`），学习聚合沿用现有索引口径。

## Migration Plan

1. 先发布 br-server（含 alembic upgrade）：新列带默认值，旧版管理端不传字段即保持"无限制"，新旧客户端均兼容。
2. 再发布 br-admin（条件配置 + 富文本增强）与 br-app（条件提示与置灰）。
3. 回滚：回退 br-app/br-admin → 回退 br-server 代码 → `alembic downgrade` 删除两列；条件配置丢失但活动与卡券数据不受影响。

## Open Questions

（无）
