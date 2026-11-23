const vscode = require('vscode');
const { spawn } = require('child_process');

function activate(context) {
  // Minimal: on open/save of a .seal file, run sealc check and show diagnostics.
  // (Full diagnostics + formatting are available over LSP: `sealc lsp`.)
  const diag = vscode.languages.createDiagnosticCollection('seal');
  context.subscriptions.push(diag);

  function checkDoc(doc) {
    if (doc.languageId !== 'seal') return;
    const sealc = vscode.workspace.getConfiguration('seal').get('sealcPath') || 'sealc';
    const proc = spawn(sealc, ['check', doc.fileName]);
    let err = '';
    proc.stderr.on('data', d => err += d.toString());
    proc.on('close', code => {
      if (code !== 0 && err) {
        const range = new vscode.Range(0, 0, 0, 1);
        diag.set(doc.uri, [new vscode.Diagnostic(range, err.trim(), vscode.DiagnosticSeverity.Error)]);
      } else {
        diag.delete(doc.uri);
      }
    });
  }

  vscode.workspace.onDidOpenTextDocument(checkDoc);
  vscode.workspace.onDidSaveTextDocument(checkDoc);
}
exports.activate = activate;
