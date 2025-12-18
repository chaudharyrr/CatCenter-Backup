Catalyst Center Backup Delete Script


Create a virtual environment using
>python3 -m venv myvenv

Then source this

>source myvenv/bin/activate

Add packages that are listed in requirements.txt

>pip install -r requirements.txt

In the config file add details of Cat Center that you want to run backup delete on

Provide the value of RETAIN_TIME_DAYS in number of days

BACKUP_TAG is where you can provide the string to match in Backup file. Use of this would requirem uncommenting a section in delet_backup.py file that deal with this

Use the following to run the script

>python3 delete_backup.py


Create a logs directory in the dir where you run this script
