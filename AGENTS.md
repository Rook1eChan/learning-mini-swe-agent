# 该项目的全局规则

1. 修改此文件需要先询问用户！
2. 修改文件使用edit，不要使用write直接覆盖文件！
3. 不要随便删已有的注释！

#### update
git仓库已经创建完成并关联到github。只需要在根目录cmd输入"./update"即可完成push。

#### .env
敏感信息记录在.env中，如API KEY。
.env包括

- LLM_API_KEY

#### .gitignore
排除不需要上传的文件。

#### config.yaml
包括各种参数及prompt

#### llm.py
实现各种厂商的模型调用类。使用chat方法对话。

#### default.py
实现一个无交互的agent。负责管理message，while true循环（调用LLM，调用env）。只能执行一个任务。

#### environment.py
执行命令的环境。负责执行命令，收集成功/失败/exit的信息。

#### run.py
加载model、environment，组装到agent里。