#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy
import subprocess

def hex2binstr(x, length):
    binstr = "0bin"
    for i in range(0, length):
        binstr += str((x >> (length - 1 - i)) & 0x1)
    return binstr

def sbox_single(x, y, g):
    statement = []

    size = 4
    sbox = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]

    for i in range(0, len(sbox)):
        var = []
        for j in range(0, size):
            if ((i >> j) & 0x1) == 1:
                var.append(x[j])
        for j in range(0, size):
            if ((sbox[i] >> j) & 0x1) == 1:
                var.append(y[j])

        if len(var) == 1:
            tmp = var[0]
        else:
            tmp = "BVXOR({}, {})".format(var[0], var[1])
            for j in range(2, len(var)):
                tmp = "BVXOR({}, {})".format(tmp, var[j])
        statement.append("{} = {}".format(g[i], tmp))

    tmp = ", ".join(["0bin0000@{}".format(v) for v in g])
    statement.append("BVGT(BVXOR(BVPLUS(5, {}), 0bin01000), 0bin00000)".format(tmp))
    return statement

def sbox_layer(x, y, g):
    statement = []
    for i in range(0, 16):
        statement += sbox_single(x[4 * i : (4 * i + 4)], y[4 * i : (4 * i + 4)], g[16 * i : (16 * i + 16)])
    return statement

def pbox_layer(x):
    perm = [0, 16, 32, 48, 1, 17, 33, 49, 2, 18, 34, 50, 3, 19, 35, 51, \
        4, 20, 36, 52, 5, 21, 37, 53, 6, 22, 38, 54, 7, 23, 39, 55, \
        8, 24, 40, 56, 9, 25, 41, 57, 10, 26, 42, 58, 11, 27, 43, 59, \
        12, 28, 44, 60, 13, 29, 45, 61, 14, 30, 46, 62, 15, 31, 47, 63]
    y = ["" for i in range(0, 64)]
    for i in range(0, 64):
        y[i] = x[perm[i]]
    return y

def var_declare(var_name, r, var_len):
    return ["{}_{}_{}".format(var_name, r, i) for i in range(0, var_len)]

def header(all_var):
    statement = ""
    for var in all_var:
        substatement = ", ".join(var)
        statement += "{} : BITVECTOR(1);\n".format(substatement)
    return statement

def trailer():
    return "QUERY(FALSE);\nCOUNTEREXAMPLE;"

def set_mask(x, alpha):
    statement = []
    for i in range(0, len(x)):
        statement.append("{} = 0bin{}".format(x[i], alpha[i]))
    return statement

def set_value(d, b, bmask):
    di = d
    statement = []
    for j in range(0, len(di)):
        if bmask[j] == 1:
            statement.append("{} = 0bin{}".format(di[j], b[j]))
    orv = 0
    for j in range(0, len(di)):
        if bmask[j] == 1:
            orv = orv | (b[j])
    var = []
    for j in range(0, len(di)):
        if bmask[j] == 0:
            var.append(di[j])
    var.append("0bin{}".format(orv))
    if len(var) > 1:
        statement.append("({}) = 0bin1".format(" | ".join(var)))
    return statement

def body(r_begin, r_end, bv, ev, bmask, emask):
    statement = []
    all_var = []

    b_var = []
    e_var = []

    x = var_declare("x", r_begin, 64)
    all_var.append(copy.deepcopy(x))
    b_var = copy.deepcopy(x)

    for r in range(r_begin, r_end):

        g = var_declare("g", r, 256)
        all_var.append(copy.deepcopy(g))

        x1 = var_declare("x", r + 1, 64)
        all_var.append(copy.deepcopy(x1))

        if r == (r_end - 1):
            px1 = x1
        else:
            px1 = pbox_layer(x1)
        statement += sbox_layer(x, px1, g)

        x = copy.deepcopy(x1)

    e_var = copy.deepcopy(x)

    statement += set_value(b_var, bv, bmask)
    statement += set_value(e_var, ev, emask)

    return statement, all_var

def build_model(r_begin, r_end, b, e, bmask, emask):
    statement = ""

    bst, all_var = body(r_begin, r_end, b, e, bmask, emask)

    statement += header(all_var)
    for st in bst:
        statement += "ASSERT({});\n".format(st)
    statement += trailer()
    return statement

