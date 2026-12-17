"""Parse and validate the roadmap's small Markdown convention."""

import re
from dataclasses import dataclass, field
from graphlib import CycleError, TopologicalSorter
from pathlib import Path


@dataclass
class Item:
    id: str
    name: str
    line: int
    priority: str
    initiative: str
    title: str
    closed: bool
    depends: list[str] = field(default_factory=list)
    outcome: str = ""
    file: str = ""
    dep_line: int = 0


@dataclass
class _Context:
    items: list[Item] = field(default_factory=list)
    issues: list[dict] = field(default_factory=list)
    stages: set[str] = field(default_factory=set)
    ids: dict[str, Item] = field(default_factory=dict)
    names: set[str] = field(default_factory=set)
    main_stages: int = 0

    def issue(self, line, message, severity="error", file=""):
        diagnostic = {"severity": severity, "line": line, "message": message}
        if file:
            diagnostic["file"] = file
        self.issues.append(diagnostic)


_STAGE = r"M(?:0|[1-9][0-9]*)"
_ID = rf"{_STAGE}\.[1-9][0-9]*"
_NAME = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"


def _content_lines(text):
    """Yield non-code lines with their original line numbers."""
    fence = None
    pending = []
    for line_no, raw in enumerate(text.splitlines(), 1):
        indented = raw.expandtabs(4).startswith("    ")
        mark = re.match(r"(`{3,}|~{3,})(.*)$", raw.lstrip())
        # A lone marker in indented code is literal. A subsequent top-level
        # fence must not close it and discard real declarations in between.
        if fence and fence[1] and mark and not indented:
            yield from pending
            pending.clear()
            fence = None
        if fence:
            marker, nested = fence
            if mark and indented == nested and mark[1].startswith(marker) and not mark[2].strip():
                pending.clear()
                fence = None
            elif nested and not indented:
                pending.append((line_no, raw.strip()))
        elif mark:
            fence = (mark[1], indented)
        elif not indented:
            yield line_no, raw.strip()
    yield from pending


def _field(text):
    """Return (name, value, valid separator) for reserved field declarations."""
    match = re.match(r"^[-*+]\s+(.*)$", text)
    if not match:
        if re.match(r"^[-*+]?(Priority|Closed|Depends on|Outcome)\s*[:：]", text):
            return text, "", False
        return None
    content = match.group(1)
    match = re.match(r"^(Priority|Closed|Depends on|Outcome)(?=\s|:|：|$)(.*)$", content)
    if match:
        key, rest = match.groups()
        return key, rest[1:].strip() if rest.startswith(":") else "", rest.startswith(":")
    if re.match(r"(?i)^depend(?:s|encies|ency)?\b", content):
        return content, "", False
    return None


def _validate_graph(items, ids, issue):
    for current in items:
        line = current.dep_line or current.line
        for dep in current.depends:
            if dep not in ids:
                issue(line, f"{current.id}: unknown dependency {dep}", file=current.file)
            elif dep == current.id:
                issue(line, f"{current.id}: self-dependency is not allowed", file=current.file)
            elif ids[dep].outcome in {"failed", "stopped", "superseded"}:
                issue(line, f"{current.id}: prerequisite {dep} has Outcome {ids[dep].outcome}; reroute required", "warning", file=current.file)

    graph = {ident: [dep for dep in item.depends if dep in ids and dep != ident]
             for ident, item in ids.items()}
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as exc:
        cycle = exc.args[1]
        # graphlib reports the path in edge order; each node lists its predecessors.
        node = cycle[1]
        item = ids[node]
        issue(item.dep_line or item.line, "Dependency cycle: " + " -> ".join(cycle), file=item.file)


def _apply_field(declaration, line_no, stage, item, stage_fields, item_fields, issue):
    """Validate and apply a reserved field in its current context."""
    key, value, valid = declaration
    if not valid:
        issue(line_no, f"{item.id if item else 'Roadmap'}: invalid field format: {key}")
        return
    item_field = key in {"Depends on", "Outcome"}
    target = item if item_field else stage
    fields = item_fields if item_field else stage_fields
    if target is None or (not item_field and stage["started"]):
        issue(line_no, f"{key}: invalid field position")
        return
    ident = item.id if item_field else stage["id"]
    if key in fields:
        issue(line_no, f"{ident}: duplicate {key}")
        return
    fields.add(key)
    if key == "Priority":
        if value not in {"P0", "P1", "P2", "P3"}:
            issue(line_no, f"{ident}: invalid Priority: {value}")
        else:
            stage["priority"] = value
    elif key == "Closed":
        if not value:
            issue(line_no, f"{ident}: Closed must not be empty")
        else:
            stage["closed"] = True
    elif key == "Outcome":
        if value not in {"passed", "failed", "stopped", "superseded"}:
            issue(line_no, f"{ident}: invalid Outcome: {value}")
        else:
            item.outcome = value
    else:
        deps = [part.strip() for part in value.split(",")]
        if any(not re.fullmatch(_ID, dep) for dep in deps):
            issue(line_no, f"{ident}: invalid Depends on format: {value}")
        else:
            item.depends = deps
            item.dep_line = line_no
            if len(set(deps)) != len(deps):
                issue(line_no, f"{ident}: duplicate dependency ID")


