# 时序：主链路与失败分支

适用：理解某个场景的交互顺序、同步/异步交接及关键结果。标题写清谁触发、视图范围和父对象；参与者用职责或运行单元，不把每个函数列成一条生命线。用 alt/opt/loop 只展开足以改变理解的分支；独立链路另画。

### 虚构 S1 · F1：登记任务后由后台认领

```mermaid
sequenceDiagram
    actor U as 成员
    participant API as API
    participant DB as DB
    participant W as Worker
    U->>API: 提交任务
    API->>DB: 写入待执行任务
    alt 写入成功
        DB-->>API: taskId
        API-->>U: 已受理（不是已完成）
    else 写入失败
        DB-->>API: 错误
        API-->>U: 受理失败
    end
    Note over W,DB: 后台独立轮询
    W->>DB: 原子认领待执行任务
    alt 认领成功
        DB-->>W: 返回任务
        W->>W: 执行任务
        W->>DB: 记录最终结果
    else 已被认领或取消
        DB-->>W: 无任务可认领
    end
```

图只说明逻辑交互顺序，不声称固定线程、网络协议、耗时或实际部署。回执丢失、重启等若重要，另画故障专题并关联状态图。证据要能追到入口、写入、异步衔接和返回结果，而不只是同名函数。
