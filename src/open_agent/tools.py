"""The tools the model may ask for, and the checks on every request."""

import os
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from . import commands

MAX_CHARS = 20_000  # the most text we send back from one file
MAX_FILES = 200  # the most names we send back from one listing
SKIP = {".git", ".venv", "__pycache__", "node_modules", ".pytest_cache"}


class NoArguments(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class ReadFile(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    path: str = Field(description="The file's path inside the project folder, such as src/main.py")


class EditFile(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    path: str = Field(description="The file's path inside the project folder, such as src/main.py")
    old_text: str = Field(
        description="The exact text to replace, copied from the file with enough around it to appear only once. "
        "Empty to create a new file."
    )
    new_text: str = Field(description="The text to put in its place")


class RunCommand(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    command: str = Field(description="The shell command. It starts in the project folder, and can't ask for typing")


class NotAllowed(Exception):
    """The path leads somewhere the tools may not go."""


def is_secret(path):
    """True for .env files, which hold keys. .env.example is only a template."""
    names = [part.lower() for part in path.parts]
    return any(n == ".env" or (n.startswith(".env.") and n != ".env.example") for n in names)


class Toolbox:
    """The tools, tied to one folder. Each returns (what happened, text for the model)."""

    def __init__(self, folder, approve=lambda path, before, after: False, approve_command=lambda command: False):
        self.folder = Path(folder).resolve()
        self.approve = approve  # asks the user about an edit; without one, every edit is refused
        self.approve_command = approve_command  # the same, for commands
        # name: (function, its arguments, what we tell the model)
        self.tools = {
            "list_files": (self.list_files, NoArguments, "List the files in the project folder."),
            "read_file": (self.read_file, ReadFile, "Read a text file from the project folder."),
            "edit_file": (
                self.edit_file,
                EditFile,
                "Replace one piece of text in a file, or create a file. The user is shown the change and may say no.",
            ),
            "run_command": (
                self.run_command,
                RunCommand,
                "Run a shell command in the project folder, such as its tests. Returns the exit code and output. "
                f"It is stopped after {commands.TIME_LIMIT} seconds. The user is shown the command and may say no.",
            ),
        }

    def describe(self):
        """The tools in the form the model's host expects."""
        return [
            {
                "type": "function",
                "function": {"name": name, "description": text, "parameters": arguments.model_json_schema()},
            }
            for name, (_, arguments, text) in self.tools.items()
        ]

    def handle(self, call):
        """Check one request, and run it only if it passes."""
        if call.type != "function" or call.function.name not in self.tools:
            return "bad request", f"Error: the only tools are {', '.join(self.tools)}."
        function, arguments_type, _ = self.tools[call.function.name]
        try:
            arguments = arguments_type.model_validate_json(call.function.arguments or "{}")
        except ValidationError as error:
            problems = "; ".join(f"{'.'.join(map(str, e['loc'])) or 'arguments'}: {e['msg']}" for e in error.errors())
            return "bad request", f"Error: the arguments were wrong. {problems}"
        return function(arguments)

    def locate(self, path):
        """Return the real file a path leads to, or raise NotAllowed."""
        target = (self.folder / path).resolve()  # follows ".." and links
        if not target.is_relative_to(self.folder):
            raise NotAllowed("Error: not allowed. Only files in the project folder can be used.")
        if is_secret(Path(path)) or is_secret(target.relative_to(self.folder)):
            raise NotAllowed("Error: not allowed. This file may hold secret keys.")
        return target

    def list_files(self, arguments):
        """List the files, and say what is left out so the model doesn't think it's missing."""
        found, hidden = [], 0
        for where, folders, files in os.walk(self.folder):
            folders[:] = sorted(f for f in folders if f not in SKIP)
            for name in sorted(files):
                path = (Path(where) / name).relative_to(self.folder)
                if is_secret(path):
                    hidden += 1
                else:
                    found.append(path.as_posix())
        lines = found[:MAX_FILES] or ["No files to list."]
        if len(found) > MAX_FILES:
            lines.append(f"[Shortened: only the first {MAX_FILES} of {len(found)} files are listed.]")
        if hidden:
            lines.append(f"[Hidden: {hidden} .env file(s) that may hold secret keys. They exist, but you can't read them.]")
        lines.append("[This list covers only the project folder. You can't see whether files exist outside it.]")
        return "listed, shortened" if len(found) > MAX_FILES else "listed", "\n".join(lines)

    def read_file(self, arguments):
        path = arguments.path
        try:
            target = self.locate(path)
            if not target.is_file():
                return "error", f"Error: there is no file called {path}."
            with target.open(encoding="utf-8") as file:
                text = file.read(MAX_CHARS + 1)
        except NotAllowed as error:
            return "refused", str(error)
        except (OSError, ValueError):  # ValueError covers files that aren't text
            return "error", f"Error: {path} could not be read as text."
        if len(text) > MAX_CHARS:
            return "read, shortened", f"{text[:MAX_CHARS]}\n[Shortened: only the first {MAX_CHARS} characters are shown.]"
        return "read", text or "The file is empty."

    def edit_file(self, arguments):
        path, old, new = arguments.path, arguments.old_text, arguments.new_text
        try:
            target = self.locate(path)
            shown = target.relative_to(self.folder)  # the real file, even if the path was a link
            if ".git" in [part.lower() for part in shown.parts]:
                return "refused", "Error: not allowed. Git's own files can't be edited."
            if target.exists() and not target.is_file():
                return "error", f"Error: {path} is not a file."
            original = target.read_bytes() if target.exists() else None

            if original is None:
                if old:
                    return "error", f"Error: there is no file called {path}. To create it, leave old_text empty."
                before, after = None, new
            else:
                before = original.decode("utf-8")
                if "\r\n" in before:  # keep Windows line endings
                    old, new = (t.replace("\r\n", "\n").replace("\n", "\r\n") for t in (old, new))
                if not old and before:
                    return "error", f"Error: {path} already exists. Give the exact old_text to replace."
                if old == new:
                    return "error", "Error: old_text and new_text are the same."
                first = before.find(old)
                if first == -1:
                    return "error", f"Error: old_text is not in {path}. Read the file and copy the text exactly."
                if old and before.find(old, first + 1) != -1:
                    return "error", f"Error: old_text appears more than once in {path}. Include more of the text around it."
                after = before[:first] + new + before[first + len(old) :]
            data = after.encode("utf-8")  # before asking, so bad text can't leave a half-written file

            if not self.approve(shown.as_posix(), before, after):
                return "refused by user", "The user said no to this change. Nothing was changed. Don't repeat it unless they ask."
            if self.locate(path) != target or (target.read_bytes() if target.exists() else None) != original:
                return "error", f"Error: {path} changed while the user was deciding. Nothing was changed. Read it again."
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        except NotAllowed as error:
            return "refused", str(error)
        except (OSError, ValueError):
            return "error", f"Error: {path} could not be edited as text."
        return ("created" if original is None else "edited"), f"Done. {shown.as_posix()} was saved."

    def run_command(self, arguments):
        command = arguments.command
        if not command.strip():
            return "error", "Error: the command is empty."
        if not all(c.isprintable() or c in "\n\t" for c in command):  # the user couldn't see what they approve
            return "refused", "Error: not allowed. The command contains hidden control characters."
        if not self.approve_command(command):
            return "refused by user", (
                "The user said no to this command. It was not run. Don't try another command for the same purpose. "
                "Stop, say what you wanted to run and why, and ask the user what they would prefer."
            )
        try:
            code, output = commands.run(command, self.folder)
        except (OSError, ValueError) as error:
            return "error", f"Error: the command could not be started. {error}"
        output = output or "(No output.)"
        if code is None:
            return "stopped", f"Stopped: it was still running after {commands.TIME_LIMIT} seconds. Output so far:\n{output}"
        return f"ran, exit code {code}", f"Exit code: {code}\n{output}"
