from log_setup import log_setup
import dnac_restapi_lib
import time
import logging
import os
from dnac_config import DNAC_IP, DNAC_PORT, DNAC_USER, DNAC_PASSWORD, RETAIN_TIME_DAYS,BACKUP_TAG, LOG_FILE, DEBUG_LEVEL

def days_to_seconds(days):
    seconds = days*24*60*60
    return seconds

def main():
    log_setup(DEBUG_LEVEL, LOG_FILE, False)
    #if os.environ.get('DNAC_PASSWORD'):
    #    dnac_password = os.environ.get('DNAC_PASSWORD')
    #else:
    #    dnac_password = DNAC_PASSWORD
    #dnac = dnac_restapi_lib.rest_api_lib(DNAC_IP, DNAC_PORT, DNAC_USER, dnac_password)
    dnac = dnac_restapi_lib.rest_api_lib(DNAC_IP, DNAC_PORT, DNAC_USER, DNAC_PASSWORD)
    bkp_info = dnac.get_backup_info()
    retain_time_days = RETAIN_TIME_DAYS
    retain_time_sec = days_to_seconds(retain_time_days)
    logging.info(f'retain_time_sec: {retain_time_sec}')
    current_time = time.time()
    logging.info(f'current_time: {current_time}')
    chk_point = current_time - retain_time_sec
    logging.info(f'chk_point: {chk_point}')
    logging.info(f'Backup Activity:')
    # Use the backup TAG to delete files. Read tag from config here
    #backup_tag = BACKUP_TAG
    
    # If desired to delete files based on a certain tag, then use the following loop
    #for bkp_item in bkp_info:
    #    if backup_tag in bkp_item['description']:
    #        logging.info(f'Remove backup : {bkp_item["backup_id"]} which was stored as {backup_tag}')
    #        dnac.delete_backup(bkp_item['backup_id'])
    #dnac.logout()
    
    for bkp_item in bkp_info:
        logging.info(f'Backup ID: {bkp_item["backup_id"]}, Start Time: {bkp_item["start_timestamp"]}, End Time: {bkp_item["end_timestamp"]}, Status: {bkp_item["status"]}')
        if bkp_item['end_timestamp'] < chk_point:
            logging.info(f'delete backup_id: {bkp_item["backup_id"]}')
            dnac.delete_backup(bkp_item['backup_id'])
    dnac.logout()

if __name__ == '__main__':
    main()