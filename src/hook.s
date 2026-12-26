; ---- 한글 출력 후크 (선두 0x94~0x9E 2바이트 코드) ----
kidx:
 add #-128,r0
 add #-20,r0
 mov #94,r2
 shll r2
 mulu.w r2,r0
 sts macl,r0
 add r1,r0
 mov #127,r2
 cmp/hi r2,r1
 bf ki1
 add #-1,r0
ki1:
 add #-64,r0
 add #-63,r0
 rts
 nop
; --- 이름 글자 하나 (604fd24 의 호출 대체)
fc14x:
 mov r7,r0
 add #-128,r0
 add #-20,r0
 mov #11,r1
 cmp/hs r1,r0
 bt fc14o
 mov r6,r0
 shll2 r0
 shll2 r0
 mov.l =0x400,r1
 add r1,r0
 shll2 r0
 shll2 r0
 extu.w r0,r0
 bra drawk
 nop
fc14o:
 mov.l =0x604fc14,r1
 jmp @r1
 nop
; --- r4=OT r0=속성 r8=글자 주소(끝나면 뒷바이트) r9=사각형 → r0=진행폭
drawk:
 sts.l pr,@-sp
 mov.l r4,@-sp
 add #-16,sp
 mov r0,r3
 mov.b @r8,r0
 extu.b r0,r0
 add #1,r8
 mov.b @r8,r1
 bsr kidx
 extu.b r1,r1
 mov r0,r4
 mov.w @(4,r9),r0
 cmp/eq #2,r0
 bf dk1
 bsr bigf
 mov r4,r0
 cmp/pz r0
 bf dk1
 mov.l =TEXB,r7
 add r0,r7
 mov.w @(4,r9),r0
 mov.w r0,@(4,sp)
 mov.l =0x0000100c,r0
 mov.l r0,@(8,sp)
 mov #26,r0
 bra dk2
 mov.l r0,@(12,sp)
dk1:
 bsr texn
 mov r4,r0
 mov r0,r7
 mov.w @(4,r9),r0
 shll r0
 mov.w r0,@(4,sp)
 mov.l =0x0000080c,r0
 mov.l r0,@(8,sp)
 mov.w @(4,r9),r0
 shll2 r0
 shll2 r0
 mov.l r0,@(12,sp)
dk2:
 mov.l @(16,sp),r4
 mov.w @r9,r1
 mov.w r1,@sp
 mov.w @(2,r9),r0
 mov.w r0,@(2,sp)
 mov.w @(6,r9),r0
 mov.w r0,@(6,sp)
 mov sp,r5
 mov sp,r6
 add #8,r6
 mov.l r3,@-sp
 mov.l =0x604f1ac,r1
 jsr @r1
 nop
 mov.l @(16,sp),r0
 add #24,sp
 lds.l @sp+,pr
 rts
 nop
; r0=이름 글자 번호 → r0=텍스처 번호(원래 16x16 영문 글꼴 자리도 씀 — ksa 가 대신함)
texn:
 mov.l =TEX,r1
 rts
 add r1,r0
; r0=글자 번호 → r0=큰 글자 번호 또는 -1
bigf:
 mov.l =BIGT,r1
 mov r0,r2
 shll8 r2
bg1:
 mov.w @r1+,r0
 cmp/pz r0
 bf bg2
 shll8 r0
 cmp/eq r0,r2
 bf bg1
 mov r1,r0
 mov.l =BIGT+2,r1
 sub r1,r0
 shlr r0
bg2:
 rts
 nop
; --- 고정폭판(604fd98/604fe74)의 604f1ac 대체
fixx:
 mov.b @r8,r0
 extu.b r0,r0
 add #-128,r0
 add #-20,r0
 mov #11,r1
 cmp/hs r1,r0
 bt fixo
 mov.l @sp,r0
 sts.l pr,@-sp
 bsr drawk
 nop
 mov r0,r2
 mov.w @(4,r9),r0
 shll2 r0
 sub r0,r2
 shll r0
 sub r0,r2
 mov.w @r9,r1
 add r2,r1
 mov.w r1,@r9
 lds.l @sp+,pr
 rts
 nop
fixo:
 mov.l =0x604f1ac,r1
 jmp @r1
 nop
; --- 폭 계산 604fba0(배율, 문자열)
wid:
 sts.l pr,@-sp
 mov #0,r3
 exts.w r4,r4
 mov.l =0x609a80a,r7
