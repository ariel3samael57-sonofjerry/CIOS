export function lintTS(src: string): string[] {
  return src.includes('any') ? ['avoid any'] : [];
}
