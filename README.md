# StringTemplate3 (Python) — Angle-Bracket Usage & Codegen How-To

This repo is a Python port of **StringTemplate 3** with support for **angle-bracket** templates (`<...>`). The default ST3 syntax is `$...$`, but this guide standardizes on **angle brackets** for readability and parity with many ST3 examples.

This README is written for **developers** who want to generate **code, documents, or configs** from templates, often feeding data from **JSON**.

---

## Install

Clone and install locally:

```bash
git clone https://github.com/bdebruyn/stringtemplate3-python.git
cd stringtemplate3-python
```

### Standard install (system-wide)
```bash
sudo python3 -m pip install .
```

### Editable/dev install (recommended while iterating)
```bash
python3 -m pip install -e .
```

### Quick check
```bash
python3 - <<'PY'
from stringtemplate3 import StringTemplate
print("OK" if StringTemplate else "FAIL")
PY
```

---

## Angle-Bracket Templates (preferred)

The port supports angle brackets via the **AngleBracketTemplateLexer**. Use it in two ways:

### 1) Pass the lexer per instance (simple)
```python
from stringtemplate3.language.AngleBracketTemplateLexer import Lexer as AngleLexer
from stringtemplate3 import StringTemplate

t = StringTemplate(template="<name>", lexer=AngleLexer)
t["name"] = "Bill"
print(t)   # Bill
```

### 2) Small wrapper class (so you don’t pass `lexer=...` every time)
```python
from stringtemplate3.language.AngleBracketTemplateLexer import Lexer as AngleLexer
from stringtemplate3 import StringTemplate

class AngleTemplate(StringTemplate):
    def __init__(self, template=None, group=None, **kwargs):
        super().__init__(template=template, group=group, lexer=AngleLexer, **kwargs)

t = AngleTemplate(template="<name>")
t["name"] = "Bill"
print(t)   # Bill
```

> Note: Setting a global/default lexer isn’t currently wired through—use one of the patterns above.

---

## How `.stg` Group Files Work

A **group file** (`.stg`) defines multiple named templates. Key ideas:

- `group <name>;` header (optional in practice, but nice to have)
- **Attributes** are passed in like dictionary keys.
- **Iterators**: `<items; separator=", ">` renders a list with separators.
- **Conditionals**: `<if(flag)>yes<else>no<endif>`
- **Nested templates**: one template can emit or call another.

Example (`cppclass.stg`):

```text
group cppclass;

class(name, methods) ::= <<
class <name>
{
public:
   <methods; separator="\n">
};
>>

method(returnType, name, args, isConst) ::= <<
   <returnType> <name>(<args; separator=", ">)<if(isConst)> const<endif>;
>>
```

---

## Full Worked Example: JSON → Python → C++

### Files used

```
cppclass.stg         # templates
class_def.json       # input data
class_gen.py         # driver script
```

### `cppclass.stg`

```text
group cppclass;

class(name, methods) ::= <<
class <name>
{
public:
   <methods; separator="\n">
};
>>

method(returnType, name, args, isConst) ::= <<
   <returnType> <name>(<args; separator=", ">)<if(isConst)> const<endif>;
>>
```

### `class_def.json`

```json
{
  "name": "MyClass",
  "methods": [
    {
      "returnType": "int",
      "name": "foo",
      "args": ["const std::string& monkey"],
      "isConst": true
    },
    {
      "returnType": "const std::string&",
      "name": "bar",
      "args": ["int a", "double b"],
      "isConst": false
    }
  ]
}
```

### `class_gen.py`

```python
import json
from pathlib import Path

from stringtemplate3.language.AngleBracketTemplateLexer import Lexer as AngleLexer
from stringtemplate3 import StringTemplateGroup

# Paths
HERE = Path(__file__).parent
STG_PATH = HERE / "cppclass.stg"
JSON_PATH = HERE / "class_def.json"

# Load group file with the angle-bracket lexer
group = StringTemplateGroup(fileName=str(STG_PATH), lexer=AngleLexer)

# Load JSON
data = json.loads(JSON_PATH.read_text())

# Build method instances
methods = []
for m in data["methods"]:
    mt = group.getInstanceOf("method")
    mt["returnType"] = m["returnType"]
    mt["name"] = m["name"]
    mt["args"] = m["args"]
    mt["isConst"] = m["isConst"]
    methods.append(mt)

# Build class instance
cls = group.getInstanceOf("class")
cls["name"] = data["name"]
cls["methods"] = methods

# Emit result
print(cls)
```

### Run it

```bash
python3 class_gen.py
```

### Expected output

```cpp
class MyClass
{
public:
   int foo(const std::string& monkey) const;
   const std::string& bar(int a, double b);
};
```

---

## Syntax Highlights (angle-bracket)

- **Attribute**: `<name>`
- **Iterator with separator**: `<items; separator=", ">`
- **Conditional**: `<if(flag)>yes<else>no<endif>`
- **Call subtemplate**: set a template as an attribute and use `<sub>` in outer template
- **Nested rendering**: assign a `StringTemplate` (or instance from `group.getInstanceOf`) as an attribute

---

## Troubleshooting

**Symptom:** You see `<name>` literally in output  
**Fix:** Ensure you’re using the **angle-bracket lexer**:
```python
from stringtemplate3.language.AngleBracketTemplateLexer import Lexer as AngleLexer
t = StringTemplate(template="<name>", lexer=AngleLexer)
```

**Symptom:** Iterators don’t expand; separator is ignored  
**Fix:** Same as above—use `AngleLexer`. The `$...$` grammar differs and may not parse angle options.

**Symptom:** `FileNotFoundError` for `.stg`  
**Fix:** Pass a correct path; using `Path` helps:
```python
from pathlib import Path
group = StringTemplateGroup(fileName=str(Path("templates/cppclass.stg")), lexer=AngleLexer)
```

**Symptom:** `ImportError: No module named stringtemplate3`  
**Fix:** Install the package from the repo root:
```bash
python3 -m pip install -e .
# or
sudo python3 -m pip install .
```

**Symptom:** Angle lexer import fails  
**Fix:** Import the **class name** defined in the generated lexer:
```python
from stringtemplate3.language.AngleBracketTemplateLexer import Lexer as AngleLexer
```

**Symptom:** Pip warns about legacy build / missing `pyproject.toml`  
**Fix (optional, for modern builds):** Add a minimal `pyproject.toml`:
```toml
[build-system]
requires = ["setuptools", "wheel"]
build-backend = "setuptools.build_meta"
```

---

## Notes & Best Practices

- Keep templates small, composable, and focused (e.g., separate “method”, “class”, “namespace”).
- Validate your input JSON early; fail fast on missing fields.
- For larger projects, organize:
  ```
  /templates/*.stg
  /schemas/*.json
  /tools/*.py
  /out/...
  ```
- When performance matters, reuse `StringTemplateGroup` and pre-create subtemplates rather than rebuilding them in hot loops.

---

## License & Credits

- Based on the original **StringTemplate 3** concepts.
- Python port maintained here, adapted for angle-bracket usage via `AngleBracketTemplateLexer`.
