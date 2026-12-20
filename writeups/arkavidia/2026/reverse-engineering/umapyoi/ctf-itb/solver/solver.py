import gdb
import os

# --- Configuration ---
BINARY_NAME = "./umapyoi"
BREAKPOINT_ADDR = "0x405385" 
TOTAL_LENGTH = 34 # obtained through looking at the decompiled binary
INPUT_FILE = "input.txt"

def solve():  
    gdb.execute("file " + BINARY_NAME)
    gdb.execute("set pagination off")
    gdb.execute("set confirm off")
    
    # Breakpoint at the call
    gdb.execute(f"break *{BREAKPOINT_ADDR}")
    
    known_flag = ""

    for i in range(TOTAL_LENGTH):
        # 1. Construct payload
        # Pad with 'a' to match expected length
        current_padding = "a" * (TOTAL_LENGTH - len(known_flag))
        payload = known_flag + current_padding
        
        with open(INPUT_FILE, "w") as f:
            f.write(payload)
        
        # 2. Run
        gdb.execute(f"run < {INPUT_FILE}")

        # 3. Skip checks for characters we already know
        # If known_flag is "fla", we skip breakpoints 3 times (for f, l, a)
        # to stop at the 4th check.
        if len(known_flag) > 0:
            gdb.execute(f"continue {len(known_flag)}")

        # 4. Execute the comparison function
        gdb.execute("nexti")

        # 5. Read the MEMORY pointed to by RAX
        # The previous script failed here because it read the pointer, not the data.
        try:
            # Cast RAX to a char pointer and dereference it
            val = gdb.parse_and_eval("*(char*)$rax")
            found_char = chr(int(val))
            
            # Sanity check: If we get a null byte or weird char, warn the user
            if found_char == '\x00':
                print(f"[!] Warning: Read null byte at index {i}. Pointer might be invalid.")
            
            known_flag += found_char
            print(f"[+] Position {i+1}/{TOTAL_LENGTH} | Found: '{found_char}' | Flag: {known_flag}")

        except Exception as e:
            print(f"[-] Error reading memory: {e}")
            break

        finally:
            if os.path.exists(INPUT_FILE):
                os.remove(INPUT_FILE)

    print("-------------------------")
    print(f"FINAL FLAG: {known_flag}")
    print("-------------------------")
    gdb.execute("quit")

solve()