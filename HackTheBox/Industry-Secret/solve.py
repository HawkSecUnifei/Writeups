table = "B2yO^?3[1$g5*,JKI4zsowp~HWT(9)ZUtLk\\7\";rxb|RQnP]!G`mD+e'>{Yhc/a0CN8q=}A<vSX&f@i_u6.-E#Vlj:%FdM"
target = bytes.fromhex("f46bf017204bd2629ab18bd177f1661f29b40beb")

swaps = [(2, 5), (0, 6), (1, 3), (3, 5), (2, 4)]
subs = [0x62, 0x02, 0x56, 0xf6, 0x46, 0x0c, 0x99, 0x14, 0x85, 0xab, 0xba]

def encode(c, i):
    c = ord(table[c - 0x21])

    a, b = swaps[i % 5]
    bit_a = (c >> a) & 1
    bit_b = (c >> b) & 1
    c &= ~((1 << a) | (1 << b))
    c |= (bit_a << b) | (bit_b << a)

    return (c - subs[i % 11]) % 256

password = ""
for i in range(20):
    for c in range(0x21, 0x7f):
        if encode(c, i) == target[i]:
            password += chr(c)
            break

print(password)
