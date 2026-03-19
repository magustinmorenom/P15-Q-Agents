"""Q-Agents Software Factory — Entry point."""

import asyncio
import os
import sys

from pathlib import Path

from dotenv import load_dotenv

# Load .env BEFORE importing CrewAI (which uses litellm)
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_env_path)

if not os.environ.get("ANTHROPIC_API_KEY"):
    print("ERROR: ANTHROPIC_API_KEY not found. Check your .env file.")
    sys.exit(1)

from src.flow import QAgentsFlow


def main():
    """Run the Q-Agents pipeline."""
    print("=" * 60)
    print("  Q-Agents Software Factory")
    print("  27 Agents | 10 Layers | ~95 Skills")
    print("=" * 60)
    print()

    flow = QAgentsFlow()

    # Plot the flow diagram
    try:
        flow.plot("q_agents_flow")
        print("Flow diagram saved to q_agents_flow.html")
    except Exception:
        pass

    # Run the flow
    print("Starting Q-Agents pipeline...")
    result = flow.kickoff()
    print(f"\nPipeline complete. Final state: {result}")


if __name__ == "__main__":
    main()