wi1:
 mov.b @r5+,r0
 extu.b r0,r0
 tst r0,r0
 bt wie
 mov r0,r1
 add #-128,r1
 add #-20,r1
 mov #11,r2
 cmp/hs r2,r1
 bt win
 mov.b @r5,r1
 tst r1,r1
 bt win
 mov r0,r6
 mov r4,r0
 cmp/eq #2,r0
 bf wik
 mov.b @r5,r1
 extu.b r1,r1
 bsr kidx
 mov r6,r0
 bsr bigf
 nop
 cmp/pz r0
 bf wik
 add #1,r5
 bra wi1
 add #26,r3
wik:
 add #1,r5
 bra wia
 mov #16,r1
win:
 mov r0,r1
 shll2 r0
 add #2,r0
 mov.b @(r0,r7),r6
 extu.b r6,r6
 add #34,r1
 extu.b r1,r1
 mov #1,r2
 cmp/hi r2,r1
 bf wid1
 mov r6,r1
 add #1,r1
wia:
 mul.l r4,r1
 sts macl,r1
 bra wi1
 add r1,r3
wid1:
 mul.l r4,r6
 sts macl,r1
 shlr2 r1
 add r4,r1
 bra wi1
 add r1,r3
wie:
 lds.l @sp+,pr
 rts
 exts.w r3,r0
 .pool
; --- 8x8 소형 (604f9bc 용 / 전투 HUD 용)
fbx:
 mov.l =0x604f838,r3
 bra sm
 nop
;--- 전투 화면 오른쪽 이름의 폭(r5=글 → r6): 한글은 2바이트에 8점
hwid:
 mov #0,r6
hw1:
 mov.b @r5+,r0
 extu.b r0,r0
 tst r0,r0
 bt hwe
 mov r0,r7
 add #-128,r0
 add #-20,r0
 mov #11,r2
 cmp/hs r2,r0
 bt hw2
 add #1,r5
 bra hw1
 add #8,r6
hw2:
 mov r7,r0
 add #-48,r0
 mov #10,r2
 cmp/hs r2,r0
 bt hw3
 mov.l =0x6096828,r1
 shll2 r0
 add r1,r0
 mov.b @r0,r0
 extu.b r0,r0
 bra hw1
 add r0,r6
hw3:
 mov r7,r0
 add #34,r0
 extu.b r0,r0
 mov #2,r2
 cmp/hs r2,r0
 bt hw4
 bra hw1
 add #1,r6
hw4:
 mov.l =0x6097d20,r1
 mov r7,r0
 shll2 r0
 shll r0
 add r1,r0
 mov.w @r0,r0
 bra hw1
 add r0,r6
hwe:
 rts
 exts.w r6,r6
 .pool
hudx:
 mov.l =0x601867c,r3
 mov.l =0x22a,r1
 bra sm2
 nop
sm:
 mov.l =0x362,r1
sm2:
 mov r7,r0
 add #-128,r0
 add #-20,r0
 mov #11,r2
 cmp/hs r2,r0
 bt smo
 sts.l pr,@-sp
 mov.l r3,@-sp
 mov.l r4,@-sp
 mov.l r5,@-sp
 mov.l r6,@-sp
 mov r1,r6
 mov r7,r0
 mov.b @r8+,r1
 bsr kidx
 extu.b r1,r1
 bsr slot
 mov r6,r1
 mov r0,r7
 mov.l @sp+,r6
 mov.l @sp+,r5
 mov.l @sp+,r4
 mov.l @sp+,r3
 lds.l @sp+,pr
smo:
 jmp @r3
 nop
; r0=글자 번호 r1=텍스처 기준 → r0=빌려 쓴 1바이트 코드
slot:
 mov.l =CACHE,r2
 mov #0,r3
 mov r0,r4
 add #1,r4
sl1:
 mov.w @r2+,r0
 cmp/eq r4,r0
 bt hit
 add #1,r3
 mov r3,r0
 cmp/eq #NS,r0
 bf sl1
 mov.w @r2,r0
 mov r0,r3
 add #1,r0
 cmp/eq #NS,r0
 bf sl2
 mov #0,r0
sl2:
 mov.w r0,@r2
 mov.l =CACHE,r2
 mov r3,r0
 shll r0
 mov.w r4,@(r0,r2)
hit:
 mov r3,r5
 add #83,r5
 add #83,r5
 add r5,r1
 shll2 r1
 mov.l =0x6098808,r2
 add r2,r1
 mov.l @r1,r6
 mov.l =0x25c10000,r2
 add r2,r6
 mov r4,r0
 add #-1,r0
 shll2 r0
 shll r0
 mov.l =F8,r2
 add r0,r2
 mov.l r8,@-sp
 mov.l r9,@-sp
 mov.l r10,@-sp
 mov #8,r4
 mov #0,r7
 mov.b @r2+,r3
 extu.b r3,r3
