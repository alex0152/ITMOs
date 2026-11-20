cd lab0
ls -p -R mismagius 2>/tmp/s536509_script45_error | grep -v "/" | sort
echo "Файл с ошибками доступа:"
cat /tmp/s536509_script45_error
