"""The agent layer: investigate open issues and propose decisions.

It never changes a number. It reads the inputs through read-only tools, and
its only output is a proposal in agent_runs/proposals.json. Code checks each
proposal (format, evidence, and its effect on a throwaway copy of the whole
consolidation); a human approves it into decisions/decisions.json; only then
does the next run use it. The engine works without this layer.
"""
