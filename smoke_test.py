#!/usr/bin/env python3
import struct
from typing import Optional
import xml.etree.ElementTree as ET
import pypcode

LANGDIR = 'data/languages'
LANG_ID = 'RISCV:LE:32:XuanTie'

def make_context() -> pypcode.Context:
    tree = ET.parse(f'{LANGDIR}/riscv.ldefs')
    ldef = next(l for l in tree.getroot().findall('language') if l.get('id') == LANG_ID)
    lang = pypcode.ArchLanguage(LANGDIR, ldef)
    return pypcode.Context(lang)

def maybe_shifted(value: Optional[int], shift: Optional[int] = None) -> int:
    if value is None:
        return 0
    assert shift is not None
    return value << shift

def encode(
    const: int,
    *,
    rd: Optional[int] = None,
    rd1: Optional[int] = None,
    rd2: Optional[int] = None,
    rs1: Optional[int] = None,
    rs2: Optional[int] = None,
    fs1: Optional[int] = None,
    imm2024: Optional[int] = None,
    imm2025: Optional[int] = None,
    imm2526: Optional[int] = None,
    imm2631: Optional[int] = None,
) -> bytes:
    word = (
        const
        | maybe_shifted(rd, 7)
        | maybe_shifted(rd1, 7)
        | maybe_shifted(rd2, 20)
        | maybe_shifted(rs1, 15)
        | maybe_shifted(rs2, 20)
        | maybe_shifted(fs1, 15)
        | maybe_shifted(imm2024, 20)
        | maybe_shifted(imm2025, 20)
        | maybe_shifted(imm2526, 25)
        | maybe_shifted(imm2631, 26)
    )
    return struct.pack('<I', word)

def disasm(ctx: pypcode.Context, data, label):
    try:
        dx = ctx.disassemble(data, max_instructions=1)
        ins = dx.instructions[0]
        got = f'{ins.mnem} {ins.body}'.rstrip()
    except:
        got = None
    correct = (label == got)
    status = 'Pass' if correct else (
        f'Fail ({'failed to disassemble' if got is None else f'got \'{got}\''})'
    )
    print(f' - {label:24} : {status}')

ctx = make_context()

