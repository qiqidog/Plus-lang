const vscode = require('vscode');
const path = require('path');
const fs = require('fs');
const os = require('os');
const { spawnSync } = require('child_process');

let outputChannel = null;

function channel() {
  if (!outputChannel) {
    outputChannel = vscode.window.createOutputChannel('PLUS');
  }
  return outputChannel;
}

function cfg() {
  return vscode.workspace.getConfiguration('plus');
}

function findInterpreter() {
  const configured = String(cfg().get('interpreter') || '').trim();
  if (configured && fs.existsSync(configured)) {
    return configured;
  }
  const home = os.homedir();
  const candidates = [
    path.join(home, 'plus', 'plus_run.py'),
    path.join(home, 'PLUS', 'plus_run.py'),
    path.join(home, 'Documents', 'plus', 'plus_run.py')
  ];
  const folders = vscode.workspace.workspaceFolders || [];
  for (const folder of folders) {
    candidates.push(path.join(folder.uri.fsPath, 'plus_run.py'));
  }
  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) {
      return candidate;
    }
  }
  return null;
}

async function activeFile() {
  const editor = vscode.window.activeTextEditor;
  if (!editor) {
    vscode.window.showWarningMessage('先打开一个 .plus 文件再运行。');
    return null;
  }
  if (editor.document.languageId !== 'plus') {
    vscode.window.showWarningMessage('当前文件不是 PLUS 程序（后缀要写成 .plus）。');
    return null;
  }
  if (editor.document.isUntitled) {
    vscode.window.showWarningMessage('先把文件保存成 .plus 再运行。');
    return null;
  }
  if (editor.document.isDirty) {
    await editor.document.save();
  }
  return editor.document.fileName;
}

function pythonCommand() {
  const py = String(cfg().get('pythonPath') || '').trim();
  return py || 'py';
}

async function runFile() {
  const file = await activeFile();
  if (!file) {
    return;
  }
  const interpreter = findInterpreter();
  if (!interpreter) {
    vscode.window.showErrorMessage(
      '找不到 plus_run.py。请在设置里填 plus.interpreter，或把它放到用户目录的 plus 文件夹里。'
    );
    return;
  }
  const quoted = (s) => '"' + s + '"';
  const name = 'PLUS · ' + path.basename(file);
  let terminal = vscode.window.terminals.find((t) => t.name === name);
  if (!terminal) {
    terminal = vscode.window.createTerminal({
      name: name,
      cwd: path.dirname(file),
      shellPath: undefined
    });
  }
  terminal.show(true);
  const command = pythonCommand() + ' ' + quoted(interpreter) + ' ' + quoted(path.basename(file));
  terminal.sendText(command, true);
}

function checkFile() {
  const editor = vscode.window.activeTextEditor;
  if (!editor || editor.document.languageId !== 'plus') {
    vscode.window.showWarningMessage('先打开一个 .plus 文件再检查。');
    return;
  }
  const file = editor.document.fileName;
  const interpreter = findInterpreter();
  if (!interpreter) {
    vscode.window.showErrorMessage(
      '找不到 plus_run.py。请在设置里填 plus.interpreter，或把它放到用户目录的 plus 文件夹里。'
    );
    return;
  }
  if (editor.document.isDirty) {
    editor.document.save();
  }
  const result = spawnSync(pythonCommand(), ['--check', file], {
    cwd: path.dirname(file),
    encoding: 'utf8',
    windowsHide: true
  });
  const ch = channel();
  ch.clear();
  ch.show(true);
  const text = (result.stdout || '') + (result.stderr || '');
  ch.appendLine(text.trim() || '（没有输出）');
  if (result.status === 0) {
    vscode.window.showInformationMessage('PLUS 语法检查通过。');
  } else {
    vscode.window.showErrorMessage('PLUS 语法有问题，去看输出面板。');
  }
}

function activate(context) {
  context.subscriptions.push(
    vscode.commands.registerCommand('plus.run', runFile),
    vscode.commands.registerCommand('plus.check', checkFile)
  );
}

function deactivate() {
  if (outputChannel) {
    outputChannel.dispose();
    outputChannel = null;
  }
}

module.exports = { activate, deactivate };
