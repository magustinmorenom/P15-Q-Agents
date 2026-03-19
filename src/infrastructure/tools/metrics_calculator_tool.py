"""Metrics calculator tool for project tracking."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class MetricsCalculatorInput(BaseModel):
    metric_type: str = Field(description="Metric: 'velocity', 'burndown', 'throughput', 'quality', 'coverage'")
    sprint_id: str | None = Field(default=None, description="Sprint identifier")
    data: dict = Field(default_factory=dict, description="Input data for calculation")


class MetricsCalculatorTool(BaseTool):
    name: str = "metrics_calculator"
    description: str = "Calculate project metrics: velocity, burndown, throughput, quality scores, coverage."
    args_schema: type[BaseModel] = MetricsCalculatorInput

    def _run(
        self, metric_type: str, sprint_id: str | None = None, data: dict | None = None
    ) -> str:
        data = data or {}

        if metric_type == "velocity":
            completed = data.get("completed_points", 0)
            planned = data.get("planned_points", 0)
            ratio = (completed / planned * 100) if planned else 0
            return f"Sprint {sprint_id}: {completed}/{planned} points ({ratio:.1f}% completion)"

        elif metric_type == "burndown":
            total = data.get("total_points", 0)
            remaining = data.get("remaining_points", 0)
            days_left = data.get("days_left", 0)
            daily_rate = (total - remaining) / max(data.get("days_elapsed", 1), 1)
            return f"Burndown: {remaining}/{total} remaining, {daily_rate:.1f} pts/day, {days_left} days left"

        elif metric_type == "throughput":
            tasks = data.get("tasks_completed", 0)
            hours = data.get("hours", 1)
            return f"Throughput: {tasks} tasks in {hours}h ({tasks/hours:.2f} tasks/h)"

        elif metric_type == "quality":
            bugs = data.get("bugs_found", 0)
            lines = data.get("lines_of_code", 1)
            return f"Quality: {bugs} bugs / {lines} LOC ({bugs/lines*1000:.2f} bugs/KLOC)"

        elif metric_type == "coverage":
            covered = data.get("covered_lines", 0)
            total = data.get("total_lines", 1)
            return f"Coverage: {covered}/{total} ({covered/total*100:.1f}%)"

        return f"Unknown metric: {metric_type}"
