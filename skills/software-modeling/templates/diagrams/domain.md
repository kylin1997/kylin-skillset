# 领域对象与关系：模板与示例

适用：理解业务概念、所有权与生命周期。只画解释业务的概念，不把 HTTP DTO、存储表或工具类自动当领域对象。示例是虚构的 S1 任务登记系统。

模板：先列关键对象的业务含义、身份、关联和跨对象不变量；只写当前证据支持的关系和基数。把领域对象映射到 Agent 索引的 ID，**领域边界不等于数据库事务边界**，只有证据确认才画出后者。

```mermaid
classDiagram
    class Member
    class Task {
        taskId
        status
    }
    class ExecutionAttempt {
        attemptId
        result
    }
    Member "1" --> "0..*" Task : registers
    Task "1" --> "0..*" ExecutionAttempt : has
```

示例说明：Task 可先登记、尚未执行；只有认领后才创建执行记录。取消只允许发生在待执行状态。此图解释业务关系，不指定表名、外键或微服务数量。[ER 模板](er.md) 才讨论数据记录。复杂领域按边界分图，完整不变量和源码证据留在 Agent 入口。
