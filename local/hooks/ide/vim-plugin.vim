" DiaryMCP v2 – plugin simples para NeoVim/Vim

command! DiaryCapture call DiaryMCPCapture()

function! DiaryMCPCapture()
  echo "DiaryMCP: executando captura..."
  let cmd = '.diary/capture.sh "captura via Vim"'
  call system(cmd)
  echo "DiaryMCP: captura concluída"
endfunction
