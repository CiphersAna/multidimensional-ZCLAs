#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy


def lcr(x, l):
    y = (x << l) & 0xffff
    z = (x >> (16 - l)) & 0xffff
    return y ^ z

def gen_table():
    y = []
    for x in range(0, 65536):
        y.append((lcr(x, 1) & lcr(x, 8)) ^ lcr(x, 2))
    df = "sbox.py"
    f = open(df, "w")
    f.write(r"#!/usr/bin/python" + "\n" + "# -*- coding: UTF-8 -*-" + "\n")
    f.write("sbox = [")
    for i in range(0, len(y)):
        f.write("{}, ".format(y[i]))
        if i % 16 == 15:
            f.write("\n")
    f.write("]")
    f.close()

if __name__ == "__main__":
    gen_table()
