# Скрипт для создания файла с ASCII-артом
# Сохранить как: create_ascii.ps1

# Путь к файлу (на Рабочем столе)
$filePath = "$env:USERPROFILE\Desktop\ascii_art.txt"

# ASCII-арт с экранированием $
$asciiArt = @'
             uu$$$$$$$$$$$uu
          uu$$$$$$$$$$$$$$$$$uu
         u$$$$$$$$$$$$$$$$$$$$$u
        u$$$$$$$$$$$$$$$$$$$$$$$u
       u$$$$$$$$$$$$$$$$$$$$$$$$$u
       u$$$$$$*   *$$$*   *$$$$$$u
       *$$$$*      u$u       $$$$*
        $$$u       u$u       u$$$
        $$$u      u$$$u      u$$$
         *$$$$uu$$$   $$$uu$$$$*
          *$$$$$$$*   *$$$$$$$*
            u$$$$$$$u$$$$$$$u
             u$*$*$*$*$*$*$u
  uuu        $$u$ $ $ $ $u$$       uuu
  u$$$$       $$$$$u$u$u$$$       u$$$$
  $$$$$uu      *$$$$$$$$$*     uu$$$$$$
u$$$$$$$$$$$uu    *****    uuuu$$$$$$$$$
$$$$***$$$$$$$$$$uuu   uu$$$$$$$$$***$$$*
 ***      **$$$$$$$$$$$uu **$***
          uuuu **$$$$$$$$$$uuu
 u$$$uuu$$$$$$$$$uu **$$$$$$$$$$$uuu$$$
 $$$$$$$$$$****           **$$$$$$$$$$$*
   *$$$$$*                      **$$$$**
     $$$*                         $$$$*
'@

# Создаем файл
$asciiArt | Out-File -FilePath $filePath -Encoding UTF8

# Открываем файл в блокноте
Start-Process notepad.exe $filePath

Write-Host "Файл создан: $filePath" -ForegroundColor Green
Write-Host "ASCII-арт успешно сохранен!" -ForegroundColor Yellow