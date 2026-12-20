.set noreorder
.set noat
.text
.globl _start
_start:
 addiu $sp,$sp,-32
 lui $t0,0x4845
 ori $t0,$t0,0x4c4c
 sw $t0,0($sp)
 lui $t0,0x4f4b
 ori $t0,$t0,0x0a00
 sw $t0,4($sp)
 addiu $a0,$zero,1
 addiu $a1,$sp,0
 addiu $a2,$zero,7
 addiu $v0,$zero,4004
 syscall
 addiu $a0,$zero,0
 addiu $v0,$zero,4001
 syscall
