from pwn import *
import z3

# --- CONFIGURATION ---
BINARY = './him'
GLOBAL_KEY = 0x55

# --- OPCODES ---
OP_PUSH_VAL     = 0x48 # H
OP_PUSH_INPUT   = 0x49 # I
OP_ADD          = 0x55 # U
OP_XOR          = 0x52 # R
OP_CHECK        = 0x41 # A
OP_MANGLE       = 0x6D # m
OP_TRAVERSE     = 0x69 # i
OP_TIME_BOMB    = 0x68 # h
OP_NOP          = 0x61 # a
OP_MORPH        = 0x74 # t
OP_EXIT         = 0x65 # e

def extract_data():
    print(f"[*] Loading Binary: {BINARY}")
    context.log_level = 'error'
    elf = ELF(BINARY)
    
    try:
        raw_bytes = elf.read(elf.symbols['bytecode'], 1024)
        bytecode = [b ^ GLOBAL_KEY for b in raw_bytes]
    except KeyError:
        print("[-] Error: Could not find 'bytecode'.")
        exit(1)
        
    try:
        reward_len_bytes = elf.read(elf.symbols['reward_len'], 4)
        reward_len = struct.unpack('<I', reward_len_bytes)[0]
        print(f"[*] Detected Reward Length: {reward_len} bytes")
        
        reward_blob = elf.read(elf.symbols['reward'], reward_len)
        reward_ints = list(reward_blob)
    except KeyError:
        print("[-] Error: Could not find 'reward' symbols.")
        exit(1)

    return bytecode, reward_ints

def parse_constraints(code):
    constraints = []
    current_input_idx = 0
    ip = 0
    
    while ip < len(code):
        op = code[ip]
        if op == OP_EXIT: break
        elif op == OP_PUSH_INPUT:
            current_input_idx = code[ip+1]; ip += 2
        elif op == OP_CHECK:
            target = code[ip+1]
            constraints.append({'index': current_input_idx, 'type': 'EQ', 'value': target})
            ip += 2
        elif op == OP_MANGLE:
            target = code[ip+1]
            constraints.append({'index': current_input_idx, 'type': 'MANGLE', 'value': target})
            ip += 2
        elif op == OP_TRAVERSE:
            key = code[ip+1]; target = key ^ 3
            constraints.append({'index': current_input_idx, 'type': 'EQ', 'value': target})
            ip += 2
        elif op == OP_MORPH:
            count = code[ip+1]; key = code[ip+2]
            for k in range(count): code[ip + 3 + k] ^= key
            ip += 3
        elif op == OP_TIME_BOMB:
            key = 0xCC
            for k in range(4): code[ip + 1 + k] ^= key
            ip += 1
        elif op == OP_NOP: ip += 1
        else:
            if op == OP_PUSH_VAL: ip += 2
            elif op == OP_ADD: ip += 1
            elif op == OP_XOR: ip += 1
            else: ip += 1
            
    return constraints

def solve_z3(constraints, reward_blob):
    print(f"[*] Extracting Constraints from {len(constraints)} VM ops...")
    
    max_idx = max(c['index'] for c in constraints)
    flag_len = max_idx + 1
    
    solver = z3.Solver()
    flag_chars = [z3.BitVec(f"c_{i}", 8) for i in range(flag_len)]
    
    for c in flag_chars:
        solver.add(c >= 32, c <= 126)
        
    encoded_vars = []
    key = z3.BitVecVal(0xA7, 8)
    for i in range(flag_len):
        val = flag_chars[i]
        enc = (val ^ key) + (i * 13) 
        encoded_vars.append(enc)
        key = (key * 7) ^ enc

    for c in constraints:
        idx = c['index']
        val = c['value']
        ev = encoded_vars[idx]
        
        if c['type'] == 'EQ':
            solver.add(ev == val)
        elif c['type'] == 'MANGLE':
            res = ((ev + 13) * 3) ^ 0x55
            solver.add(res == val)

    print(f"[*] Applying Heuristic: {len(reward_blob)} bytes must be Printable ASCII...")
    
    for i in range(len(reward_blob)):
        encrypted_byte = reward_blob[i]
        decryption_key = encoded_vars[i % flag_len]
        decrypted_char = decryption_key ^ encrypted_byte
        
        solver.add(
            z3.Or(
                z3.And(decrypted_char >= 32, decrypted_char <= 126),
                decrypted_char == 10,
                decrypted_char == 13,
                decrypted_char == 9
            )
        )

    print("[*] Solving...")
    if solver.check() == z3.sat:
        model = solver.model()
        result = "".join([chr(model[flag_chars[i]].as_long()) for i in range(flag_len)])
        print(f"\n[+] FLAG FOUND: {result}\n")
    else:
        print("[-] Unsatisfiable.")

if __name__ == "__main__":
    bytecode, reward_blob = extract_data()
    cons = parse_constraints(bytecode)
    solve_z3(cons, reward_blob)