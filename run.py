from llm import BailianModel
from environment import LocalEnvironment
from default import DefaultAgent
from interactive import InteractiveAgent

BASH_TOOL = {
    "type": "function",
    "function": {
        "name": "bash",
        "description": "Execute a bash command",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "The bash command to execute"
                }
            },
            "required": ["command"]
        }
    }
}

model = BailianModel(tools=[BASH_TOOL])

env = LocalEnvironment()

# agent = DefaultAgent(model, env)
agent = InteractiveAgent(model, env)

task = "写一个3层汉诺塔示例py文件"

agent.run(task)