row:
 mov r4,r0
 cmp/eq #1,r0
 mov #0,r9
 bt nn
 mov.b @r2+,r9
 extu.b r9,r9
nn:
 mov r7,r8
 or r3,r8
 or r9,r8
 mov r8,r0
 shll r0
 mov r8,r10
 shlr r10
 or r0,r8
 or r10,r8
 mov #0,r1
 mov #8,r10
bit:
 shll2 r1
 shll2 r1
 mov r3,r0
 tst #0x80,r0
 bf one
 mov r8,r0
 tst #0x80,r0
 bt zz
 bra zz
 add #14,r1
one:
 add #1,r1
zz:
 shll r3
 shll r8
 dt r10
 bf bit
 mov.l r1,@r6
 add #4,r6
 shlr8 r3
 mov r3,r7
 mov r9,r3
 dt r4
 bf row
 mov.l @sp+,r10
 mov.l @sp+,r9
 mov.l @sp+,r8
 rts
 mov r5,r0
 .pool
; --- 격납고·공장 간판: MS/WS DOCK·FACTORY 를 한 글자씩 찍던 것을 한글 이름 글꼴로
sgn:
 mov.l =0x606f554,r1
 mov r4,r0
 sub r1,r0
 cmp/eq #0,r0
 bt sg1
 cmp/eq #16,r0
 bt sg1
 cmp/eq #48,r0
 bf sg9
sg1:
 mov sp,r1
 add #4,r1
 mov.l @r1,r0
 mov #0,r1
 cmp/eq #70,r0
 bf sg2
 mov #24,r1
sg2:
 mov r7,r0
 cmp/eq #77,r0
 bt sg3
 add #12,r1
sg3:
 mov.l =SIGN,r7
 add r1,r7
 mov.l =SIGF,r4
sg9:
 mov.l =0x606d7e8,r1
 jmp @r1
 nop
 .pool
SIGN:
 .word G00,G01,G02,G03,G04,G05,G10,G11,G12,G13,G14,G15,G20,G21,G22,G23,G24,G25,G30,G31,G32,G33,G34,G35
SIGF:
 .word 0xc25,0x5300
; --- 지도 정보 풍선(606d7e8 의 %S / %s)의 이름을 8x8 소형으로
kpS:
 sts pr,r0
 mov.l =0x606da66,r1
 cmp/eq r1,r0
 bf kp1
 mov.l =0x60dc644,r1
 mov.w @r1,r1
 mov r5,r0
 add #-128,r0
 add #-20,r0
 mov #11,r2
 cmp/hs r2,r0
 bt ksa
 tst r1,r1
 bf kbig
 mov r5,r0
 mov.b @r8+,r1
kp0:
 sts.l pr,@-sp
 mov.l r4,@-sp
 bsr kidx
 extu.b r1,r1
 mov.l =0x362,r1
 bsr slot
 nop
 mov r0,r5
 mov.l @sp+,r4
 lds.l @sp+,pr
kp1:
 mov.l =0x60bb630,r1
 mov r10,r0
 sub r1,r0
 mov #127,r2
 cmp/hs r2,r0
 bf kpb
 mov r8,r0
 sub r1,r0
 cmp/hs r2,r0
 bt kpn
kpb:
 mov.l =0x60dc644,r1
 mov.w @r1,r1
 bra ks1
 mov #6,r6
kpn:
 mov.l =0x606dc74,r3
 jmp @r3
 nop
; (kp1: 안내창 0x60bb630 의 소형 문장부호·숫자는 한글 아래줄에 맞춤)
; 큰 이름(%B%S) 속 영문·숫자: 소형 글꼴로, 한글과 아래줄 맞춤
ksa:
 tst r1,r1
 bt kp1
 mov #5,r6
ks1:
 sts.l pr,@-sp
 mov.l r1,@-sp
 mov.l r4,@-sp
 mov.l r6,@-sp
 mov.l =0x60dc644,r2
 mov #0,r0
 mov.w r0,@r2
 mov.w @(2,r4),r0
 add r6,r0
 mov.l =0x606dc74,r3
 jsr @r3
 mov.w r0,@(2,r4)
 mov.l @sp+,r6
 mov.l @sp+,r4
 mov.w @(2,r4),r0
 sub r6,r0
 mov.w r0,@(2,r4)
 mov.l @sp+,r1
 mov.l =0x60dc644,r2
 mov.w r1,@r2
 lds.l @sp+,pr
 rts
 nop
