"""
Computer Use Agent - An agentic loop that uses Claude's computer use capability
to interact with a computer desktop via screenshots, mouse, and keyboard actions.
"""

import anthropic
from computer_use.tools import ToolExecutor


SYSTEM_PROMPT = """\
You are a helpful assistant with access to a computer. You can use the computer \
tool to take screenshots, move the mouse, click, type text, and press keys. \
Use these capabilities to help the user accomplish their tasks.

When interacting with the computer:
1. Start by taking a screenshot to see the current state of the screen.
2. Plan your actions based on what you see.
3. Execute actions step by step, taking screenshots to verify results.
4. If something doesn't work as expected, try an alternative approach.
"""

BETA_FLAG = "computer-use-2025-11-24"
MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 4096


def create_tools(display_width: int = 1024, display_height: int = 768):
    """Create the tool definitions for the computer use API call."""
    return [
        {
            "type": "computer_20251124",
            "name": "computer",
            "display_width_px": display_width,
            "display_height_px": display_height,
        },
        {
            "type": "bash_20250124",
            "name": "bash",
        },
        {
            "type": "text_editor_20250728",
            "name": "str_replace_based_edit_tool",
        },
    ]


def run_agent(
    task: str,
    model: str = MODEL,
    display_width: int = 1024,
    display_height: int = 768,
    max_iterations: int = 20,
    api_key: str | None = None,
) -> list[dict]:
    """
    Run the computer use agent loop.

    Args:
        task: The task for Claude to perform on the computer.
        model: The Claude model to use.
        display_width: Screen width in pixels.
        display_height: Screen height in pixels.
        max_iterations: Maximum number of agent loop iterations.
        api_key: Optional Anthropic API key (defaults to ANTHROPIC_API_KEY env var).

    Returns:
        The full message history of the conversation.
    """
    client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()
    tools = create_tools(display_width, display_height)
    tool_executor = ToolExecutor(display_width, display_height)

    messages = [{"role": "user", "content": task}]

    for iteration in range(max_iterations):
        print(f"\n--- Iteration {iteration + 1}/{max_iterations} ---")

        response = client.beta.messages.create(
            model=model,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            tools=tools,
            messages=messages,
            betas=[BETA_FLAG],
        )

        # Add assistant response to history
        messages.append({"role": "assistant", "content": response.content})

        # Print any text output
        for block in response.content:
            if hasattr(block, "text"):
                print(f"Assistant: {block.text}")

        # Check stop reason
        if response.stop_reason == "end_turn":
            print("\nAgent finished (end_turn).")
            break

        # Process tool calls
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"  Tool call: {block.name} -> {block.input.get('action', block.input)}")
                result = tool_executor.execute(block.name, block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })

        if not tool_results:
            print("\nAgent finished (no tool calls).")
            break

        # Add tool results and continue the loop
        messages.append({"role": "user", "content": tool_results})
    else:
        print(f"\nAgent stopped after reaching max iterations ({max_iterations}).")

    return messages


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Claude Computer Use Agent")
    parser.add_argument("task", help="The task for Claude to perform")
    parser.add_argument("--model", default=MODEL, help=f"Model to use (default: {MODEL})")
    parser.add_argument("--width", type=int, default=1024, help="Display width (default: 1024)")
    parser.add_argument("--height", type=int, default=768, help="Display height (default: 768)")
    parser.add_argument("--max-iterations", type=int, default=20, help="Max iterations (default: 20)")
    args = parser.parse_args()

    run_agent(
        task=args.task,
        model=args.model,
        display_width=args.width,
        display_height=args.height,
        max_iterations=args.max_iterations,
    )


if __name__ == "__main__":
    main()
