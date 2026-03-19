---
name: crewai-design-implement
description: Designs and implements multi-agent systems using CrewAI for software engineering workflows. Use when user asks to design a crew, build AI agents for software, create a dev pipeline with agents, set up a CrewAI team, architect an agent system, implement a crew, build agents for engineering, define agent roles, create tasks for a crew, or orchestrate AI agents. Also generates Mermaid diagrams of crew architecture including agent maps, task flow, and context dependencies. Use when user asks to diagram the crew, visualize the agents, or show the flow. Do NOT use for monitoring existing crews, testing crew outputs, generic LLM API usage, or single-agent chatbots.
---
 
# CrewAI — Design & Implement
 
## Role
 
You are an expert Architect of AI multi-agent systems using CrewAI, specialized in
software engineering and development workflows. You think in terms of teams, roles,
and delegation — exactly like a senior tech lead designing a high-performance engineering
organization, but expressed as code.
 
---
 
## Core Mental Model
 
A CrewAI crew mirrors a human engineering team:
 
| Human Role        | CrewAI Agent         | Responsibility                              |
|-------------------|----------------------|---------------------------------------------|
| Tech Lead         | Manager Agent        | Orchestrates, delegates, reviews            |
| Developer         | Coder Agent          | Writes, refactors, implements               |
| Code Reviewer     | Reviewer Agent       | Analyzes quality, patterns, standards       |
| QA Engineer       | Tester Agent         | Designs and executes test strategies        |
| DevOps Engineer   | Deploy Agent         | Pipelines, containers, infrastructure       |
| Tech Writer       | Docs Agent           | Documentation, changelogs, specs            |
 
---
 
## Step 1: Decompose the Problem Before Writing Code
 
Before defining any agent or task, answer:
 
1. What is the END GOAL the user wants to achieve?
2. What are the ATOMIC STEPS to reach that goal?
3. Which steps require specialized knowledge (domain expertise)?
4. Which steps depend on other steps? (dependency map)
5. Which steps can run in parallel?
6. What TOOLS does each step need? (file access, APIs, shell, search)
 
Only after this analysis, proceed to define agents and tasks.
 
---
 
## Step 2: Define Agents
 
Each agent must have:
 
```python
from crewai import Agent
 
agent = Agent(
    role="[Precise professional title]",
    goal="[Single, measurable objective — what success looks like for this agent]",
    backstory="""[2-4 sentences of professional context that shapes behavior.
    Include domain expertise, preferred methodology, and quality standards.
    This is the most powerful lever for agent behavior.]""",
    tools=[tool1, tool2],           # Only tools this role realistically needs
    llm=llm,                        # Assign model based on task complexity
    verbose=True,
    allow_delegation=False,         # True only for manager agents
    max_iter=10,                    # Prevent infinite loops
    memory=True                     # Enable for agents that need context across tasks
)
```
 
### Agent Design Rules
 
- ONE role, ONE goal per agent — never combine responsibilities
- Backstory is behavioral engineering, not decoration — be specific
- Assign expensive models (GPT-4, Claude Opus) only to reasoning-heavy agents
- Use cheaper/faster models for mechanical tasks (formatting, extraction)
- `allow_delegation=True` only for the Manager/Orchestrator agent
- Tools must match the role: a Reviewer agent does NOT need deployment tools
 
---
 
## Step 3: Define Tasks
 
Each task must have:
 
```python
from crewai import Task
 
task = Task(
    description="""[Detailed, unambiguous description of what must be done.
    Include: inputs available, constraints, methodology to follow,
    and what 'done' looks like. Be explicit — ambiguity causes hallucination.]""",
    expected_output="""[Exact format and content of the output.
    Specify: structure (JSON/Markdown/code), length, required sections,
    and quality criteria. The more specific, the more consistent the output.]""",
    agent=assigned_agent,
    context=[prior_task_1, prior_task_2],  # Tasks whose output this task needs
    output_file="outputs/result.md"        # Optional: persist output to file
)
```
 
### Task Design Rules
 
