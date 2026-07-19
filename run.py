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

# task = "写一个打印HELLO WORLD的py文件"
task = ""
agent.run(task)