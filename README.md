Catalyst Center Backup Delete Script


Create a virtual environment using
>python3 -m venv myvenv
>source myvenv/bin/activate

In the config file add details of Cat Center that you want to run backup delete on

Provide the value of RETAIN_TIME_DAYS in number of days

BACKUP_TAG is where you can provide the string to match in Backup file. Use of this would requirem uncommenting a section in dnac_backup.py file that deal with this

