import re
import json
import time
import platform
import yaml
from pathlib import Path
from typing import Literal, List, Dict
from rich.console import Console
from rich.rule import Rule
from rich.panel import Panel
from rich.box import ROUNDED
from prompt_toolkit import prompt as get_input
from pydantic import BaseModel
from jinja2 import Environment, StrictUndefined
from exceptions import InterruptAgentFlow, Submitted, UserInterruption, FormatError

console = Console()

def render_template(template: str, template_vars: dict) -> str:
    env = Environment(undefined=StrictUndefined)
    env.policies["json.dumps_kwargs"] = {"ensure_ascii": False}
    return env.from_string(template).render(**template_vars)


class InteractiveAgentConfig(BaseModel):
    system_template: str
    instance_template: str
    observation_template: str
    format_error_template: str
    save_path: str | None = None
    mode: Literal["yolo", "confirm"] = "confirm"
    whitelist: list[str] = []
    only_one_task: bool = False
    

def load_config(path: str) -> InteractiveAgentConfig:
    """从yaml加载参数"""
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return InteractiveAgentConfig(**data["agent"])


class InteractiveAgent:
    _MODE_COMMANDS_MAPPING = {"/c": "confirm", "/y": "yolo"}
    
    def __init__(self, model, env):
        self.config = load_config("config.yaml")
        self.messages: List[dict] = []
        self.model = model
        self.env = env
        self.model_cost = {"input_tokens": 0, "cached_tokens": 0, "reasoning_tokens": 0, "output_tokens": 0}
        self.model_calls = 0

    
    def add_messages(self, *messages: dict) -> list[dict]:
        """接受可变长度参数，更新messages列表，同时打印信息到console"""
        self.messages.extend(messages)
        for msg in messages:
            role, content = msg.get("role"), msg.get("content")
            if role == "assistant":
                console.print(f"\n[red][bold]AGENT[/bold]\n", end="", highlight=False)
            else:
                console.print(f"\n[bold green]{role.capitalize()}[/bold green]\n", end="", highlight=False)
            console.print(content, highlight=False, markup=False)
        return list(messages)


    def run(self, task: str = ""):
        console.print("\n[bold cyan]CODING AGENT[/bold cyan]\n")

        if not task:
            task = self.ask_user("[bold yellow]Enter task:\n>[/bold yellow] ").strip()

        self.messages = [
            {"role": "system", "content": self.config.system_template},
            {"role": "user", "content": render_template(self.config.instance_template, {"task": task, **platform.uname()._asdict()})}
        ]

        while True:
            try:
                self.step()
            except InterruptAgentFlow as e:
                if isinstance(e, Submitted):
                    if self.config.only_one_task:
                        self.add_messages(*e.messages)
                        break
                    else:
                        text = (
                            "[bold yellow]Task finished.[/bold yellow]\n"
                            "[bold yellow]>[/bold yellow] "
                        )
                        user_input = self.ask_user(text).strip()
                        self.add_messages({"role": "user", "content": f"该任务已成功结束。下一个任务：{user_input}"})
                else:
                    self.add_messages(*e.messages)
            finally:
                self.save()

    def step(self):
        try:
            self.execute_actions(self.query())
        # 接受用户打断
        except KeyboardInterrupt:
            response = self.ask_user("\n[bold yellow]Interrupted.[/bold yellow] "
                "\n[bold yellow]>[/bold yellow]")
            self.add_messages({"role": "user", "content": response})
        console.print(Rule())
    
    def query(self) -> list[dict]:
        response = self.model.chat(self.messages)
        tool_calls = response["tool_calls"]
        cost = response.get("cost")
        if cost:
            for k in self.model_cost:
                self.model_cost[k] += cost.get(k, 0)
        self.model_calls += 1

        message = {
            "role": "assistant",
            "content": response["message"],
            "tool_calls": tool_calls,
            "extra": {"cost": cost},
        }
        self.add_messages(message)

        # 对message做异常检验，并得到actions
        signal = None
        error = None
        actions = []

        if response["finish_reason"] == "length":
            signal = "length"
        elif not tool_calls:
            signal = "no_tool_call"
        else:
            for tc in tool_calls:
                # 1. 校验工具名，只有bash一种工具
                func_name = tc["function"]["name"]
                if func_name != "bash":
                    error = f"Unsupported tool: {func_name}."
                    break
                
                # 2. 解析参数JSON
                try:
                    args = json.loads(tc["function"]["arguments"])
                except json.JSONDecodeError:
                    error = f"Invalid JSON in arguments: {tc['function']['arguments']}"
                    break
                
                # 3. 校验command字段存在
                if "command" not in args:
                    error = "Missing 'command' in tool call arguments."
                    break
                
                # 校验全部通过，加入结果列表
                actions.append({
                    "tool_call_id": tc["id"],
                    "command": args["command"]
                })
        
        # 存在异常信号则抛错
        if signal or error:
            raise FormatError({
                "role": "user",
                "content": render_template(
                    self.config.format_error_template,
                    {"signal": signal, "error": error}
                )
            })
        
        return actions

    def execute_actions(self, actions: list[dict]):
        if not actions:
            return
        commands = [action["command"] for action in actions]
        outputs = []
        try:
            for cmd in commands:
                console.print(f"[bold blue]$ {cmd}[/bold blue]")

            if self.config.mode != "yolo" and not (
                self.config.whitelist and all(any(re.match(r, c) for r in self.config.whitelist) for c in commands)
            ):
                confirm_text = (
                    f"[bold yellow]Execute {len(commands)} action(s)? [bold yellow][bold green]Enter[/] to confirm, [/bold yellow]"
                    "[bold yellow][blue bold]type comment[/] to reject and give advice[/bold yellow]\n"
                    "[bold yellow]>[/bold yellow] "
                )
                match user_input := self.ask_user(confirm_text).strip():
                    case "":
                        pass
                    case _:
                        raise UserInterruption({"role": "user", "content": user_input})

            for action in actions:
                outputs.append(self.env.execute(action))
        finally:
            self.add_messages(*self.format_observation(actions, outputs))


    def ask_user(self, text) -> str:
        """输出text询问用户，接受回复。如果是斜杠指令，更改模式后继续提问"""
        console.print(text, end="")
        user_input = get_input()
        if user_input in self._MODE_COMMANDS_MAPPING:
            if self.config.mode == self._MODE_COMMANDS_MAPPING[user_input]:
                console.print(f"[bold red]Already in {self.config.mode} mode.[/bold red]")
            else:
                self.config.mode = self._MODE_COMMANDS_MAPPING[user_input]
                console.print(f"Switched to [bold green]{self.config.mode}[/bold green] mode.")
            return self.ask_user("[bold yellow]>[bold yellow]")
        return user_input

    def format_observation(self, actions, outputs) -> list[dict]:
        not_executed = {"output": "", "return_code": -1, "exception_info": "action was not executed"}
        padded_outputs = outputs + [not_executed] * (len(actions) - len(outputs))
        results = []

        for action, output in zip(actions, padded_outputs):
            content = render_template(self.config.observation_template, {"output": output})
            result = {
                "role": "tool",
                "tool_call_id": action["tool_call_id"],
                "content": content,
                "extra": {
                    "raw_output": output.get("output", ""),
                    "timestamp": time.time(),
                    **output,
                },
            }
            results.append(result)
        return results

    def save(self, filename="result.json"):
        if self.config.save_path is None:
            return
        save_dir = Path(self.config.save_path)
        save_dir.mkdir(parents=True, exist_ok=True)

        last_msg = self.messages[-1] if self.messages else {}
        if last_msg.get("role") == "exit":
            extra = last_msg.get("extra", {})
            exit_status = extra.get("exit_status")
            submission = extra.get("submission")
        else:
            exit_status = None
            submission = None

        data = {
            "messages": self.messages,
            "model_cost": self.model_cost,
            "model_calls": self.model_calls,
            "exit_status": exit_status,
            "submission": submission,
            "config": {
                "agent": self.config.model_dump(),
                "model": self.model.config.model_dump(),
                "environment": self.env.config.model_dump(),
            },
        }

        with open(save_dir / filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)











        
    