def _parse_file(context, file, text, archive):
    items = context.items
    stages, ids, names = context.stages, context.ids, context.names
    stage = None
    item = None
    stage_fields, item_fields = set(), set()
    local_stages = []

    def issue(line, message, severity="error"):
        context.issue(line, message, severity, file)

    def finish_stage():
        if stage and "Priority" not in stage_fields:
            issue(stage["line"], f'{stage["id"]}: missing Priority')
        if stage and archive and not stage["closed"]:
            issue(stage["line"], f'{stage["id"]}: archived stage requires a nonempty Closed')

    for line_no, stripped in _content_lines(text):
        if re.match(r"^#{1,6}M\d", stripped):
            issue(line_no, f"Heading is missing a space: {stripped}")
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            level, content = len(heading.group(1)), heading.group(2).strip()
            if level == 2:
                finish_stage()
                stage, item, stage_fields = None, None, set()
                match = re.fullmatch(rf"({_STAGE}):\s*(\S.*)", content)
                if match:
                    sid, title = match.groups()
                    if sid in stages:
                        issue(line_no, f"{sid}: duplicate stage ID")
                    stages.add(sid)
                    local_stages.append((sid, line_no))
                    if not archive:
                        context.main_stages += 1
                    stage = {"id": sid, "title": title, "line": line_no, "priority": "", "closed": False, "started": False}
                elif re.match(r"M\d", content):
                    issue(line_no, f"Invalid stage heading: {content}")
            elif level == 3:
                item, item_fields = None, set()
                match = re.fullmatch(rf"({_ID}):\s*({_NAME})", content)
                if match:
                    ident, name = match.groups()
                    if not stage:
                        issue(line_no, f"{ident}: does not belong to a stage")
                        continue
                    stage["started"] = True
                    if ident.rsplit(".", 1)[0] != stage["id"]:
                        issue(line_no, f'{ident}: does not belong to {stage["id"]}')
                    if ident in ids:
                        issue(line_no, f"{ident}: duplicate ID")
                    if name in names:
                        issue(line_no, f"{ident}: duplicate Change name: {name}")
                    names.add(name)
                    item = Item(ident, name, line_no, stage["priority"], stage["id"], stage["title"], stage["closed"])
                    item.file = file
                    items.append(item)
                    ids.setdefault(ident, item)
                elif re.match(r"M\d", content):
                    issue(line_no, f"Invalid Change heading: {content}")
            elif re.match(r"M\d", content):
                issue(line_no, f"Invalid heading level: {content}")
            continue

        declaration = _field(stripped)
        if declaration:
            _apply_field(declaration, line_no, stage, item, stage_fields, item_fields, issue)

    finish_stage()
    if archive:
        filename = Path(file).name
        if not local_stages:
            issue(1, f"{filename}: archive has no valid stage")
        for index, (sid, line_no) in enumerate(local_stages):
            if filename != f"{sid}.md":
                issue(line_no, f"{sid}: stage ID does not match archive filename {filename}")
            if index:
                issue(line_no, f"{sid}: archive permits only one stage")


def parse_documents(documents):
    """Parse independent Markdown contexts, then validate their shared graph."""
    context = _Context()
    for file, text, archive in documents:
        _parse_file(context, file, text, archive)
    if not context.stages:
        context.issue(1, "Roadmap is empty or has no valid stage", file=documents[0][0])
    _validate_graph(context.items, context.ids, context.issue)
    only_history = not context.main_stages and any(archive for _, _, archive in documents) and bool(context.stages)
    return context.items, context.issues, only_history


def parse(text: str) -> tuple[list[Item], list[dict]]:
    """Parse a single roadmap, preserving the original public interface."""
    items, issues, _ = parse_documents([("", text, False)])
    return items, issues
