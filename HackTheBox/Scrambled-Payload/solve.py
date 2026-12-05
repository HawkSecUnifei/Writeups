import re
import base64

vbs = open("payload.vbs").read()

code = base64.b64decode(re.search(r'A\.text = "(.+?)"', vbs)[1]).decode()

script = ""
for n, nums, op, k in re.findall(r"to (\d+):d=d\+Chr\(\(Array\(([\d,]+)\)\(i\)(\+|\*|xor )(\d+)\)mod 256\)", code):
    k = int(k)
    for x in map(int, nums.split(",")):
        if op == "+":
            script += chr((x + k) % 256)
        elif op == "*":
            script += chr((x * k) % 256)
        else:
            script += chr(x ^ k)

script = re.sub(r"Chr\(\((\d+)\*(\d+)\)mod 256\)", lambda m: '"' + chr(int(m[1]) * int(m[2]) % 256) + '"', script)
script = re.sub(r"Chr\((\d+)\)", lambda m: '"' + chr(int(m[1])) + '"', script)
script = script.replace('"&"', "")

regexes = [re.findall(r"\[(.+?)\]", p) for p in re.findall(r'Pattern="\^(\[.+?)\$"', script)]
b64 = ""
for a, b, c in zip(*regexes):
    b64 += (set(a) & set(b) & set(c)).pop()

print(base64.b64decode(b64).decode())
