"""The coding tools that can run the agent and the judge.

Each one has its own file, with the same functions: the rest of the script knows no option of a tool.
"""

from . import claude_code, opencode

TOOLS = {"claude-code": claude_code, "opencode": opencode}
