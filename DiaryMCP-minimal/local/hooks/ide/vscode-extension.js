// DiaryMCP v2 – extensão VSCode (placeholder)

const vscode = require('vscode');

function activate(context) {
  const disposable = vscode.commands.registerCommand('diarymcp.captureSession', async () => {
    const terminal = vscode.window.createTerminal('DiaryMCP');
    terminal.sendText('.diary/capture.sh "captura acionada via VSCode"');
    terminal.show();
    vscode.window.showInformationMessage('DiaryMCP: captura iniciada.');
  });

  context.subscriptions.push(disposable);
}

function deactivate() {}

module.exports = {
  activate,
  deactivate,
};
