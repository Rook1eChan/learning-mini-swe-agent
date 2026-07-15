class InterruptAgentFlow(Exception):
    """中断agent循环的基类异常。messages会被追加到对话历史作为退出信号"""

    def __init__(self, *messages: dict):
        # “*”表示收集多个位置参数，打包成元组
        self.messages = messages
        super().__init__()


class Submitted(InterruptAgentFlow):
    """任务正常完成：环境检测到 COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT 时抛出"""

class CostExceeded(InterruptAgentFlow):
    pass

class StepExceeded(InterruptAgentFlow):
    pass

class UserInterruption(InterruptAgentFlow):
    """用户中断（如 Ctrl+C 或用户拒绝命令）"""