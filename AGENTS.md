# 该项目的全局规则

1. 修改此文件需要先询问用户！
2. 修改文件使用edit，不要使用write直接覆盖文件！
3. 不要随便删已有的注释！

#### 文件结构说明

├── update
│       git仓库已经创建完成并关联到github。只需要在根目录cmd输入"./update"即可完成push。
├── .env
│       敏感信息记录在.env中，如API KEY、GITHUB_TOKEN。
│
│       .env包括
│       - LLM_API_KEY
├── .gitignore
│       排除不需要上传的文件。
├── config.yaml
│       包括各种参数及prompt。
├── llm.py
│       实现各种厂商的模型调用类。使用chat方法对话。
├── default.py
│       DefaultAgent: 无交互agent。query(调用LLM)→execute(调用env)→format_observation(组装tool结果)→save(写result.json)循环。
│       累计 model_cost(token消耗) 和 model_calls(调用次数)，exit 时保存结构化结果(messages/cost/calls/config)。
├── environment.py
│       LocalEnvironment: execute() 调用 _run() 执行bash，统一异常转结构化output。
│       _check_finished() 检测 COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT 则 raise Submitted 终止任务。
├── run.py
│       测试入口。加载model、environment，组装到agent里。
├── exceptions.py
│       报错类型。
└── agent.py
        具有交互能力的agent，由default升级而来。/y yolo模式，执行命令不需要用户许可；/c confirm模式，白名单之外的命令需要询问用户。only_one_task参数控制agent在执行完一个任务后是结束还是继续等待用户输入。