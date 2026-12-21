# 省上下文的仓库工具

有 Python 3 + Git 时直接执行脚本，不把实现读进模型上下文。下列 `<skill目录>` 指安装后的本 Skill 根目录，`<仓库目录>` 指目标仓库。命令不调用模型、不联网、不写目标仓库。

- 发现：`python3 <skill目录>/scripts/repo_probe.py --repo <仓库目录> --ref HEAD index --scope <子目录> --limit 12`。只返回路径、总数和省略数量。先看已知最小子目录；不熟就先取根目录小样本，不扩成全仓。
- 更新：`python3 <skill目录>/scripts/repo_probe.py --repo <仓库目录> --ref HEAD changes --base <旧commit> --scope <子目录> --limit 24`。输出变更路径，用来定位受影响条目；输出被截断时缩小范围。
- 校验证据：`python3 <skill目录>/scripts/repo_probe.py --repo <仓库目录> --ref <证据commit> check-paths <相对路径> ...`。只检查指定版本是否含这些普通文件，不能证明符号或结论正确。失败不要把证据标为通过。

优先用已有符号定位工具或只读匹配缩小行区间，再读相关上下文；模型负责解释职责、边界、推断和取舍。脚本只看已提交的快照，未提交改动另行识别并标注。环境缺 Git 或 Python 时可用当前工具手动限定路径与输出，不为此安装依赖。维护脚本改动后，从 `scripts/` 执行 `python3 test_repo_probe.py`。
