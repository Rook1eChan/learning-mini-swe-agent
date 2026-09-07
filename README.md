# 参考
本项目参考了 https://minimal-agent.com/

# 文件结构说明

```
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
```

# 代码梳理

从agent py的InteractiveAgent类开始。这个类实现了一个agent。
首先init，
```data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))```
从config yaml加载参数

```InteractiveAgentConfig(**data["agent"])```
InteractiveAgentConfig继承自pydantic的BaseModel，可以更方便的操作类。
`**data["agent"]`表示：yaml解析得到json——去除agent字段下的内容——解包成字典
传入InteractiveAgentConfig自动进行参数赋值

然后初始化其他参数，如message列表、model_calls模型调用次数等

add_messages函数，形参`*messages`表示传入一个可变长度参数，比如若干条消息dict，然后self.messages.extend(messages)全部追加到消息list里


run是agent的核心函数，里面定义了一个`while True`循环，在循环里不断进行用户query、llm answer、toolexecute。直到触发特定条件循环break，进入finally，保存轨迹然后退出。
run的流程：
1. 初始化上下文，即messages列表。一开始只有system prompt和用户的第一条query。
2. 进入循环
3. 进入step，一个step代表一次完整的交互（query+execute_actions），step可以接受ctrl+c中断
4. query就是把messages发给llm，拿到response，然后检测异常+得到actions。
5. execute_actions把action送到env里执行并收集结果

ask_user让用户输入内容，可以是文字或者斜杠指令
























