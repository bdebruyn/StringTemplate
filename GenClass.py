from stringtemplate3.language.AngleBracketTemplateLexer import Lexer as AngleLexer
from stringtemplate3 import StringTemplateGroup

group = StringTemplateGroup(fileName="cppclass.stg", lexer=AngleLexer)

method1 = group.getInstanceOf("method")
method1["returnType"] = "int"
method1["name"] = "foo"
method1["args"] = ["const std::string& monkey"]
method1["isConst"] = True

method2 = group.getInstanceOf("method")
method2["returnType"] = "const std::string&"
method2["name"] = "bar"
method2["args"] = ["int a", "double b"]
method2["isConst"] = False

cls = group.getInstanceOf("class")
cls["name"] = "MyClass"
cls["methods"] = [method1, method2]

print(cls)

