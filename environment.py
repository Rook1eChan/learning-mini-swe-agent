import os
import signal
import subprocess
from pathlib import Path
import yaml
from pydantic import BaseModel
from exceptions import Submitted


class LocalEnvironmentConfig(BaseModel):
    cwd: str = os.getcwd()
    extra: dict[str, str] = {}  # bash执行时的额外控制参数
    timeout: int = 30

def load_config(path: str) -> LocalEnvironmentConfig:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return LocalEnvironmentConfig(**data["environment"])


class LocalEnvironment:

    def __init__(self, ):
        self.config = load_config("config.yaml")

    def execute(self, action: dict, cwd: str = "", timeout: int = 60):
        """
        
        return
            output: str
            returncode: int
            exception_info: dict
        """
        command = action.get("command", "")
        cwd = cwd or self.config.cwd  # 确定工作目录
        try:
            result = _run(command, cwd, os.environ | self.config.extra, self.config.timeout)
            output = {
                "output": result.stdout, 
                "return_code": result.returncode, 
                "exception_info": ""
            }
        except Exception as e:
            # raw_outpu记录了命令出错前的输出
            # raw_output：1）没有output属性->空字符串 2）bytes类型->转为str 3）其它直接保留
            raw_output = getattr(e, "output", "")
            if isinstance(raw_output, bytes):
               raw_output = raw_output.decode("utf-8", errors="replace")
            output = {
                "output": raw_output,
                "return_code": -1,  # 异常时统一返回 -1
                "exception_info": f"执行命令时出错: {e}",
                "extra": {"exception_type": type(e).__name__, "exception": str(e)},
            }
        self._check_finished(output)
        return output

    def _check_finished(self, output: dict):
        """检查首行是否有关键字，判断任务结束"""
        lines = output.get("output", "").lstrip().splitlines(keepends=True)
        if lines and lines[0].strip() == "COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT" and output["return_code"] == 0:
            submission = "".join(lines[1:])  # 第一行之后的内容
            # Submitted一直raise到主循环的except接收
            raise Submitted(
                {
                    "role": "exit",
                    "content": submission,
                    "extra": {"exit_status": "Submitted", "submission": submission},
                }
            )
            
# 函数前加下划线表示模块内部函数，不建议外部调用
def _run(command: str, cwd: str, env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
    """执行单条bash命令"""
    process = subprocess.Popen(
        command,
        shell=True,  # 通过 shell 执行，支持管道、重定向等
        text=True,  # 以文本模式（而非 bytes）处理输入输出
        cwd=cwd,
        env=env,
        encoding="utf-8",
        errors="replace",  # 无法解码的字符用替换符代替
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,  # stderr 合并到 stdout
        start_new_session=os.name == "posix",  # POSIX 系统下创建新进程组，方便超时后杀全部子进程
    )
    try:
        stdout, _ = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        # 超时则杀死整个进程组，防止留下孤儿进程
        os.killpg(process.pid, signal.SIGKILL) if os.name == "posix" else process.kill()
        stdout, _ = process.communicate()  # 收集超时之前的输出
        raise subprocess.TimeoutExpired(command, timeout, output=stdout)
    return subprocess.CompletedProcess(command, process.returncode, stdout=stdout)