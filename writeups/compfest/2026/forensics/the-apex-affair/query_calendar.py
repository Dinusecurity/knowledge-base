import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
info=json.load(open('extracted/rat_j.txt'))
cal=open('extracted/rat_c.txt').read().strip()
creds=service_account.Credentials.from_service_account_info(info,scopes=['https://www.googleapis.com/auth/calendar.readonly'])
s=build('calendar','v3',credentials=creds,cache_discovery=False)
res=s.events().list(calendarId=cal,timeMin='2026-08-14T00:00:00Z',timeMax='2026-08-18T00:00:00Z',singleEvents=True,orderBy='startTime',maxResults=2500,showDeleted=True).execute()
json.dump(res,open('extracted/calendar_events.json','w'),indent=2)
print('summary',res.get('summary'),'items',len(res.get('items',[])))
for e in res.get('items',[]):
 print(e.get('status'),e.get('start',{}).get('dateTime') or e.get('start',{}).get('date'),e.get('summary'),repr(e.get('description')),e.get('id'))