; 큰 이름 속 한글: 1바이트 코드 A5 를 8x12 이름 글자에 잠깐 이어서 그림
kbig:
 sts.l pr,@-sp
 mov.l r1,@-sp
 mov.l r4,@-sp
 mov r5,r0
 mov.b @r8+,r1
 bsr kidx
 extu.b r1,r1
 mov r0,r7
 add #1,r7
 mov.l =TEXS,r1
 mov.l @r1,r2
 mov.l =0x25c10000,r1
 add r1,r2
 mov r2,r4
 mov.l =128,r1
 mov #NSB,r3
kb1:
 mov.l @(60,r2),r0
 cmp/eq r7,r0
 bt kbh
 add r1,r2
 dt r3
 bf kb1
 mov.l @(56,r4),r0
 mov #NSB,r1
 cmp/hs r1,r0
 bf kb2
 mov #0,r0
kb2:
 mov r0,r2
 add #1,r0
 mov.l r0,@(56,r4)
 shll8 r2
 shlr r2
 add r4,r2
 mov.l r7,@(60,r2)
 mov r7,r3
 add #-1,r3
 mov r3,r0
 shll r3
 add r0,r3
 shll2 r3
 mov.l =F12,r0
 add r0,r3
 mov r2,r1
 mov #12,r7
kbr:
 mov.b @r3+,r0
 shll8 r0
 shll16 r0
 mov #8,r5
 mov #0,r4
kbb:
 shll2 r4
 shll2 r4
 shll r0
 movt r6
 or r6,r4
 dt r5
 bf kbb
 mov.l r4,@r1
 add #4,r1
 dt r7
 bf kbr
kbh:
 mov.l =0x25c10000,r1
 sub r1,r2
 mov.l =TEXK,r3
 mov.l r2,@r3
 mov.l @sp+,r4
 mov.l @sp+,r1
 lds.l @sp+,pr
 mov.l =0xa5,r5
 bra ks1
 mov #2,r6
 .pool
kps:
 mov.l =0x6065bc0,r0
 mov r10,r1
 sub r0,r1
 mov #30,r0
 cmp/hs r0,r1
 bt kp2
 mov.b @r5+,r0
 extu.b r0,r0
 bra kp0
 mov.b @r5,r1
kp2:
 mov.l =0x606df98,r3
 jmp @r3
 nop
 .pool
; --- 콘솔 글(605057c) 진행폭: 반칸 글자는 16칸 그림을 그대로 그리고 8칸만 나아감
advh:
 mov #0,r3
 mov.l =0x60c3304,r1
 mov.w @r1,r1
 tst r1,r1
 bt ad1
 mov #2,r3
ad1:
 mov.b @r8,r0
 extu.b r0,r0
 add #-128,r0
 cmp/eq #20,r0
 bf ad2
 mov.b @(1,r8),r0
 mov #127,r1
 extu.b r0,r0
 cmp/hs r1,r0
 bt ad2
 mov #8,r0
 mov.b r0,@r11
ad2:
 rts
 nop
 .pool
; --- 소형 폭 604fb24(문자열)
widb:
 mov #0,r3
wb1:
 mov.b @r4+,r0
 extu.b r0,r0
 tst r0,r0
 bt wbe
 mov r0,r1
 add #-128,r1
 add #-20,r1
 mov #11,r2
 cmp/hs r2,r1
 bt wbn
 add #1,r4
 bra wb1
 add #8,r3
wbn:
 mov r0,r1
 add #-48,r1
 mov #9,r2
 cmp/hi r2,r1
 bt wbt
 shll2 r1
 mov.l =0x60a093e,r2
 add r2,r1
 mov.b @r1,r1
 bra wba
 extu.b r1,r1
wbt:
 shll2 r0
 shll r0
 mov.l =0x6097d20,r2
 mov.w @(r0,r2),r1
wba:
 bra wb1
 add r1,r3
wbe:
 rts
 mov r3,r0
; --- 시나리오 글: 반칸 문자는 x 를 8 되돌림
scx:
 sts.l pr,@-sp
 mov.l r5,@-sp
 mov.l r7,@-sp
 mov.l =0x6050444,r1
 jsr @r1
 nop
 mov.l @sp+,r7
 mov.l @sp+,r5
 lds.l @sp+,pr
 mov r0,r3
 mov.b @r7,r0
 extu.b r0,r0
 add #-128,r0
 cmp/eq #20,r0
 bf sco
 mov.b @(1,r7),r0
 extu.b r0,r0
 mov #126,r1
 cmp/hi r1,r0
 bt sco
 mov.w @(4,r5),r0
 shll2 r0
 shll r0
 mov.w @r5,r1
 sub r0,r1
 mov.w r1,@r5
