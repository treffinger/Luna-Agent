from shared_models.agent_activity import Action


class ToolActionMapper:
    @staticmethod
    def map(tool_name: str) -> Action:
        if tool_name == "run_command":
            return "terminal"
        if tool_name.startswith("browser_"):
            return "browser"
        return "working"
