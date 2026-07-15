import re
import yaml
from pathlib import Path
from typing import Literal
from rich.console import Console
from rich.rule import Rule
from prompt_toolkit import prompt as get_input
from pydantic import BaseModel
from default import DefaultAgent, DefaultAgentConfig
from exceptions import Submitted, UserInterruption

console = Console()


class InteractiveAgentConfig(DefaultAgentConfig):
    mode: Literal["yolo", "confirm"] = "confirm"
    whitelist: list[str] = []
    
def load_config(path: str) -> InteractiveAgentConfig:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return InteractiveAgentConfig(**data["agent"])


class InteractiveAgent(DefaultAgent):
    _MODE_COMMANDS_MAPPING = {"/c": "confirm", "/y": "yolo"}
    
    def __init__(self, model, env):
        super().__init__(model, env)
        self.config = load_config("config.yaml")

    
    def add_messages(self, *messages: dict) -> list[dict]:
        self.messages.extend(messages)
        for msg in messages:
            role, content = msg.get("role"), msg.get("content")
            if role == "assistant":
                console.print(f"\n[red][bold]AGENT[/bold]\n", end="", highlight=False)
            else:
                console.print(f"\n[bold green]{role.capitalize()}[/bold green]\n", end="", highlight=False)
            console.print(content, highlight=False, markup=False)
        return list(messages)


    def step(self):
        console.print(Rule())
        super().step()

    def _ask_confirmation_or_interrupt(self, commands: list[str]):
        # yolo模式，或者全在白名单里，直接继续
        if self.config.mode == "yolo" or (self.config.whitelist and all(any(re.match(r, c) for r in self.config.whitelist) for c in commands)):
            return
            
        confirm_text = (
            f"[bold yellow]Execute {len(commands)} action(s)?[/] [bold yellow][green bold]Enter[/bold yellow] to confirm, "
            "[bold yellow]type [blue bold]comment[/bold yellow] to reject and give advice[/]"
            "[bold yellow]>[/bold yellow] "
        )
        match user_input := self.ask_user(confirm_text).strip():
            case "":
                # 用户确认执行
                pass
            case _:  
                # 用户拒绝命令，输入了反馈
                raise UserInterruption({"role": "user", "content": user_input})
        
    def execute_actions(self, actions: list[dict]):
        commands = [action["command"] for action in actions]
        outputs = []
        try:
            for cmd in commands:
                console.print(f"[bold blue]$ {cmd}[/bold blue]")
            self._ask_confirmation_or_interrupt(commands)
            for action in actions:
                outputs.append(self.env.execute(action))
            self.add_messages(*self.format_observation(actions, outputs))
        except Submitted as e:
            text = (
                "[bold yellow]Task finished.[/bold yellow] "
                "[bold yellow]>[/bold yellow] "
            )
            user_input = self.ask_user(text).strip()
            self.add_messages({"role": "user", "content": f"该任务已成功结束。下一个任务：{user_input}"})
            

    def ask_user(self, text) -> str:
        console.print(text, end="")
        user_input = get_input()
        if user_input in self._MODE_COMMANDS_MAPPING:
            if self.config.mode == self._MODE_COMMANDS_MAPPING[user_input]:
                return self.ask_user(
                    f"[bold red]Already in {self.config.mode} mode.[/bold red]\n{text}"
                )
            self.config.mode = self._MODE_COMMANDS_MAPPING[user_input]
            console.print(f"Switched to [bold green]{self.config.mode}[/bold green] mode.")
            return user_input
        return user_input











        
    