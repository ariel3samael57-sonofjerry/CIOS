/**
 * Simple TypeScript linter for AI lang components.
 * Checks for common issues: missing semicolons, console.log usage, and unused variables.
 */
export function lintTS(code: string): string[] {
  const errors: string[] = [];
  const lines = code.split('\n');
  const varDeclRegex = /^(?:\s*)(?:let|const|var)\s+(\w+)\s*=/;
  const usedVars = new Set<string>();
  const declaredVars = new Set<string>();

  // Detect variable declarations
  for (const line of lines) {
    const match = varDeclRegex.exec(line);
    if (match) {
      declaredVars.add(match[1]);
    }
  }

  // Detect usage of declared variables
  for (const line of lines) {
    for (const v of declaredVars) {
      const regex = new RegExp(`\\b${v}\\b`);
      if (regex.test(line)) {
        usedVars.add(v);
      }
    }
  }

  // Report unused variables
  for (const v of declaredVars) {
    if (!usedVars.has(v)) {
      errors.push(`Unused variable '${v}'.`);
    }
  }

  // Check for missing semicolons
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();
    if (line && !line.endsWith(';') && !line.endsWith('{') && !line.endsWith('}') && !line.startsWith('//')) {
      errors.push(`Missing semicolon at line ${i + 1}.`);
    }
  }

  // Check for console.log usage
  for (let i = 0; i < lines.length; i++) {
    if (lines[i].includes('console.log')) {
      errors.push(`console.log usage at line ${i + 1}.`);
    }
  }

  return errors;
}
