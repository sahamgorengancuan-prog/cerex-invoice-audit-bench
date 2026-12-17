import sys, json
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2])); m = sorted(map(tuple, a + b))
json.dump(m, open(sys.argv[3], "w")); print("exceptions for human review:", len(m))
