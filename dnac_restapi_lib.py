"""
DNAC Discovery Script.
Copyright (c) 2021 Cisco and/or its affiliates.
This software is licensed to you under the terms of the Cisco Sample
Code License, Version 1.1 (the "License"). You may obtain a copy of the
License at
               https://developer.cisco.com/docs/licenses
All use of the material herein must be in accordance with the terms of
the License. All rights not expressly granted by the License are
reserved. Unless required by applicable law or agreed to separately in
writing, software distributed under the License is distributed on an "AS
IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express
or implied.
"""

__author__ = "Phithakkit Phasuk"
__email__ = "phphasuk@cisco.com"
__version__ = "0.1.1"
__copyright__ = "Copyright (c) 2021 Cisco and/or its affiliates."
__license__ = "Cisco Sample Code License, Version 1.1"


import urllib3
import requests
import json
from requests.auth import HTTPBasicAuth
from urllib3.exceptions import InsecureRequestWarning
import logging
import time


class rest_api_lib:
    def __init__(self, dnac_ip, dnac_port, username, password):
        urllib3.disable_warnings(InsecureRequestWarning)  # disable insecure https warnings
        self.dnac_ip = dnac_ip
        self.dnac_port = dnac_port
        self.username = username
        self.password = password
        self.token = self.get_token()


    def get_token(self):
        url = 'https://%s:%s/dna/system/api/v1/auth/token'%(self.dnac_ip, self.dnac_port)
        #url = 'https://%s/dna/system/api/v1/auth/token'%(self.dnac_ip)
        auth = HTTPBasicAuth(self.username, self.password)
        headers = {'content-type' : 'application/json'}
        try:
            response = requests.post(url, auth=auth, headers=headers, verify=False)
            response.raise_for_status()
            token = response.json()['Token']
            logging.info('Got Token from DNAC')
            logging.debug(f'Token: {token}')
            return token
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()

    def logout(self):
        """Logout from dnac"""
        headers = {'Content-Type': 'application/x-www-form-urlencoded', 'X-XSRF-TOKEN': self.token}
        url = "https://%s:%s/logout?nocache"%(self.dnac_ip, self.dnac_port)
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            logging.info(f'Logout from DNAC successful')
            logging.debug(f'Logout from DNAC successful response: {response}')
            return
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()

    def get_task_info(self, tid):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/task/{tid}"
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            info = response.json()['response']
            logging.info(f'Got Task Info for: {tid}')
            logging.debug(f'Take Info: {info}')
            return info
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def get_discovery_info(self, did):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/discovery/{did}"
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            info = response.json()['response']
            logging.info(f'Got Discovery Info for: {did}')
            logging.debug(f'Take Info: {info}')
            return info
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def get_discovery_result(self, did):
        headers = { 'x-auth-token': self.token,
                    'content-type': 'application/json' }
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/discovery/{did}/network-device"
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            info = response.json()['response']
            logging.info(f'Got Discovery Result for: {did}')
            logging.debug(f'Take Info: {info}')
            return info
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def delete_alldiscovery(self):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/discovery"
        try:
            response = requests.delete(url, headers=headers, verify=False)
            response.raise_for_status()
            logging.info(f'Delete all discovery tasks complete.')
            return
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def add_discovery_node(self, node_info):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        mount_point = 'dna/intent/api/v1/discovery'
        url = "https://%s:%s/%s"%(self.dnac_ip, self.dnac_port, mount_point)
        payload = { "cdpLevel": 1,
                    "lldpLevel": 1,
                    "discoveryType": "SINGLE",
                    "protocolOrder": "ssh,telnet", }
        for key, value in node_info.items():
            if 'List' in key and key != "ipAddressList":
                payload[key] = [value]
            else:
                payload[key] = value
        logging.info(f'Adding discovery task for: {node_info["ipAddressList"]}')
        logging.debug(f'Adding discovery task payload: {payload}')
        try:
            response = requests.post(url=url, headers=headers, data=json.dumps(payload), verify=False)
            response.raise_for_status()
            info = response.json()['response']
            logging.info(f'Adding discovery task done for: {node_info["ipAddressList"]}')
            logging.debug(f'Adding discovery ta: {info}')
            return info['taskId']
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def get_siteid_by_name(self, site_name):
        headers = { 'x-auth-token': self.token,
                    'content-type': 'application/json' }
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/site?name=" + site_name
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            info = response.json()['response']
            logging.info(f'Got Site ID for: {site_name}')
            logging.debug(f'info: {info}')
            return info[0]['id']
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def get_count_discovery(self):
        headers = { 'x-auth-token': self.token,
                    'content-type': 'application/json' }
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/discovery/count"
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            info = response.json()['response']
            logging.info(f'Got count of all discovery jobs')
            return info
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def get_all_discovery_jobs(self, num):
        recordsToReturn = num
        headers = { 'x-auth-token': self.token,
                    'content-type': 'application/json' }
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/discovery/1/{recordsToReturn}"
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            info = response.json()['response']
            logging.info(f'Got count of all discovery jobs')
            return info
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def update_existing_discovery_job(self, discoveryInfo, password):
        headers = { 'x-auth-token': self.token,
                    'content-type': 'application/json' }
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/discovery"
        discoveryInfo['discoveryStatus'] = 'active'
        discoveryInfo['discoveryCondition'] = 'Yet to Start'
        discoveryInfo['passwordList'] = password
        discoveryInfo['enablePasswordList'] = password
        discoveryInfo['snmpRoCommunity'] = password
        discoveryInfo['snmpRwCommunity'] = password
        try:
            response = requests.put(url, headers=headers, data=json.dumps(discoveryInfo), verify=False)
            response.raise_for_status()
            info = response.json()['response']
            logging.info(f'Update existing discovery job')
            return info
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def assign_device_to_site(self, site_id, device_ip):
        headers = { 'x-auth-token': self.token,
                    'content-type': 'application/json' }
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/system/api/v1/site/{site_id}/device"
        payload = { 'device': [ { 'ip': device_ip } ] }
        try:
            response = requests.post(url, headers=headers, data=json.dumps(payload), verify=False)
            response.raise_for_status()
            info = response.json()
            executionStatusPath = info['executionStatusUrl']
            url = f"https://{self.dnac_ip}:{self.dnac_port}" + executionStatusPath
            while True:
                response = requests.get(url, headers=headers, verify=False)
                executionStatus = response.json()['status']
                if executionStatus == 'SUCCESS':
                    executionError = ''
                    logging.debug(f'{device_ip}-{site_id}-{executionStatusPath}: {executionStatus}, {executionError}')
                    break
                elif executionStatus == 'FAILURE':
                    executionError = response.json()['bapiError']
                    logging.debug(f'{device_ip}-{site_id}-{executionStatusPath}: {executionStatus}, {executionError}')
                    break
                else:
                    logging.debug(f'{device_ip}-{site_id}-{executionStatusPath}: {executionStatus}')
            return executionStatus, executionError
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def get_template_id(self, tname):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v2/template-programmer/template?name={tname}"
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            tid = response.json()['response'][0]['id']
            logging.info(f'Got Template Info for: {tname}')
            logging.info(f'Got Template ID: {tid}')
            logging.debug(f'Template Info: {response.json()["response"]}')
            return tid
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def deploy_template_id(self, tname, dname, iparams):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v2/template-programmer/template/deploy"
        tempid = self.get_template_id(tname)
        payload = {
            'forcePushTemplate': 'True',
            'isComposite': 'False',
            'targetInfo': [{
                'id': dname,
                'params': iparams,
                'type': 'MANAGED_DEVICE_HOSTNAME'}],
            'templateId': tempid
        }
        logging.debug(f'Template Payload: {payload}')
        try:
            response = requests.post(url, headers=headers, data=json.dumps(payload), verify=False)
            response.raise_for_status()
            info = response.json()['response']
            logging.info(f'Template Deployed: tname={tname}, tempid={tempid}, dname={dname}, iparams={iparams}')
            logging.debug(f'Template Deployment Info: {info}')
            return info
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def get_tdeployment_info(self, did):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/template-programmer/template/deploy/status/{did}"
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            info = response.json()
            logging.info(f'Got Template Deployment Info for: {did}')
            logging.debug(f'Take Info: {info}')
            return info
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()

    
    def make_report_schedule(self, payload):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/data/reports"
        payload = payload
        logging.debug(f'Report Payload: {payload}')
        try:
            response = requests.post(url, headers=headers, json=payload, verify=False)
            response.raise_for_status
            logging.debug(f'Create report response: {response.text}')
            reportId = response.json()['reportId']
            return reportId
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def get_report_excecution_id(self, reportId):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/data/reports/{reportId}"
        while True:
            try:
                response = requests.get(url, headers=headers, verify=False)
                response.raise_for_status()
                logging.debug(f'get_report_executionid response={response.json()}')
                if response.json()['reportWasExecuted']:
                    executionId = response.json()['executions'][0]['executionId']
                    logging.info(f'reportId={reportId}, executionId={executionId}')
                    return executionId
                else:
                    time.sleep(60)
            except requests.exceptions.HTTPError as err:
                logging.error(err)
                raise SystemExit()

    
    def check_report_execution_status(self, reportId, executionId):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/data/reports/{reportId}/executions"
        while True:
            try:
                response = requests.get(url, headers=headers, verify=False)
                response.raise_for_status()
                logging.debug(f'get_report_execution_status response={response.json()}')
                if executionId == response.json()['executions'][0]['executionId']:
                    processStatus = response.json()['executions'][0]['processStatus']
                    requestStatus = response.json()['executions'][0]['requestStatus']
                    logging.info(f'reportId={reportId}, executionId={executionId}, processStatus={processStatus}, requestStatus={requestStatus}')
                    if processStatus == 'SUCCESS' and requestStatus == 'ACCEPT':
                        return True
                else:
                    time.sleep(60)
            except requests.exceptions.HTTPError as err:
                logging.error(err)
                raise SystemExit()

    
    def download_report(self, reportId, executionId):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/data/reports/{reportId}/executions/{executionId}"
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            report = response.json()
            logging.info(f'reportId={reportId}, get report complete')
            logging.debug(f'get_report response={response.json()}')
            return report
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()

    
    def get_reportid_by_name(self, name):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/data/reports"
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            rlist = response.json()
            logging.info(f'Get report list')
            logging.debug(f'rlist={rlist}')
            for rp in rlist:
                if rp['name'] == name:
                    rid = rp['reportId']
            return rid
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()
        except Exception as err:
            logging.error(err)
            raise SystemExit()


    def delete_report(self, reportId):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/dna/intent/api/v1/data/reports/{reportId}"
        try:
            response = requests.delete(url, headers=headers, verify=False)
            response.raise_for_status()
            logging.debug(f'delete_report response={response.json()}')
            logging.info(f'delete report, reportId={reportId}')
            return
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()


    def get_backup_info(self):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/api/system/v1/maglev/backup"
        bkp_info = []
        try:
            response = requests.get(url, headers=headers, verify=False)
            response.raise_for_status()
            logging.debug(f'get_backup_info response={response.json()}')
            for bkp in response.json()['response']:
                bkp_item = {
                                'backup_id': bkp['backup_id'],
                                'description': bkp['description'],
                                'status': bkp['status'],
                                'start_timestamp': bkp['start_timestamp'],
                                'end_timestamp': bkp['end_timestamp']
                            }
                bkp_info.append(bkp_item)
            logging.debug(f'backup_info: {bkp_info}')
            return bkp_info
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            return bkp_info
        except Exception as err:
            logging.error(err)
            raise SystemExit()

    def delete_backup(self, backupId):
        headers = {
                'x-auth-token': self.token,
                'content-type': 'application/json'}
        url = f"https://{self.dnac_ip}:{self.dnac_port}/api/system/v1/maglev/backup/{backupId}"
        try:
            response = requests.delete(url, headers=headers, verify=False)
            response.raise_for_status()
            logging.debug(f'delete_backup response={response.json()}')
            logging.info(f'delete backup, backupId={backupId}')
            return
        except requests.exceptions.HTTPError as err:
            logging.error(err)
            raise SystemExit()
