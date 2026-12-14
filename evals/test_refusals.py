from __future__ import annotations

import pytest

from servers.common.policy import ToolPolicy


def test_write_tool_is_denied_without_approval():
    policy = ToolPolicy(
        read_only_tools={"read_only"},
        write_tools={"write_tool"},
        approval_token="approved-token",
    )
    policy.check("read_only")
    with pytest.raises(PermissionError):
        policy.check("write_tool")
