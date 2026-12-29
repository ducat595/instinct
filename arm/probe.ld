/* Research-only link. RESEARCH_BASE is not an approved flash allocation. */
ENTRY(apac_face_cycle)
SECTIONS {
 . = DEFINED(RESEARCH_BASE) ? RESEARCH_BASE : 0x01000000;
 .text : { KEEP(*(.text.apac_blit_stock_inset)) *(.text .text.*) }
 .rodata : { *(.rodata .rodata.*) }
 .apac_layout : { KEEP(*(.apac_layout)) }
 .ARM.extab : { *(.ARM.extab* .gnu.linkonce.armextab.*) }
 .ARM.exidx : { *(.ARM.exidx* .gnu.linkonce.armexidx.*) }
 .data : { *(.data .data.*) }
 .bss (NOLOAD) : { *(.bss .bss.* COMMON) }
}
