# ER：数据关系模板与示例

适用：理解数据对象之间的基数、记录归属和持久化约束。图标题区分概念/逻辑/物理；物理 ER 必须核对 schema、迁移或等价存储约束。字段同名不证明外键，Java 类也不自动代表数据库表。

替换示例的实体、基数、关系方向和关键字段。只列用来解释关系、识别记录和约束的字段；完整字段字典另行维护。

### 虚构 S1 · 物理设计提案（并非实际 schema）

```mermaid
erDiagram
    MEMBER ||--o{ TASK : registers
    TASK ||--o{ EXECUTION_ATTEMPT : has
    MEMBER {
        string member_id PK
    }
    TASK {
        string task_id PK
        string member_id FK
        string status
    }
    EXECUTION_ATTEMPT {
        string attempt_id PK
        string task_id FK
        string result
    }
```

一位成员可登记零到多项任务；任务可以没有执行记录。PK/FK 在本图只是提案。比如“同一任务只允许一个运行中执行记录”不能单靠一对多关系证明；在实际设计附加唯一性或事务约束及其证据，在 Agent 索引链接 R1 和相应写入点。不要在未观察到底层存储时虚构物理关系。
