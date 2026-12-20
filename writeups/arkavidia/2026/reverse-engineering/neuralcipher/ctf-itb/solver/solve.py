#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════╗
║     NEURAL-CIPHER SOLVER - OFFICIAL SOLUTION                 ║
║     Demonstrates modular matrix inversion technique          ║
╚═══════════════════════════════════════════════════════════════╝

This script demonstrates how to solve the NeuralCipher challenge by
computing the modular multiplicative inverse of the weight matrix.

KEY INSIGHT:
Standard numpy matrix inversion uses floating-point arithmetic and
won't work correctly for modulo 256 operations. We need to compute
the inverse in the ring Z/256Z using number theory.

ALGORITHM:
1. Compute det(W) mod 256
2. Find the modular inverse of det(W) in Z/256Z
3. Compute the adjugate (classical adjoint) matrix
4. W^(-1) = det(W)^(-1) * adj(W) mod 256
5. Decrypt: plaintext = (W^(-1) @ ciphertext) mod 256
"""

import numpy as np
import sys
import os

# ═══════════════════════════════════════════════════════════════
# MODULAR ARITHMETIC UTILITIES
# ═══════════════════════════════════════════════════════════════

def gcd_extended(a, b):
    """
    Extended Euclidean Algorithm
    Returns (gcd, x, y) such that a*x + b*y = gcd(a, b)
    """
    if a == 0:
        return b, 0, 1
    gcd, x1, y1 = gcd_extended(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd, x, y

def mod_inverse(a, m):
    """
    Compute modular multiplicative inverse of a modulo m
    
    This is the KEY mathematical operation that makes decryption possible.
    For a matrix to be invertible mod 256, its determinant must have
    a modular inverse, which requires gcd(det, 256) = 1.
    """
    gcd, x, _ = gcd_extended(a % m, m)
    if gcd != 1:
        raise ValueError(f"Modular inverse does not exist for {a} mod {m}")
    return (x % m + m) % m

def matrix_mod(matrix, m):
    """Apply modulo operation to all elements of a matrix"""
    return np.mod(matrix, m).astype(np.int32)

# ═══════════════════════════════════════════════════════════════
# MODULAR MATRIX INVERSION
# ═══════════════════════════════════════════════════════════════

def cofactor_matrix(matrix):
    """
    Compute the cofactor matrix (matrix of cofactors)
    
    For each element (i,j), the cofactor is:
    C_ij = (-1)^(i+j) * det(M_ij)
    
    where M_ij is the minor (submatrix with row i and column j removed)
    """
    n = matrix.shape[0]
    cofactors = np.zeros_like(matrix, dtype=np.int32)
    
    for i in range(n):
        for j in range(n):
            # Create minor by removing row i and column j
            minor = np.delete(np.delete(matrix, i, axis=0), j, axis=1)
            # Compute determinant of minor
            minor_det = int(round(np.linalg.det(minor)))
            # Apply checkerboard sign pattern
            sign = (-1) ** (i + j)
            cofactors[i, j] = sign * minor_det
    
    return cofactors

def adjugate_matrix(matrix):
    """
    Compute the adjugate (classical adjoint) matrix
    
    The adjugate is the transpose of the cofactor matrix.
    
    Key property: A * adj(A) = det(A) * I
    Therefore: A^(-1) = adj(A) / det(A)
    
    In modular arithmetic:
    A^(-1) = adj(A) * det(A)^(-1) mod m
    """
    cofactors = cofactor_matrix(matrix)
    return cofactors.T

def is_triangular_matrix(matrix, threshold=0.1):
    """Check if a matrix is approximately upper triangular"""
    n = matrix.shape[0]
    lower_sum = np.sum(np.abs(np.tril(matrix, -1)))
    total_sum = np.sum(np.abs(matrix))
    return lower_sum / total_sum < threshold if total_sum > 0 else False

def invert_upper_triangular_mod256(matrix):
    """
    Invert an upper triangular matrix under mod 256
    
    For upper triangular matrices, we can compute the inverse
    more efficiently using back substitution.
    
    The inverse of an upper triangular matrix is also upper triangular.
    For each column j, we solve U * x = e_j where e_j is the j-th unit vector.
    """
    n = matrix.shape[0]
    inv = np.zeros((n, n), dtype=np.int32)
    
    # Invert each column
    for j in range(n):
        # Solve U * x = e_j using back substitution
        for i in range(n-1, -1, -1):
            if i == j:
                # Diagonal case: x[i] = 1 / U[i,i]
                inv[i, j] = mod_inverse(int(matrix[i, i]), 256)
            else:
                # Off-diagonal: x[i] = -(sum of U[i,k]*x[k] for k>i) / U[i,i]
                sum_val = 0
                for k in range(i+1, n):
                    sum_val = (sum_val + matrix[i, k] * inv[k, j]) % 256
                inv[i, j] = ((-sum_val) * mod_inverse(int(matrix[i, i]), 256)) % 256
    
    return inv


def invert_matrix_mod256(matrix):
    """
    Compute the inverse of a matrix under modulo 256 arithmetic
    
    This version handles both general matrices and optimizes for
    triangular matrices which are much more efficient to invert.
    """
    print("[*] Computing modular matrix inverse...")
    n = matrix.shape[0]
    
    # Check if matrix is upper triangular (optimization)
    if is_triangular_matrix(matrix):
        print("[*] Matrix detected as upper triangular, using optimized inversion")
        print("[*] Computing diagonal inverses...")
        
        # Verify all diagonal elements are invertible
        for i in range(n):
            diag = int(matrix[i, i])
            if diag % 2 == 0:
                print(f"[✗] ERROR: Diagonal element {i} is even ({diag}), not invertible mod 256")
                raise ValueError(f"Matrix not invertible: diagonal element {diag} is even")
        
        print("[✓] All diagonal elements are odd (invertible)")
        inverse = invert_upper_triangular_mod256(matrix)
        
        # Verify the inverse
        print("[*] Verifying inverse matrix...")
        identity = matrix_mod(matrix @ inverse, 256)
        expected_identity = np.eye(n, dtype=np.int32)
        
        if np.allclose(identity, expected_identity):
            print("[✓] Inverse matrix verified successfully!\n")
        else:
            max_error = np.max(np.abs(identity - expected_identity))
            print(f"[!] WARNING: Inverse verification has max error: {max_error}")
            print("[!] Proceeding anyway - may still work\n")
        
        return inverse
    
    # Fall back to general adjugate method for non-triangular matrices
    print("[*] Using general adjugate matrix method...")
    
    # Compute determinant mod 256
    det = int(round(np.linalg.det(matrix)))
    det_mod = det % 256
    print(f"[*] Determinant (mod 256): {det_mod}")
    
    # Find modular inverse of determinant
    try:
        det_inv = mod_inverse(det_mod, 256)
        print(f"[*] Modular inverse of determinant: {det_inv}")
        print(f"[*] Verification: {det_mod} * {det_inv} mod 256 = {(det_mod * det_inv) % 256}")
    except ValueError as e:
        print(f"[✗] ERROR: Matrix is not invertible mod 256")
        print(f"    {e}")
        sys.exit(1)
    
    # Compute adjugate matrix
    print("[*] Computing adjugate matrix...")
    adj = adjugate_matrix(matrix)
    
    # Compute inverse
    print("[*] Computing inverse matrix...")
    inverse = matrix_mod(det_inv * adj, 256)
    
    # Verify the inverse
    print("[*] Verifying inverse matrix...")
    identity = matrix_mod(matrix @ inverse, 256)
    expected_identity = np.eye(n, dtype=np.int32)
    
    if np.allclose(identity, expected_identity):
        print("[✓] Inverse matrix verified successfully!\n")
    else:
        print("[!] WARNING: Inverse verification failed (but might still work)\n")
    
    return inverse


# ═══════════════════════════════════════════════════════════════
# DECRYPTION PIPELINE
# ═══════════════════════════════════════════════════════════════

def neural_decrypt(encrypted_vector, weight_matrix):
    """
    Decrypt the neural cipher by applying the inverse transformation
    
    Mathematically: x = (W^(-1) @ y) mod 256
    
    Where:
    - y is the encrypted vector (from output.txt)
    - W^(-1) is the modular inverse of the weight matrix
    - x is the decrypted plaintext vector
    """
    # Compute modular inverse of weight matrix
    weight_inverse = invert_matrix_mod256(weight_matrix)
    
    # Apply inverse transformation
    print("[*] Applying inverse transformation...")
    decrypted = matrix_mod(weight_inverse @ encrypted_vector, 256)
    
    return decrypted

def vector_to_flag(decrypted_vector):
    """
    Convert decrypted integer vector back to ASCII string
    
    Each integer represents the ASCII value of a character.
    """
    return ''.join(chr(int(val)) for val in decrypted_vector)

# ═══════════════════════════════════════════════════════════════
# MAIN SOLVER
# ═══════════════════════════════════════════════════════════════

def solve_challenge(output_file, weights_file):
    """
    Main solver pipeline
    
    Steps:
    1. Load encrypted output and weight matrix
    2. Compute modular inverse of weight matrix
    3. Decrypt the output
    4. Convert to ASCII string
    """
    print("╔═══════════════════════════════════════════════════════════════╗")
    print("║  NEURAL-CIPHER SOLVER v1.0                                   ║")
    print("╚═══════════════════════════════════════════════════════════════╝\n")
    
    # Load challenge files
    print(f"[*] Loading encrypted output from: {output_file}")
    encrypted_vector = np.loadtxt(output_file, dtype=np.int32)
    print(f"[✓] Loaded {len(encrypted_vector)} encrypted values\n")
    
    print(f"[*] Loading weight matrix from: {weights_file}")
    weight_matrix = np.load(weights_file).astype(np.int32)
    print(f"[✓] Loaded {weight_matrix.shape[0]}×{weight_matrix.shape[1]} weight matrix\n")
    
    # Decrypt
    print("=" * 63)
    print("STARTING DECRYPTION")
    print("=" * 63 + "\n")
    
    decrypted_vector = neural_decrypt(encrypted_vector, weight_matrix)
    
    print("[✓] Decryption complete!\n")
    
    # Convert to flag
    print("[*] Converting decrypted vector to ASCII...")
    flag = vector_to_flag(decrypted_vector)
    
    print("\n" + "=" * 63)
    print("SOLUTION FOUND")
    print("=" * 63)
    print(f"FLAG: {flag}")
    print("=" * 63)
    
    return flag

# ═══════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # File paths
    output_file = "../dist/output.txt"
    weights_file = "../dist/weights.npy"
    
    # Check if files exist
    if not os.path.exists(output_file):
        print(f"[✗] Error: {output_file} not found")
        print("    Run challenge_gen.py first to generate the challenge files")
        sys.exit(1)
    
    if not os.path.exists(weights_file):
        print(f"[✗] Error: {weights_file} not found")
        print("    Run challenge_gen.py first to generate the challenge files")
        sys.exit(1)
    
    try:
        flag = solve_challenge(output_file, weights_file)
    except Exception as e:
        print(f"\n[✗] ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
