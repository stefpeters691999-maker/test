"""
Tool executors for computer use actions.

Implements screenshot capture, mouse control, and keyboard input
using platform-native tools (xdotool, scrot, xclip for Linux).
"""

import base64
import os
import shlex
import subprocess
import tempfile


class ToolExecutor:
    """Executes computer use tool actions on the local machine."""

    def __init__(self, display_width: int = 1024, display_height: int = 768):
        self.display_width = display_width
        self.display_height = display_height

    def execute(self, tool_name: str, tool_input: dict) -> list[dict]:
        """
        Execute a tool call and return the result content blocks.

        Args:
            tool_name: The tool name ("computer", "bash", "str_replace_based_edit_tool").
            tool_input: The tool input parameters.

        Returns:
            A list of content blocks for the tool result.
        """
        if tool_name == "computer":
            return self._execute_computer(tool_input)
        elif tool_name == "bash":
            return self._execute_bash(tool_input)
        elif tool_name == "str_replace_based_edit_tool":
            return self._execute_text_editor(tool_input)
        else:
            return [{"type": "text", "text": f"Unknown tool: {tool_name}"}]

    def _execute_computer(self, tool_input: dict) -> list[dict]:
        """Execute a computer use action."""
        action = tool_input.get("action")

        try:
            if action == "screenshot":
                return self._screenshot()
            elif action == "left_click":
                return self._click(tool_input, button=1)
            elif action == "right_click":
                return self._click(tool_input, button=3)
            elif action == "middle_click":
                return self._click(tool_input, button=2)
            elif action == "double_click":
                return self._double_click(tool_input)
            elif action == "triple_click":
                return self._triple_click(tool_input)
            elif action == "mouse_move":
                return self._mouse_move(tool_input)
            elif action == "type":
                return self._type_text(tool_input)
            elif action == "key":
                return self._key_press(tool_input)
            elif action == "scroll":
                return self._scroll(tool_input)
            elif action == "left_click_drag":
                return self._click_drag(tool_input)
            elif action == "wait":
                return self._wait(tool_input)
            else:
                return [{"type": "text", "text": f"Unknown action: {action}"}]
        except Exception as e:
            return [{"type": "text", "text": f"Error executing {action}: {e}"}]

    def _screenshot(self) -> list[dict]:
        """Capture a screenshot and return it as a base64-encoded image."""
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            tmp_path = f.name

        try:
            subprocess.run(
                ["scrot", "-o", tmp_path],
                check=True,
                timeout=10,
            )

            # Resize if needed to match display dimensions
            subprocess.run(
                [
                    "convert", tmp_path,
                    "-resize", f"{self.display_width}x{self.display_height}!",
                    tmp_path,
                ],
                check=True,
                timeout=10,
            )

            with open(tmp_path, "rb") as f:
                screenshot_data = base64.standard_b64encode(f.read()).decode("utf-8")

            return [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": screenshot_data,
                    },
                }
            ]
        finally:
            os.unlink(tmp_path)

    def _click(self, tool_input: dict, button: int) -> list[dict]:
        """Click at coordinates with the specified mouse button."""
        x, y = tool_input["coordinate"]
        # Move then click to handle modifier keys
        subprocess.run(["xdotool", "mousemove", str(x), str(y)], check=True, timeout=5)
        cmd = ["xdotool", "click", str(button)]
        subprocess.run(cmd, check=True, timeout=5)
        return [{"type": "text", "text": f"Clicked button {button} at ({x}, {y})"}]

    def _double_click(self, tool_input: dict) -> list[dict]:
        """Double-click at coordinates."""
        x, y = tool_input["coordinate"]
        subprocess.run(["xdotool", "mousemove", str(x), str(y)], check=True, timeout=5)
        subprocess.run(["xdotool", "click", "--repeat", "2", "1"], check=True, timeout=5)
        return [{"type": "text", "text": f"Double-clicked at ({x}, {y})"}]

    def _triple_click(self, tool_input: dict) -> list[dict]:
        """Triple-click at coordinates."""
        x, y = tool_input["coordinate"]
        subprocess.run(["xdotool", "mousemove", str(x), str(y)], check=True, timeout=5)
        subprocess.run(["xdotool", "click", "--repeat", "3", "1"], check=True, timeout=5)
        return [{"type": "text", "text": f"Triple-clicked at ({x}, {y})"}]

    def _mouse_move(self, tool_input: dict) -> list[dict]:
        """Move the mouse to coordinates."""
        x, y = tool_input["coordinate"]
        subprocess.run(["xdotool", "mousemove", str(x), str(y)], check=True, timeout=5)
        return [{"type": "text", "text": f"Moved mouse to ({x}, {y})"}]

    def _type_text(self, tool_input: dict) -> list[dict]:
        """Type a string of text."""
        text = tool_input["text"]
        subprocess.run(
            ["xdotool", "type", "--clearmodifiers", "--delay", "20", text],
            check=True,
            timeout=30,
        )
        return [{"type": "text", "text": f"Typed text: {text[:50]}{'...' if len(text) > 50 else ''}"}]

    def _key_press(self, tool_input: dict) -> list[dict]:
        """Press a key or key combination."""
        key = tool_input["text"]
        # Convert common key names to xdotool format
        xdotool_key = self._convert_key(key)
        subprocess.run(["xdotool", "key", "--clearmodifiers", xdotool_key], check=True, timeout=5)
        return [{"type": "text", "text": f"Pressed key: {key}"}]

    def _scroll(self, tool_input: dict) -> list[dict]:
        """Scroll at coordinates."""
        x, y = tool_input["coordinate"]
        direction = tool_input.get("scroll_direction", "down")
        amount = tool_input.get("scroll_amount", 3)

        subprocess.run(["xdotool", "mousemove", str(x), str(y)], check=True, timeout=5)

        # xdotool: button 4 = scroll up, button 5 = scroll down
        # button 6 = scroll left, button 7 = scroll right
        button_map = {"up": 4, "down": 5, "left": 6, "right": 7}
        button = button_map.get(direction, 5)

        subprocess.run(
            ["xdotool", "click", "--repeat", str(amount), str(button)],
            check=True,
            timeout=5,
        )
        return [{"type": "text", "text": f"Scrolled {direction} by {amount} at ({x}, {y})"}]

    def _click_drag(self, tool_input: dict) -> list[dict]:
        """Click and drag from start to end coordinates."""
        start_x, start_y = tool_input["start_coordinate"]
        end_x, end_y = tool_input["coordinate"]

        subprocess.run(["xdotool", "mousemove", str(start_x), str(start_y)], check=True, timeout=5)
        subprocess.run(["xdotool", "mousedown", "1"], check=True, timeout=5)
        subprocess.run(["xdotool", "mousemove", str(end_x), str(end_y)], check=True, timeout=5)
        subprocess.run(["xdotool", "mouseup", "1"], check=True, timeout=5)
        return [{"type": "text", "text": f"Dragged from ({start_x}, {start_y}) to ({end_x}, {end_y})"}]

    def _wait(self, tool_input: dict) -> list[dict]:
        """Wait for a specified duration."""
        import time
        duration = tool_input.get("duration", 1)
        # Cap wait time at 30 seconds for safety
        duration = min(duration, 30)
        time.sleep(duration)
        return [{"type": "text", "text": f"Waited {duration} seconds"}]

    @staticmethod
    def _convert_key(key: str) -> str:
        """Convert Claude's key notation to xdotool key names."""
        replacements = {
            "Return": "Return",
            "Enter": "Return",
            "Tab": "Tab",
            "Escape": "Escape",
            "Backspace": "BackSpace",
            "Delete": "Delete",
            "space": "space",
            "Up": "Up",
            "Down": "Down",
            "Left": "Left",
            "Right": "Right",
            "Home": "Home",
            "End": "End",
            "Page_Up": "Prior",
            "Page_Down": "Next",
            "ctrl": "ctrl",
            "alt": "alt",
            "shift": "shift",
            "super": "super",
        }
        # Handle key combinations like "ctrl+c"
        parts = key.split("+")
        converted = []
        for part in parts:
            part = part.strip()
            converted.append(replacements.get(part, part))
        return "+".join(converted)

    def _execute_bash(self, tool_input: dict) -> list[dict]:
        """Execute a bash command."""
        command = tool_input.get("command", "")
        restart = tool_input.get("restart", False)

        if restart:
            return [{"type": "text", "text": "Bash session restarted."}]

        try:
            result = subprocess.run(
                ["bash", "-c", command],
                capture_output=True,
                text=True,
                timeout=120,
            )
            output = result.stdout
            if result.stderr:
                output += f"\nSTDERR:\n{result.stderr}"
            if result.returncode != 0:
                output += f"\nExit code: {result.returncode}"
            return [{"type": "text", "text": output or "(no output)"}]
        except subprocess.TimeoutExpired:
            return [{"type": "text", "text": "Command timed out after 120 seconds."}]
        except Exception as e:
            return [{"type": "text", "text": f"Error: {e}"}]

    def _execute_text_editor(self, tool_input: dict) -> list[dict]:
        """Execute a text editor command (view, create, str_replace, insert, undo_edit)."""
        command = tool_input.get("command")
        path = tool_input.get("path", "")

        try:
            if command == "view":
                view_range = tool_input.get("view_range")
                with open(path, "r") as f:
                    lines = f.readlines()
                if view_range:
                    start, end = view_range
                    lines = lines[start - 1:end]
                    numbered = [f"{i + start}: {line}" for i, line in enumerate(lines)]
                else:
                    numbered = [f"{i + 1}: {line}" for i, line in enumerate(lines)]
                return [{"type": "text", "text": "".join(numbered)}]

            elif command == "create":
                file_text = tool_input.get("file_text", "")
                os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
                with open(path, "w") as f:
                    f.write(file_text)
                return [{"type": "text", "text": f"Created file: {path}"}]

            elif command == "str_replace":
                old_str = tool_input["old_str"]
                new_str = tool_input.get("new_str", "")
                with open(path, "r") as f:
                    content = f.read()
                if old_str not in content:
                    return [{"type": "text", "text": f"String not found in {path}"}]
                content = content.replace(old_str, new_str, 1)
                with open(path, "w") as f:
                    f.write(content)
                return [{"type": "text", "text": f"Replaced text in {path}"}]

            elif command == "insert":
                insert_line = tool_input["insert_line"]
                new_str = tool_input["new_str"]
                with open(path, "r") as f:
                    lines = f.readlines()
                lines.insert(insert_line, new_str + "\n")
                with open(path, "w") as f:
                    f.writelines(lines)
                return [{"type": "text", "text": f"Inserted text at line {insert_line} in {path}"}]

            else:
                return [{"type": "text", "text": f"Unknown editor command: {command}"}]

        except Exception as e:
            return [{"type": "text", "text": f"Error: {e}"}]
