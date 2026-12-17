import sys, json; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from audit_lib import total_exceptions
e = total_exceptions(sys.argv[1]); json.dump(e, open(sys.argv[2], "w")); print("total check:", "MISMATCH" if e else "ok")
