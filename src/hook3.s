fill:
 mov.l =TBL,r2
 mov #85,r3
 mov.l =ENDC,r5
f1:
 mov r1,r6
 cmp/hs r5,r1
 bf f2
 mov.l =0x2000,r6
f2:
 mov.w r6,@r2
 add #2,r2
 add #1,r1
 exts.b r1,r0
 cmp/eq #127,r0
 bf f3
 add #1,r1
f3:
 cmp/eq #-3,r0
 bf f4
 add #67,r1
f4:
 dt r3
 bf f1
 mov.l =0x6064470,r1
 jmp @r1
 nop
; 640폭 화면의 콘솔 글자를 원래 폭으로
w2x:
 sts.l pr,@-sp
 mov.l r5,@-sp
 mov.w @(4,r5),r0
 shll r0
 mov.w r0,@(4,r5)
 mov.l =0x605057c,r0
 jsr @r0
 nop
 mov.l @sp+,r5
 mov.w @(4,r5),r0
 shlr r0
 mov.w r0,@(4,r5)
 lds.l @sp+,pr
 rts
 nop
 .pool
