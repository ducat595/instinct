/* Artificial addresses for size/link analysis ONLY. Never Garmin addresses. */
ENTRY(arm_research_prepare)
SECTIONS {
 . = 0x01000000;
 .text : { *(.text .text.*) }
 .rodata : { *(.rodata .rodata.*) }
 .apac_layout : { KEEP(*(.apac_layout)) }
 .ARM.extab : { *(.ARM.extab* .gnu.linkonce.armextab.*) }
 .ARM.exidx : { *(.ARM.exidx* .gnu.linkonce.armexidx.*) }
 .data : { *(.data .data.*) }
 .bss (NOLOAD) : { *(.bss .bss.* COMMON) }
}