print('T-Head RISC-V Smoke Tests:')
print('# XTheadCmo')
disasm(ctx, encode(0b00000000000100000000000000001011), 'th.dcache.call')
disasm(ctx, encode(0b00000000001100000000000000001011), 'th.dcache.ciall')
disasm(ctx, encode(0b00000000001000000000000000001011), 'th.dcache.iall')
disasm(ctx, encode(0b00000010100100000000000000001011, rs1=10), 'th.dcache.cpa a0')
disasm(ctx, encode(0b00000010101100000000000000001011, rs1=10), 'th.dcache.cipa a0')
disasm(ctx, encode(0b00000010101000000000000000001011, rs1=10), 'th.dcache.ipa a0')
disasm(ctx, encode(0b00000010010100000000000000001011, rs1=10), 'th.dcache.cva a0')
disasm(ctx, encode(0b00000010011100000000000000001011, rs1=10), 'th.dcache.civa a0')
disasm(ctx, encode(0b00000010011000000000000000001011, rs1=10), 'th.dcache.iva a0')
disasm(ctx, encode(0b00000010000100000000000000001011, rs1=10), 'th.dcache.csw a0')
disasm(ctx, encode(0b00000010001100000000000000001011, rs1=10), 'th.dcache.cisw a0')
disasm(ctx, encode(0b00000010001000000000000000001011, rs1=10), 'th.dcache.isw a0')
disasm(ctx, encode(0b00000010100000000000000000001011, rs1=10), 'th.dcache.cpal1 a0')
disasm(ctx, encode(0b00000010010000000000000000001011, rs1=10), 'th.dcache.cval1 a0')
disasm(ctx, encode(0b00000001000000000000000000001011), 'th.icache.iall')
disasm(ctx, encode(0b00000001000100000000000000001011), 'th.icache.ialls')
disasm(ctx, encode(0b00000011100000000000000000001011, rs1=10), 'th.icache.ipa a0')
disasm(ctx, encode(0b00000011000000000000000000001011, rs1=10), 'th.icache.iva a0')
disasm(ctx, encode(0b00000001010100000000000000001011), 'th.l2cache.call')
disasm(ctx, encode(0b00000001011100000000000000001011), 'th.l2cache.ciall')
disasm(ctx, encode(0b00000001011000000000000000001011), 'th.l2cache.iall')
print('# XTheadSync')
disasm(ctx, encode(0b00000100000000000000000000001011, rs1=10, rs2=11), 'th.sfence.vmas a0,a1')
disasm(ctx, encode(0b00000001100000000000000000001011), 'th.sync')
disasm(ctx, encode(0b00000001100100000000000000001011), 'th.sync.s')
disasm(ctx, encode(0b00000001101000000000000000001011), 'th.sync.i')
disasm(ctx, encode(0b00000001101100000000000000001011), 'th.sync.is')
print('# XTheadBa')
disasm(ctx, encode(0b00000000000000000001000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.addsl a0,a1,a2,0x3')
print('# XTheadBb')
disasm(ctx, encode(0b00010000000000000001000000001011, rd=10, rs1=11, imm2025=12), 'th.srri a0,a1,0xc')
disasm(ctx, encode(0b00010100000000000001000000001011, rd=10, rs1=11, imm2024=12), 'th.srriw a0,a1,0xc')
disasm(ctx, encode(0b00000000000000000010000000001011, rd=10, rs1=11, imm2025=12, imm2631=13), 'th.ext a0,a1,0xd,0xc')
disasm(ctx, encode(0b00000000000000000011000000001011, rd=10, rs1=11, imm2025=12, imm2631=13), 'th.extu a0,a1,0xd,0xc')
disasm(ctx, encode(0b10000100000000000001000000001011, rd=10, rs1=11), 'th.ff0 a0,a1')
disasm(ctx, encode(0b10000110000000000001000000001011, rd=10, rs1=11), 'th.ff1 a0,a1')
disasm(ctx, encode(0b10000010000000000001000000001011, rd=10, rs1=11), 'th.rev a0,a1')
disasm(ctx, encode(0b10010000000000000001000000001011, rd=10, rs1=11), 'th.revw a0,a1')
disasm(ctx, encode(0b10000000000000000001000000001011, rd=10, rs1=11), 'th.tstnbz a0,a1')
print('# XTheadBs')
disasm(ctx, encode(0b10001000000000000001000000001011, rd=10, rs1=11, imm2025=12), 'th.tst a0,a1,0xc')
print('# XTheadCondMov')
disasm(ctx, encode(0b01000000000000000001000000001011, rd=10, rs1=11, rs2=12), 'th.mveqz a0,a1,a2')
disasm(ctx, encode(0b01000010000000000001000000001011, rd=10, rs1=11, rs2=12), 'th.mvnez a0,a1,a2')
print('# XTheadMemIdx')
disasm(ctx, encode(0b00011000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lbia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b00001000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lbib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b10011000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lbuia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b10001000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lbuib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b00111000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lhia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b00101000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lhib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b10111000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lhuia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b10101000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lhuib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b01011000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lwia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b01001000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lwib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b11011000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lwuia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b11001000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.lwuib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b01111000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.ldia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b01101000000000000100000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.ldib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b00011000000000000101000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.sbia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b00001000000000000101000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.sbib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b00111000000000000101000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.shia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b00101000000000000101000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.shib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b01011000000000000101000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.swia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b01001000000000000101000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.swib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b01111000000000000101000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.sdia a0,(a1),0xc,0x3')
disasm(ctx, encode(0b01101000000000000101000000001011, rd=10, rs1=11, imm2024=12, imm2526=3), 'th.sdib a0,(a1),0xc,0x3')
disasm(ctx, encode(0b00000000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lrb a0,a1,a2,0x3')
disasm(ctx, encode(0b10000000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lrbu a0,a1,a2,0x3')
disasm(ctx, encode(0b00100000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lrh a0,a1,a2,0x3')
disasm(ctx, encode(0b10100000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lrhu a0,a1,a2,0x3')
disasm(ctx, encode(0b01000000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lrw a0,a1,a2,0x3')
disasm(ctx, encode(0b11000000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lrwu a0,a1,a2,0x3')
disasm(ctx, encode(0b01100000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lrd a0,a1,a2,0x3')
disasm(ctx, encode(0b00000000000000000101000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.srb a0,a1,a2,0x3')
disasm(ctx, encode(0b00100000000000000101000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.srh a0,a1,a2,0x3')
disasm(ctx, encode(0b01000000000000000101000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.srw a0,a1,a2,0x3')
disasm(ctx, encode(0b01100000000000000101000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.srd a0,a1,a2,0x3')
disasm(ctx, encode(0b00010000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lurb a0,a1,a2,0x3')
disasm(ctx, encode(0b10010000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lurbu a0,a1,a2,0x3')
disasm(ctx, encode(0b00110000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lurh a0,a1,a2,0x3')
disasm(ctx, encode(0b10110000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lurhu a0,a1,a2,0x3')
disasm(ctx, encode(0b01010000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lurw a0,a1,a2,0x3')
disasm(ctx, encode(0b11010000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lurwu a0,a1,a2,0x3')
disasm(ctx, encode(0b01110000000000000100000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.lurd a0,a1,a2,0x3')
disasm(ctx, encode(0b00010000000000000101000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.surb a0,a1,a2,0x3')
disasm(ctx, encode(0b00110000000000000101000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.surh a0,a1,a2,0x3')
disasm(ctx, encode(0b01010000000000000101000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.surw a0,a1,a2,0x3')
disasm(ctx, encode(0b01110000000000000101000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.surd a0,a1,a2,0x3')
print('# XTheadMemPair')
disasm(ctx, encode(0b11111000000000000100000000001011, rd1=10, rs1=11, rd2=12, imm2526=3), 'th.ldd a0,a2,(a1),0x3,4')
disasm(ctx, encode(0b11100000000000000100000000001011, rd1=10, rs1=11, rd2=12, imm2526=3), 'th.lwd a0,a2,(a1),0x3,3')
disasm(ctx, encode(0b11110000000000000100000000001011, rd1=10, rs1=11, rd2=12, imm2526=3), 'th.lwud a0,a2,(a1),0x3,3')
disasm(ctx, encode(0b11111000000000000101000000001011, rd1=10, rs1=11, rd2=12, imm2526=3), 'th.sdd a0,a2,(a1),0x3,4')
disasm(ctx, encode(0b11100000000000000101000000001011, rd1=10, rs1=11, rd2=12, imm2526=3), 'th.swd a0,a2,(a1),0x3,3')
print('# XTheadFMemIdx')
disasm(ctx, encode(0b01100000000000000110000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.flrd a0,a1,a2,0x3')
disasm(ctx, encode(0b01000000000000000110000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.flrw a0,a1,a2,0x3')
disasm(ctx, encode(0b01110000000000000110000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.flurd a0,a1,a2,0x3')
disasm(ctx, encode(0b01010000000000000110000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.flurw a0,a1,a2,0x3')
disasm(ctx, encode(0b01100000000000000111000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.fsrd a0,a1,a2,0x3')
disasm(ctx, encode(0b01000000000000000111000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.fsrw a0,a1,a2,0x3')
disasm(ctx, encode(0b01110000000000000111000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.fsurd a0,a1,a2,0x3')
disasm(ctx, encode(0b01010000000000000111000000001011, rd=10, rs1=11, rs2=12, imm2526=3), 'th.fsurw a0,a1,a2,0x3')
print('# XTheadMac')
disasm(ctx, encode(0b00100000000000000001000000001011, rd=10, rs1=11, rs2=12), 'th.mula a0,a1,a2')
disasm(ctx, encode(0b00101000000000000001000000001011, rd=10, rs1=11, rs2=12), 'th.mulah a0,a1,a2')
disasm(ctx, encode(0b00100100000000000001000000001011, rd=10, rs1=11, rs2=12), 'th.mulaw a0,a1,a2')
disasm(ctx, encode(0b00100010000000000001000000001011, rd=10, rs1=11, rs2=12), 'th.muls a0,a1,a2')
disasm(ctx, encode(0b00101010000000000001000000001011, rd=10, rs1=11, rs2=12), 'th.mulsh a0,a1,a2')
disasm(ctx, encode(0b00100110000000000001000000001011, rd=10, rs1=11, rs2=12), 'th.mulsw a0,a1,a2')
print('# XTheadFmv')
disasm(ctx, encode(0b11000000000000000001000000001011, rd=10, fs1=11), 'th.fmv.x.hw a0,fs1')
disasm(ctx, encode(0b10100000000000000001000000001011, rd=10, fs1=11), 'th.fmv.hw.x a0,fs1')
print('# XTheadInt')
disasm(ctx, encode(0b00000000010000000000000000001011), 'th.ipush')
disasm(ctx, encode(0b00000000010100000000000000001011), 'th.ipop')
