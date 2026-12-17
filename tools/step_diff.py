import sys, json; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from audit_lib import line_exceptions
e = line_exceptions(sys.argv[1]); json.dump(e, open(sys.argv[2], "w")); print("line-level exceptions:", len(e))
