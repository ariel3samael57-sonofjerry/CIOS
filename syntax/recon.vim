" Recon syntax highlighting
if exists("b:current_syntax")
  finish
endif
syn keyword reconKeyword recon if else while
syn match reconNumber "\<\d\+\>"
syn region reconString start='"' end='"'
hi def link reconKeyword Keyword
hi def link reconNumber Number
hi def link reconString String
let b:current_syntax = "recon"
