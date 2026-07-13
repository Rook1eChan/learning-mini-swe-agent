import os
import re
import json
import time
import platform
from pydantic import BaseModel
import yaml
from jinja2 import Environment, StrictUndefined
from pathlib import Path
from typing import List, Dict
from dotenv import load_dotenv
from rich.console import Console
from exceptions import InterruptAgentFlow

load_dotenv()
console = Console()


class AgentConfig(BaseModel):
    # 使用pydantic的BaseModel构建参数类
    # 类内预先设置参数名和类型，解包自动匹配参数并进行类型校验
    system_template: str
    instance_template: str
    observation_template: str
    save_path: str | None = None


def load_config(path: str) -> AgentConfig:
    # Path(文件路径: str).read_text(encoding="utf-8") -> str，一种把文件读取为字符串的方法
    # yaml.safe_load(str | file)，将字符串或文件加载为字典
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    
    # 使用pydantic，将yaml类解包，把yaml字典自动转化为类，便于操作
    return AgentConfig(**data["agent"])

def render_template(template: str, template_vars: dict):
    env = Environment(undefined=StrictUndefined)
    env.policies["json.dumps_kwargs"] = {"ensure_ascii": False}
    return env.from_string(template).render(**template_vars)



class DefaultAgent:
    """无交互agent"""
    def __init__(self, model, env):
        self.config = load_config("config.yaml")
        self.messages: List[dict] = []
        self.model = model
        self.env = env

    def add_messages(self, *messages: dict) -> list[dict]:
        """将一个或多个消息加入messages列表"""
        # "*"表示收集多个位置参数。函数形参，调用时的传参前面要加星号。
        # extend是将可迭代对象里面的东西依次加入list，append是将对象整体插入
        self.messages.extend(messages)
        for msg in messages:
            role, content = msg.get("role"), msg.get("content")
            if role == "assistant":
                console.print(f"\n[red][bold]AGENT[/bold]\n", end="", highlight=False)
            else:
                console.print(f"\n[bold green]{role.capitalize()}[/bold green]\n", end="", highlight=False)
            console.print(content, highlight=False, markup=False)
        
    def run(self, task: str = ""):
        """主循环，反复调用step()直到exit。DefaultAgent只能执行一个任务，结束就整个程序结束"""
        self.messages = [
            {"role": "system", "content": self.config.system_template},
            {"role": "user", "content": render_template(self.config.instance_template, {"task": task, **platform.uname()._asdict()})}
        ]

        # 主循环
        while True:
            try:
                self.step()
            except InterruptAgentFlow as e:
                self.add_messages(*e.messages)

            # 保存轨迹
            finally:
                self.save()
            # 判断退出
            if self.messages[-1].get("role") == "exit":
                break

        return self.messages[-1].get("extra", {})  # {"exit_status": ..., "submission": ...}
                
    def step(self):
        """每一步，先问大模型，再行动"""
        return self.execute_actions(self.query())
    
    def query(self) -> list[str]:
        response = self.model.chat(self.messages)
        tool_calls = response["tool_calls"]
        # assistant message必须要有三个字段
        message = {
            "role": "assistant",
            "content": response["message"],
            "tool_calls": tool_calls
        }
        self.add_messages(message)
        
        # 从tool_calls里解析出一个或多个call组装成action_message
        actions = []
        if tool_calls is not None:
            for tc in tool_calls:
                args = json.loads(tc["function"]["arguments"])
                actions.append(
                    {
                        "tool_call_id": tc["id"],
                        "command": args["command"]
                    }
                )
        return actions

    def execute_actions(self, actions: list[dict]):
        """调用environment执行命令，返回observation"""
        outputs = [self.env.execute(action) for action in actions]
        self.add_messages(*self.format_observation(actions, outputs))
    
    def format_observation(self, actions, outputs):
        not_executed = {"output": "", "return_code": -1,  "exception_info": "action was not executed"}
        # 可能中途submit导致有命令未执行
        padded_outputs = outputs + [not_executed] * (len(actions) - len(outputs))
        results = []

        for action, output in zip(actions, padded_outputs):
            content = render_template(self.config.observation_template, {"output": output})
            result = {
                "role": "tool",
                "tool_call_id": action["tool_call_id"],
                "content": content,
                "extra": {
                    "raw_output": output.get("output", ""),  # 原始输出，用于保存轨迹
                    "timestamp": time.time(),
                    **output,
                },
            }
            results.append(result)
        return results

    def save(self, filename="traj.json"):
        if self.config.save_path is None:
            return
        save_dir = Path(self.config.save_path)
        save_dir.mkdir(parents=True, exist_ok=True)
        with open(save_dir / filename, "w", encoding="utf-8") as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=2)





if __name__ == "__main__":
    pass
