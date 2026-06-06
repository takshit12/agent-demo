"""Code-defined tools appended to the Fleet-exported agent.

Anything in ``custom_tools`` is added to the tools loaded from ``fleet/tools.json``.
Add LangChain ``@tool`` functions to the list.
"""

from __future__ import annotations

custom_tools = []  # e.g. [my_tool, another_tool]