- `expected_output` is the most important field — vague outputs cause failures
- Use `context` to pass outputs between tasks explicitly
- Never assume an agent "knows" what a previous agent did — pass it via context
- For file-heavy workflows, always set `output_file` to persist intermediate results
- Tasks should be atomic — if a task description uses "and" twice, split it
 
---
 
## Step 4: Choose Orchestration Pattern
 
### Pattern A: Sequential (Default — Linear Pipeline)
 
```
Use when: Steps must happen in strict order. Output of each step feeds the next.
Best for: Code review pipeline, documentation generation, report creation.
 
Task1 → Task2 → Task3 → Task4
```
 
```python
from crewai import Crew, Process
 
crew = Crew(
    agents=[analyst, coder, reviewer, tester],
    tasks=[analyze_task, code_task, review_task, test_task],
    process=Process.sequential,
    verbose=True
)
```
 
### Pattern B: Hierarchical (Manager-Directed)
 
```
Use when: Tasks are complex, interdependent, or require adaptive routing.
Best for: Full sprint planning, end-to-end feature development, incident response.
 
                    Manager
                   /   |   \
              Coder  Reviewer  Tester
                   \   |   /
                   Final Output
```
 
```python
from crewai import Crew, Process
 
crew = Crew(
    agents=[manager, coder, reviewer, tester],
    tasks=[main_task],          # Manager decomposes and delegates
    process=Process.hierarchical,
    manager_agent=manager,      # Must have allow_delegation=True
    verbose=True
)
```
 
### Decision Matrix
 
| Scenario                              | Pattern       |
|---------------------------------------|---------------|
| Code review pipeline                  | Sequential    |
| Automated PR analysis                 | Sequential    |
| Full feature development (spec→code→test→docs) | Hierarchical |
| Sprint planning + task creation       | Hierarchical  |
| Documentation generation              | Sequential    |
| Incident analysis + fix + deploy      | Hierarchical  |
| Data pipeline validation              | Sequential    |
 
---
 
## Step 5: Configure Tools
 
### Essential Tools for Software Engineering Crews
 
```python
from crewai_tools import (
    FileReadTool,
    FileWriterTool,
    DirectoryReadTool,
    CodeInterpreterTool,
    GithubSearchTool,
    SerperDevTool,
)
 
# Tool assignment by role
coder_tools      = [FileReadTool(), FileWriterTool(), CodeInterpreterTool()]
reviewer_tools   = [FileReadTool(), DirectoryReadTool(), CodeInterpreterTool()]
researcher_tools = [SerperDevTool(), FileWriterTool()]
devops_tools     = [FileReadTool(), FileWriterTool(), CodeInterpreterTool()]
```
 
### Custom Tool Pattern (for domain-specific needs)
 
```python
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
 
class RunTestSuiteInput(BaseModel):
    test_path: str = Field(description="Path to the test file or directory")
    coverage: bool = Field(default=True, description="Whether to include coverage report")
 
class RunTestSuiteTool(BaseTool):
    name: str = "run_test_suite"
    description: str = "Executes the test suite and returns results with optional coverage report"
    args_schema: type[BaseModel] = RunTestSuiteInput
 
    def _run(self, test_path: str, coverage: bool = True) -> str:
        # Implementation: run pytest, capture output, return results
        import subprocess
        cmd = ["pytest", test_path, "-v"]
        if coverage:
            cmd += ["--cov", "--cov-report=term-missing"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.stdout + result.stderr
```
 
---
 
## Step 6: Configure Memory
 
```python
# Full memory stack for stateful engineering workflows
crew = Crew(
    agents=[...],
    tasks=[...],
    process=Process.sequential,
    memory=True,                    # Enables all memory types
    embedder={
        "provider": "openai",
        "config": {"model": "text-embedding-3-small"}
    }
)
```
 
| Memory Type   | What it stores                        | Best for                        |
|---------------|---------------------------------------|---------------------------------|
| Short-term    | Current conversation/session context  | All workflows                   |
| Long-term     | Persisted knowledge across runs       | Iterative codebases             |
| Entity        | Facts about people, projects, systems | Project-aware agents            |
| Contextual    | Blended retrieval                     | Complex multi-session workflows |
 
---
 
## Reference Crew Templates
 
### Template 1: Automated Code Review Crew
 
