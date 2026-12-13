export function lintTS(src: string): string[] {
  const errs: string[] = [];
  if (!src.includes('export')) errs.push('missing export');
  if (src.includes('any')) errs.push('no any');
  return errs;
}