def build_model2file(r_begin, r_end, b, e, bmask, emask, solve_file):
    statement = build_model(r_begin, r_end, b, e, bmask, emask)

    f = open(solve_file, "w")
    f.write(statement)
    f.close()

################################################################

def verify_sbox(x, y):
    xx = (x[3] << 3) ^ (x[2] << 2) ^ (x[1] << 1) ^ (x[0] << 0)
    yy = (y[3] << 3) ^ (y[2] << 2) ^ (y[1] << 1) ^ (y[0] << 0)

    sbox = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]

    return True if sbox[xx] == yy else False

def verify_sbox_layer(x, y):
    flag = True
    for i in range(0, 16):
        if not verify_sbox(x[(4 * i) : (4 * i + 4)], y[(4 * i) : (4 * i + 4)]):
            flag = False
            break
    return flag

def verify_sbox_layer_mfold(x, y, m):
    flag = True
    for i in range(0, m):
        if not verify_sbox_layer(x[i], y[i]):
            flag = False
            break
    return flag

def verify_xor_layer(x, k, y):
    for i in range(0, len(x)):
        if (y[i] != (x[i] ^ k[i])):
            return False
    return True

def verify_xor_layer_mfold(x, k, y, m):
    flag = True
    for i in range(0, m):
        if not verify_xor_layer(x[i], k[i], y[i]):
            flag = False
            break
    return flag

def verify_pbox(x):
    pbox = [0, 16, 32, 48, 1, 17, 33, 49, 2, 18, 34, 50, 3, 19, 35, 51, \
        4, 20, 36, 52, 5, 21, 37, 53, 6, 22, 38, 54, 7, 23, 39, 55, \
        8, 24, 40, 56, 9, 25, 41, 57, 10, 26, 42, 58, 11, 27, 43, 59, \
        12, 28, 44, 60, 13, 29, 45, 61, 14, 30, 46, 62, 15, 31, 47, 63]
    y = [0 for i in range(0, 64)]
    for i in range(0, 64):
        y[i] = x[pbox[i]]
    return y

def verify_pbox_mfold(x, m):
    y = []
    for i in range(0, m):
        y.append(verify_pbox(x[i]))
    return y

def get_dict(res):
    tmp = res.split(" );\n")
    tmp = tmp[ : -1]
    value_dict = dict()
    for t in tmp:
        t = t.replace("ASSERT( ", "")
        x0, x1 = t.split(" = 0b")
        value_dict[x0] = int(x1)
    return value_dict

def get_value(var, value_dict):
    x = [[0 for i in range(0, len(var[0]))] for m in range(0, len(var))]
    for m in range(0, len(var)):
        for i in range(0, len(var[0])):
            x[m][i] = value_dict[var[m][i]]
    return x

def verify_solution(res, r_begin, r_end):
    value_dict = get_dict(res)
    m = 2

    x = get_value(var_declare_mfold("x", r_begin, 64, m), value_dict)

    for r in range(r_begin, r_end):
        k = get_value(var_declare_mfold("k", r, 64, m), value_dict)
        y = get_value(var_declare_mfold("y", r, 64, m), value_dict)
        flag = verify_xor_layer_mfold(x, k, y, m)
        assert(flag)

        x1 = get_value(var_declare_mfold("x", r + 1, 64, m), value_dict)
        px1 = verify_pbox_mfold(x1, m)
        flag = verify_sbox_layer_mfold(y, px1, m)
        assert(flag)
        x = copy.deepcopy(x1)

    k = get_value(var_declare_mfold("k", r_end, 64, m), value_dict)
    y = get_value(var_declare_mfold("y", r_end, 64, m), value_dict)
    flag = verify_xor_layer_mfold(x, k, y, m)
    assert(flag)

    print("verify pass")

################################################################

def call_solver(thread_num, solve_file, r_begin, r_end):
    stp_parameters = ["stp", "--CVC", "--cryptominisat", "--thread", str(thread_num), solve_file]
    res = subprocess.check_output(stp_parameters)
    res = res.replace("\r", "")[0:-1]
    #print(res)
    #if (res != "Valid."):
    #    verify_solution(res, r_begin, r_end)
    return True if res == "Valid." else False
