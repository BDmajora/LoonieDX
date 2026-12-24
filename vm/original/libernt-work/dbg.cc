md x:\w
copy %R%\*.* x:\w
copy %R%\list.txt x:\w
cd /d x:\w
trun.exe list.txt %R%\out 60
copy x:\w\d*.txt %R%\out
