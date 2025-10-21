from stringtemplate3.language.AngleBracketTemplateLexer import Lexer as AngleLexer
from stringtemplate3 import StringTemplate

class AngleTemplate(StringTemplate):
    def __init__(self, template=None, group=None, **kwargs):
        super().__init__(template=template, group=group, lexer=AngleLexer, **kwargs)

# Test
t = AngleTemplate(template="<name>")
t["name"] = "Bill"
print(t)

