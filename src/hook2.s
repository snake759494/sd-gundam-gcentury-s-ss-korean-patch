; 이름 입력: L/R 로 한글 쪽 넘김 (6064470 호출 대체, r4 유지)
nmp:
 mov.l =KEYP,r1
 mov.w @r1,r0
 mov.l =PGV,r2
 mov.l @r2,r3
 mov.l =LMASK,r1
 tst r1,r0
 bt n1
 add #-1,r3
 cmp/pz r3
 bt n2
 bra n2
 mov #4,r3
n1:
 mov.l =RMASK,r1
 tst r1,r0
 bt n9
 add #1,r3
 mov r3,r0
 cmp/eq #5,r0
 bf n2
 mov #0,r3
n2:
 mov.l r3,@r2
 shll r3
 add r2,r3
 mov.w @(4,r3),r0
 mov.l =fill,r1
 jmp @r1
 extu.w r0,r1
n9:
 mov.l =0x6064470,r1
 jmp @r1
 nop
 .pool
