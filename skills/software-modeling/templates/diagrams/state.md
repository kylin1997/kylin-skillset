# 状态：生命周期图

适用：理解核心对象允许怎样变化、什么条件才允许下一步以及终止后还能不能改变。围绕一个对象画状态和可追溯触发；不要把业务步骤、HTTP 错误和对象状态混成一个模型。

### 虚构 S1 · Task 生命周期

```mermaid
stateDiagram-v2
    [*] --> Pending : 登记成功
    Pending --> Running : 原子认领成功
    Pending --> Cancelled : 取消成功
    Running --> Completed : 执行成功
    Running --> Failed : 执行失败
    Cancelled --> [*]
    Completed --> [*]
    Failed --> [*]
```

R1：认领和取消互斥，只有待执行才能转为两者之一；需要实际代码的原子更新或等价证据来支持。终态图不说明所有接口返回码；如果有重试、结果未知或人工恢复，单独明确是否是 Task 的真实状态还是 Attempt 的状态，不能凭经验新增。标出谁守住转移以及在哪个测试验证。