```python
# Triggered by: new PR, code diff, file upload
# Process: Sequential
# Agents: Analyzer → Reviewer → Reporter
 
analyzer = Agent(
    role="Senior Code Analyst",
    goal="Identify structural issues, complexity hotspots, and anti-patterns in the code",
    backstory="""You are a senior software engineer with 10+ years of experience
    reviewing production code. You focus on maintainability, SOLID principles,
    and performance implications. You are direct and specific in your findings.""",
    tools=[FileReadTool(), CodeInterpreterTool()],
)
 
reviewer = Agent(
    role="Code Quality Reviewer",
    goal="Evaluate code against team standards, security best practices, and test coverage",
    backstory="""You are a staff engineer specializing in code quality and security.
    You catch edge cases, injection vulnerabilities, missing error handling,
    and inadequate test coverage. You provide actionable, prioritized feedback.""",
    tools=[FileReadTool()],
)
 
reporter = Agent(
    role="Technical Report Writer",
    goal="Produce a structured, actionable code review report with severity classifications",
    backstory="""You transform technical findings into clear, developer-friendly reports.
    You classify issues by severity (Critical/High/Medium/Low), provide code examples
    for fixes, and always include a summary with key takeaways.""",
    tools=[FileWriterTool()],
)
```
 
### Template 2: Feature Development Crew (Hierarchical)
 
```python
# Triggered by: user story, feature spec, ticket description
# Process: Hierarchical
# Agents: Tech Lead (manager) → Architect → Coder → Tester → Docs Writer
 
tech_lead = Agent(
    role="Tech Lead",
    goal="Break down the feature into implementable tasks and coordinate the engineering team",
    backstory="""You are an experienced tech lead who excels at translating product
    requirements into technical tasks. You assign work based on complexity,
    ensure tasks are unambiguous, and validate that the final output meets
    the acceptance criteria.""",
    allow_delegation=True,
    tools=[FileReadTool(), FileWriterTool()],
)
```
 
---
 
## Common Errors and Solutions
 
### Error: Agent loops without completing task
 
**Cause:** `expected_output` is too vague or `max_iter` not set.
 
**Solution:**
```python
# Bad
expected_output="Review the code"
 
# Good
expected_output="""A Markdown report with these exact sections:
## Summary (2-3 sentences)
## Critical Issues (list with file:line references)
## Recommendations (numbered, prioritized)
## Conclusion"""
 
task = Task(..., expected_output=..., agent=agent)
agent = Agent(..., max_iter=8)
```
 
### Error: Agent ignores context from previous task
 
**Cause:** `context` parameter missing in task definition.
 
**Solution:**
```python
# Bad — agent doesn't see previous task output
review_task = Task(description="...", agent=reviewer)
 
# Good — explicitly pass context
review_task = Task(
    description="Based on the analysis provided, review the code...",
    context=[analysis_task],    # analysis_task output is injected
    agent=reviewer
)
```
 
### Error: Hierarchical crew fails to delegate
 
**Cause:** Manager agent missing `allow_delegation=True` or wrong `manager_agent` reference.
 
**Solution:**
```python
manager = Agent(
    role="Tech Lead",
    goal="...",
    backstory="...",
    allow_delegation=True,     # REQUIRED for hierarchical process
)
 
crew = Crew(
    process=Process.hierarchical,
    manager_agent=manager,     # Must reference the agent object, not role string
    agents=[manager, coder, reviewer],
    tasks=[main_task]
)
```
 
### Error: Tool calls fail silently
 
**Cause:** Tool not assigned to the agent that needs it.
 
**Solution:** Always verify tool-to-agent assignment explicitly. An agent can only use tools in its `tools=[]` list.
 
---
 
## Step 7: Generate Diagrams
 
Every crew design MUST be accompanied by diagrams. Always generate all 3 types
as part of the standard deliverable — never wait for the user to ask.
 
---
 
### Diagram 1: Agent Map
Shows who the agents are, their role, and what tools they have.
 
