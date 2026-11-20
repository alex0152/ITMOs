cd lab0
ls -p mismagius 2>/tmp/s536509_script44_error | grep -v "/" | sort -r
echo "Файл с ошибками доступа:"
cat /tmp/s536509_script44_error