sco:
 rts
 mov r3,r0
; --- 글꼴 적재 (605e5d8 에서 jmp)
load:
 mov.l r8,@-sp
 mov.l r9,@-sp
 mov.l r10,@-sp
 mov.l r11,@-sp
 mov.l =MAGP,r1
 mov.l @r1,r1
 mov.l =MAGIC,r2
 cmp/eq r1,r2
 bt have
 mov.l =0x60a24f0,r4
 mov.l =0x6042b74,r1
 jsr @r1
 nop
 mov.l =0x60a2504,r4
 mov #7,r5
 mov.l =F12,r6
 mov.l =0x2000,r7
 mov.l =0x6042c24,r1
 jsr @r1
 nop
have:
 mov.l =0x60990a4,r1
 mov.l @r1,r8
 mov.l =F12,r9
 mov.l =N12,r10
 mov.l =TEXA,r2
 mov.l =0x25c10000,r11
lg:
 mov.l r8,@r2
 add #4,r2
 mov r11,r1
 add r8,r1
 mov #12,r3
lr:
 mov.b @r9+,r0
 shll8 r0
 shll16 r0
 mov #8,r5
 mov #0,r4
lb:
 shll2 r4
 shll2 r4
 shll r0
 movt r6
 or r6,r4
 dt r5
 bf lb
 mov.l r4,@r1
 add #4,r1
 dt r3
 bf lr
 add #48,r8
 add #-1,r10
 mov r10,r0
 cmp/eq #NX,r0
 bf lx
 mov.l =EXT,r9
lx:
 tst r10,r10
 bf lg
; 색·군·특 한 글자 코드 (16x13)
 mov.l =SPEC,r10
sp1:
 mov.w @r10+,r0
 tst r0,r0
 bt spe
 shll2 r0
 mov.l =0x6098808,r1
 mov.l r8,@(r0,r1)
 mov.w @r10+,r9
 mov.l =F12,r1
 add r1,r9
 mov r11,r1
 add r8,r1
 mov #12,r3
s2:
 mov.b @r9+,r0
 shll8 r0
 shll16 r0
 mov #2,r7
s3:
 mov #4,r5
 mov #0,r4
s4:
 shll8 r4
 shll r0
 bf s5
 add #17,r4
s5:
 dt r5
 bf s4
 mov.l r4,@r1
 add #4,r1
 dt r7
 bf s3
 dt r3
 bf s2
 mov #0,r4
 mov.l r4,@r1
 mov.l r4,@(4,r1)
 mov #104,r0
 add r0,r8
 bra sp1
 nop
spe:
; 큰 글자(12x12, 16칸 텍스처)
 mov.l =0x60dc678,r9
 mov.l @r9,r9
 mov.l =0x60a24f0,r4
 mov.l =0x6042b74,r1
 jsr @r1
 nop
 mov.l =0x60a2504,r4
 mov #11,r5
 mov r9,r6
 mov.l =0x1000,r7
 mov.l =0x6042c24,r1
 jsr @r1
 nop
 mov.l =TEXBA,r2
 mov #NBIG,r10
b1:
 mov.l r8,@r2
 add #4,r2
 mov r11,r1
 add r8,r1
 mov #24,r3
b2:
 mov.b @r9+,r0
 shll8 r0
 shll16 r0
 mov #8,r5
 mov #0,r4
b3:
 shll2 r4
 shll2 r4
 shll r0
 movt r6
 or r6,r4
 dt r5
 bf b3
 mov.l r4,@r1
 add #4,r1
 dt r3
 bf b2
 add #96,r8
 dt r10
 bf b1
 mov.l =0x6099298,r1
 add #-20,r2
 mov #4,r3
b4:
 mov.l @r2+,r0
 mov.l r0,@r1
 add #4,r1
 dt r3
 bf b4
 mov.l =CACHE,r1
 mov #29,r2
 mov #0,r0
s6:
 mov.l r0,@r1
 add #4,r1
 dt r2
 bf s6
 mov.l @sp+,r11
 mov.l @sp+,r10
 mov.l @sp+,r9
 mov.l @sp+,r8
 mov.l =0x13fc,r0
 mov.l @(r0,r14),r0
 cmp/eq #2,r0
 bf l2
 mov.l =0x605e5e6,r2
 jmp @r2
 mov #0,r1
l2:
 mov.l =0x605e74e,r2
 jmp @r2
 mov #0,r1
 .pool
SPEC:
 .word 0x23f,S0,0x240,S1,0x241,S2,0x242,S3,0x23a,S4,0x29f,S5,0,0
