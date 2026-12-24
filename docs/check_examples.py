"""Compare the tables and commands in the pages with the source.

Standard library only. The script reads the source as an AST and never imports
the package. Exit status 1 means that a page and the source differ.
"""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_translate_server"
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
ERRORS = []


def check(what, documented, source):
    """Record a difference between a documented value and the source value."""
    print(f"compared {what}: {len(source)} item(s)")
    if documented != source:
        ERRORS.append(f"{what}\n  pages:  {documented}\n  source: {source}")


def text(name):
    return (ROOT / name).read_text(encoding="utf-8")


def tree(name):
    return ast.parse((PKG / name).read_text(encoding="utf-8"))


def table(page, first_header, second_header=None):
    """Rows of the first table whose header starts with the given cells."""
    wanted = [c for c in (first_header, second_header) if c]
    rows, inside = [], False
    for line in text(page).splitlines():
        if not line.startswith("|"):
            if inside:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not inside:
            inside = cells[:len(wanted)] == wanted
        elif not set(line) <= set("|-: "):
            rows.append(cells)
    if not rows:
        ERRORS.append(f"{page}: no table with header {wanted}")
    return rows


def code(cell):
    return re.findall(r"`([^`]+)`", cell)


def routes(name):
    """(method, path) of every route decorator, with the router prefix."""
    module = tree(name)
    prefix = ""
    for node in ast.walk(module):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "APIRouter":
            for kw in node.keywords:
                if kw.arg == "prefix":
                    prefix = kw.value.value
    found = []
    for node in ast.walk(module):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for deco in node.decorator_list:
            if (isinstance(deco, ast.Call) and isinstance(deco.func, ast.Attribute)
                    and deco.func.attr in ("get", "post")):
                path = prefix + deco.args[0].value
                found.append((deco.func.attr.upper(), path.replace(":multiline_path", "")))
    return found


def options(name):
    """(option, default) of every argparse argument."""
    found = []
    for node in ast.walk(tree(name)):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "add_argument":
            kws = {k.arg: k.value for k in node.keywords}
            if "required" in kws:
                default = "required"
            elif "action" in kws:
                default = "off"
            else:
                value = kws["default"].value if "default" in kws else None
                default = "none" if value is None else str(value)
            found.append((node.args[0].value, default))
    return sorted(found)


def documented_options(page, header_default="Default"):
    return sorted((code(r[0])[0], (code(r[1]) or [r[1]])[0])
                  for r in table(page, "Option", header_default))


# command line options
server_options = options("__main__.py")
check("server options", documented_options("docs/configuration.md"), server_options)
check("standalone MCP options", documented_options("docs/ai-agents.md"), options("mcp_server.py"))

# routes
ROUTER_FILES = sorted(p for p in (PKG / "routers").glob("*.py") if p.name != "__init__.py")
native = routes("__init__.py") + routes("utcp.py")
vendor = [r for p in ROUTER_FILES for r in routes(f"routers/{p.name}")]
check("native routes",
      sorted((r[0], code(r[1])[0]) for r in table("docs/http-api.md", "Method", "Path")),
      sorted(native))
check("vendor routes",
      sorted((r[1], code(r[2])[0]) for r in table("docs/api-compatibility.md", "Vendor", "Method")),
      sorted(vendor))

# error replies
statuses = {}
for node in ast.walk(tree("__init__.py")):
    if isinstance(node, ast.FunctionDef):
        for deco in node.decorator_list:
            if isinstance(deco, ast.Call) and getattr(deco.func, "attr", "") == "exception_handler":
                for call in ast.walk(node):
                    if isinstance(call, ast.Call) and getattr(call.func, "id", "") == "_error":
                        statuses[deco.args[0].id] = str(call.args[0].value)
check("error statuses",
      {code(r[0])[0]: r[1] for r in table("docs/http-api.md", "Error raised")}, statuses)

# extras
project = tomllib.loads(text("pyproject.toml"))["project"]
extras = {k: [re.split(r"[<>=]", d)[0] for d in v]
          for k, v in project["optional-dependencies"].items() if k != "test"}
check("extras",
      {code(r[0])[0]: code(r[1]) for r in table("docs/configuration.md", "Extra")}, extras)

# plugin config sections
sections = []
for node in ast.walk(tree("__init__.py")):
    if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "_plugin_config":
        sections.append(node.args[0].value)
check("config sections",
      sorted(code(r[1])[0].split(".")[0] for r in table("docs/configuration.md", "Plugin")),
      sorted(sections))

# MCP tools
mcp_tools = {}
for node in ast.walk(tree("mcp_server.py")):
    if isinstance(node, ast.FunctionDef):
        for deco in node.decorator_list:
            if isinstance(deco, ast.Call) and getattr(deco.func, "attr", "") == "tool":
                mcp_tools[node.name] = [a.arg for a in node.args.args]