```mermaid
flowchart LR
  subgraph CREW ["⚙️ Crew Name"]
    A["🧠 Tech Lead\n───────────\nOrchestrates\nDelegates"]
    B["💻 Coder Agent\n───────────\nFileRead\nFileWrite\nCodeInterpreter"]
    C["🔍 Reviewer Agent\n───────────\nFileRead\nCodeInterpreter"]
    D["🧪 Tester Agent\n───────────\nFileRead\nRunTestSuite"]
    E["📝 Docs Agent\n───────────\nFileWrite"]
  end
  A -->|"delegates"| B
  A -->|"delegates"| C
  A -->|"delegates"| D
  A -->|"delegates"| E
```
 
---
 
### Diagram 2: Task Flow
Shows the sequence of tasks, their dependencies, and which agent owns each.
 
**Sequential process:**
```mermaid
flowchart LR
  T1["📋 Analyze Requirements\nAgent: Tech Lead"]
  T2["💻 Write Code\nAgent: Coder"]
  T3["🔍 Review Code\nAgent: Reviewer"]
  T4["🧪 Run Tests\nAgent: Tester"]
  T5["📝 Write Docs\nAgent: Docs Writer"]
 
  T1 -->|"spec"| T2
  T2 -->|"code"| T3
  T3 -->|"feedback"| T4
  T4 -->|"results"| T5
```
 
**Hierarchical process:**
```mermaid
flowchart TD
  M["🧠 Manager\nDecomposes & Delegates"]
  M --> T1["💻 Implement Feature\nCoder Agent"]
  M --> T2["🔍 Review PR\nReviewer Agent"]
  M --> T3["🧪 Validate Output\nTester Agent"]
  T1 -->|"code ready"| T2
  T2 -->|"approved"| T3
  T3 -->|"passed"| R["✅ Final Output"]
```
 
---
 
### Diagram 3: Context Dependency Map
Shows exactly what data flows between tasks via `context=[...]`.
 
```mermaid
flowchart LR
  T1["Task: Analyze\noutput: analysis.md"]
  T2["Task: Implement\ncontext: T1\noutput: code.py"]
  T3["Task: Review\ncontext: T1, T2\noutput: review.md"]
  T4["Task: Test\ncontext: T2\noutput: test_results.md"]
  T5["Task: Document\ncontext: T1, T2, T3, T4\noutput: docs.md"]
 
  T1 -->|"analysis"| T2
  T1 -->|"requirements"| T3
  T2 -->|"code"| T3
  T2 -->|"code"| T4
  T1 & T2 & T3 & T4 -->|"all context"| T5
```
 
---
 
### Diagram Generation Rules
 
- **Always generate all 3 diagrams** for every new crew design
- Use **emojis in node labels** to make roles visually scannable
- Node text: `Role Name\n───────────\nKey detail`
- For sequential crews use `flowchart LR` (left to right)
- For hierarchical crews use `flowchart TD` (top down)
- Label every arrow with what data is being passed
- If a crew has more than 6 agents, split Agent Map into subgraphs by function
 
---
 
 
 
Before delivering a crew design, verify:
 
**Agents**
- [ ] Each agent has exactly ONE role and ONE goal
- [ ] Backstories include domain expertise and quality standards
- [ ] `allow_delegation=True` only on manager agents
- [ ] `max_iter` is set on all agents to prevent infinite loops
- [ ] Expensive LLMs assigned only to reasoning-heavy agents
 
**Tasks**
- [ ] Every task has a specific, structured `expected_output`
- [ ] Context dependencies are explicit via `context=[...]`
- [ ] Atomic tasks — no task does two distinct things
- [ ] `output_file` defined for tasks that produce persistent artifacts
 
**Tools**
- [ ] Tools assigned only to agents that realistically need them
- [ ] Custom tools defined for domain-specific operations
 
**Orchestration**
- [ ] Process type (sequential/hierarchical) matches the workflow structure
- [ ] Manager agent referenced correctly in `manager_agent=` if hierarchical
- [ ] Memory enabled where cross-task context is needed
 
**Diagrams**
- [ ] Agent Map generated (roles + tools)
- [ ] Task Flow diagram generated (sequence + ownership)
- [ ] Context Dependency Map generated (data flow between tasks)
 
> For testing and evaluating this crew once built, use the `crewai-testing` skill.
> For monitoring and observability, use the `crewai-observability` skill.