export function lintTypeScript(src: string): string[] {
  const errs: string[] = [];
  if (src.includes("any")) errs.push("no any");
  return errs;
}
export function lintTS(src: string): string[] {
  return src.includes('any') ? ['avoid any'] : [];
}