check("MCP tools",
      {code(r[0])[0]: code(r[1]) for r in table("docs/ai-agents.md", "Tool", "Arguments")
       if not code(r[0])[0].startswith("ovos_translate.")}, mcp_tools)


# UTCP tools: the manual is a list of dict literals
def constant(node):
    if isinstance(node, ast.JoinedStr):
        return "".join(p.value for p in node.values if isinstance(p, ast.Constant))
    return node.value


utcp_tools = {}
for node in ast.walk(tree("utcp.py")):
    if not isinstance(node, ast.Dict):
        continue
    keys = {k.value: v for k, v in zip(node.keys, node.values) if isinstance(k, ast.Constant)}
    if "tool_call_template" in keys:
        props = {k.value: v for k, v in zip(keys["inputs"].keys, keys["inputs"].values)}
        template = keys["tool_call_template"]
        url = {k.value: v for k, v in zip(template.keys, template.values)}["url"]
        utcp_tools[keys["name"].value] = ([k.value for k in props["properties"].keys], constant(url))
documented_utcp = {}
for page_row in [line for line in text("docs/ai-agents.md").splitlines()
                 if line.startswith("| `ovos_translate.")]:
    cells = [c.strip() for c in page_row.strip("|").split("|")]
    documented_utcp[code(cells[0])[0]] = (code(cells[1]), code(cells[2])[0])
check("UTCP tools", documented_utcp, utcp_tools)

# language codes: which routers lowercase a code
ROUTER_NAMES = {"DeepL": "deepl", "DeepLX": "deeplx", "LibreTranslate": "libretranslate",
                "Lingva": "lingva", "Google": "google_translate", "Azure": "azure_translator",
                "Amazon": "amazon_translate"}
rows = {r[0]: r for r in table("docs/language-codes.md", "Routes")}
lowercase = {name: "yes" if re.search(r"(lang|source|target)\.lower\(\)",
                                      (PKG / "routers" / f"{f}.py").read_text()) else "no"
             for name, f in ROUTER_NAMES.items()}
check("lowercased codes", {n: rows[n][1] for n in ROUTER_NAMES if n in rows}, lowercase)

# detection: which method each router calls on the detection plugin
DETECTION_ROWS = {"LibreTranslate": "libretranslate", "DeepL": "deepl", "Google": "google_translate",
                  "Azure": "azure_translator", "Amazon": "amazon_translate", "DeepLX": "deeplx",
                  "Lingva": "lingva"}
methods = {}
for name, f in DETECTION_ROWS.items():
    used = set(re.findall(r"engine\.detect\.(\w+)\(", (PKG / "routers" / f"{f}.py").read_text()))
    methods[name] = ", ".join(sorted(used)) or "none"
documented_methods = {r[0].split()[0]: (code(r[1]) or [r[1]])[0]
                      for r in table("docs/detection.md", "Route")
                      if r[0].split()[0] in DETECTION_ROWS}
check("detection methods", documented_methods, methods)

# example scripts
documented = sorted(re.findall(r"\(\.\./examples/(\w+\.py)\)", text("docs/api-compatibility.md")))
check("example scripts", documented, sorted(p.name for p in (ROOT / "examples").glob("*.py")))

# every page: options of a server command, local URLs, and the index
known_options = {o for o, _ in server_options}
all_routes = native + vendor + [("POST", "/mcp")]


def is_route(path):
    for _, route in all_routes:
        parts = re.split(r"(\{[^}]*\})", route)
        pattern = "".join(".+" if p.startswith("{") else re.escape(p) for p in parts)
        if re.fullmatch(pattern + "/?", path):
            return True
    # a client base address: a vendor prefix
    return any(route.startswith(path.rstrip("/") + "/") for _, route in vendor)


urls = commands = 0
for page in PAGES:
    body = page.read_text(encoding="utf-8").replace("\\\n", " ")
    name = page.relative_to(ROOT)
    for line in body.splitlines():
        match = re.match(r"\s*(?:ENTRYPOINT \[\")?ovos-translate-server[\" ]", line)
        if match:
            commands += 1
            for option in re.findall(r"--[a-z-]+", line):
                if option not in known_options:
                    ERRORS.append(f"{name}: unknown option {option}")
    for url in re.findall(r"http://(?:localhost|SERVER):(?:9686|8080)(/[^\s\"'`)]*)", body):
        urls += 1
        if not is_route(url.split("?")[0]):
            ERRORS.append(f"{name}: no route for {url}")
print(f"compared server commands: {commands}, local URLs: {urls}")

listed = sorted(re.findall(r"\]\(([\w-]+\.md)\)", text("docs/index.md")))
check("index pages", listed,
      sorted(p.name for p in (ROOT / "docs").glob("*.md") if p.name != "index.md"))

for error in ERRORS:
    print("DIFFERENCE:", error)
print(f"pages: {len(PAGES)}, differences: {len(ERRORS)}")
sys.exit(1 if ERRORS else 0)
