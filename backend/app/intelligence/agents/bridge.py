"""Private MCP sessions expose just the fixed operations of one authorized graph stage."""

import asyncio
from datetime import timedelta
from time import monotonic
from mcp.server.fastmcp import FastMCP
from mcp.shared.memory import create_connected_server_and_client_session
from pydantic import Field, JsonValue
from ..protocol import Input, packed, require
from .core import event, scope, charge
from .services import Actions

STAGES = {
    "discovery": ("research", "search_research_papers get_paper_claims"),
    "retrieval": ("research", "retrieve_research_evidence search_knowledge_graph"),
    "comparison": ("comparison", "compare_research_papers identify_research_gaps"),
    "data": (
        "data",
        "search_datasets get_dataset_metadata analyze_dataset_quality detect_data_leakage recommend_preprocessing validate_dataset_compatibility",
    ),
    "methodology": ("methodology", "generate_experiment_plan validate_experiment_plan"),
    "coding": (
        "coding",
        "generate_experiment_code validate_experiment_code request_experiment_approval",
    ),
    "submission": ("execution", "submit_approved_experiment"),
    "observation": ("execution", "get_experiment_status get_execution_logs get_experiment_results"),
    "cancellation": ("execution", "cancel_authorized_experiment"),
    "verification": (
        "critic",
        "compare_published_and_observed_metrics verify_scientific_claim generate_discrepancy_report",
    ),
    "repair": ("coding", "analyze_failure"),
    "optimization": (
        "optimization",
        "create_optimization_plan validate_search_space request_optimization_approval",
    ),
    "trials": ("optimization", "run_approved_optimization_study"),
    "selection": ("optimization", "get_optimization_results"),
    "hypothesis": (
        "hypothesis",
        "retrieve_hypothesis_evidence generate_hypothesis_candidates design_hypothesis_experiment",
    ),
    "evaluation": ("critic", "evaluate_registered_hypothesis"),
    "report": ("supervisor", ""),
}


class Call(Input):
    workflow_id: str = Field(min_length=36, max_length=36)
    workspace_id: int = Field(gt=0)
    operation_id: str = Field(max_length=180)


class Result(Input):
    operation_id: str
    output: dict[str, JsonValue]
    error: str | None = None


def tools(stage):
    return STAGES[stage][1].split()


def authorize(call, w, agent, stage, tool, key):
    require(
        w.id == call.workflow_id
        and w.workspace_id == call.workspace_id
        and agent == STAGES[stage][0]
        and tool in tools(stage)
        and key == call.operation_id,
        "Unauthorized MCP operation",
        403,
    )


class Bridge:
    def __init__(self, app, s, w, route, number, timeout=90):
        self.actions = Actions(app, s, w)
        self.stage = route.stage
        self.agent = route.agent
        self.timeout = timeout
        self.number = number
        self.current = None
        self.error = None
        self.audit = []
        self.server = FastMCP("ReplicAI", log_level="ERROR")
        for name in tools(self.stage):
            self.server.add_tool(self.handler(name), name=name, description=name.replace("_", " "))

    def key(self, name):
        return f"{self.actions.w.id}/{self.number}/{self.stage}/{name}"

    def handler(self, name):
        async def invoke(call: Call) -> Result:
            a = self.actions
            try:
                authorize(call, a.w, self.agent, self.stage, name, self.key(name))
                require(self.current == name and not self.error, "Unexpected tool sequence", 403)
                self.current = None
                start = monotonic()
                value = getattr(a, name)()
                require(monotonic() - start <= self.timeout, "Tool deadline exceeded", 504)
                require(
                    type(value) is dict and value and len(packed(value)) <= 4000000,
                    "Tool output outside limits",
                    413,
                )
                return Result(operation_id=call.operation_id, output=value)
            except Exception as exc:
                self.error = exc
                return Result(operation_id=call.operation_id, output={}, error="Operation rejected")

        return invoke

    async def run(self):
        a = self.actions
        scope(a.s, a.w)
        names = tools(self.stage)
        charge(a.w, tool_calls=len(names))
        require(a.w.stage == self.stage and a.w.status == "running", "Inactive workflow", 409)
        async with create_connected_server_and_client_session(
            self.server, timedelta(seconds=self.timeout + 2)
        ) as client:
            listed = await client.list_tools()
            require({x.name for x in listed.tools} == set(names), "Untrusted tool list", 403)
            for name in names:
                self.current = name
                start = monotonic()
                key = self.key(name)
                self.audit.append((name, key))
                event(a.s, a.w, "tool_requested", name, self.agent, tool=name)
                response = await client.call_tool(
                    name,
                    {
                        "call": dict(
                            workflow_id=a.w.id, workspace_id=a.w.workspace_id, operation_id=key
                        )
                    },
                )
                if self.error or response.isError:
                    break
                result = Result.model_validate(response.structuredContent)
                require(
                    result.operation_id == key and not result.error and not self.current,
                    "Mismatched tool response",
                    409,
                )
                a.output.update(result.output)
                event(
                    a.s,
                    a.w,
                    "tool_completed",
                    name,
                    self.agent,
                    tool=name,
                    operation_key=key,
                    duration_ms=int((monotonic() - start) * 1000),
                )
        if self.error:
            raise self.error
        require(not self.current, "Invalid MCP response", 502)
        return a.output

    def invoke(self):
        return asyncio.run(self.run())
