import boto3,io,zipfile,time,json,datetime,pathlib,uuid
from botocore.exceptions import ClientError
r='us-east-1'; l=boto3.client('lambda',region_name=r); cw=boto3.client('cloudwatch',region_name=r); logs=boto3.client('logs',region_name=r); cf=boto3.client('cloudformation',region_name=r); out={v['OutputKey']:v['OutputValue'] for v in cf.describe_stacks(StackName='learner-lab-ops-week2')['Stacks'][0]['Outputs']}; role=l.get_function_configuration(FunctionName=out['Inventory'])['Role']; name='week3-alarm-smoke-'+uuid.uuid4().hex[:8]; group='/aws/lambda/'+name; tags={'Project':'learner-lab-ops-dashboard','Owner':'24110012'}; buf=io.BytesIO(); report={'region':r,'name':name,'states':[],'cleanup':{},'mode':'isolated real Lambda error and CloudWatch alarm; no actions'}; lc=ac=gc=False
with zipfile.ZipFile(buf,'w') as z: z.writestr('probe.py',chr(10).join(['def handler(event, context):','    if event.get("fail"): raise RuntimeError("Week3 controlled failure")','    return {"ok": True}']))
def state(want,seconds=300):
 until=time.monotonic()+seconds
 while time.monotonic()<until:
  s=cw.describe_alarms(AlarmNames=[name])['MetricAlarms'][0]
  if s['StateValue']==want:
   rec={'state':want,'observedUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stateUpdatedUtc':s['StateUpdatedTimestamp'].isoformat(),'reason':s['StateReason']};report['states'].append(rec);print('STATE',want,rec['stateUpdatedUtc'],flush=True);return
  time.sleep(10)
 raise TimeoutError(want)
def invoke(fail):
 resp=l.invoke(FunctionName=name,Payload=json.dumps({'fail':fail}).encode()); raw=json.loads(resp['Payload'].read()); print('INVOKE fail=',fail,'FunctionError=',resp.get('FunctionError','none'),flush=True); assert bool(resp.get('FunctionError'))==fail; return raw
try:
 logs.create_log_group(logGroupName=group,tags=tags);gc=True;logs.put_retention_policy(logGroupName=group,retentionInDays=1)
 l.create_function(FunctionName=name,Runtime='python3.12',Role=role,Handler='probe.handler',Code={'ZipFile':buf.getvalue()},Timeout=5,MemorySize=128,Tags=tags);lc=True;l.get_waiter('function_active_v2').wait(FunctionName=name,WaiterConfig={'Delay':5,'MaxAttempts':24})
 cw.put_metric_alarm(AlarmName=name,Namespace='AWS/Lambda',MetricName='Errors',Dimensions=[{'Name':'FunctionName','Value':name}],Period=60,Statistic='Sum',EvaluationPeriods=1,DatapointsToAlarm=1,Threshold=1,ComparisonOperator='GreaterThanOrEqualToThreshold',TreatMissingData='notBreaching',ActionsEnabled=False,Tags=[{'Key':k,'Value':v} for k,v in tags.items()]);ac=True;print('ALARM CREATED',name,flush=True)
 invoke(False);state('OK');time.sleep(3);invoke(True);state('ALARM');invoke(False);state('OK');report['history']=[{'timestamp':h['Timestamp'].isoformat(),'summary':h['HistorySummary']} for h in cw.describe_alarm_history(AlarmName=name,HistoryItemType='StateUpdate')['AlarmHistoryItems']];report['pass']=[x['state'] for x in report['states']]==['OK','ALARM','OK']
except Exception as ex:report['error']=ex.response['Error']['Code'] if isinstance(ex,ClientError) else type(ex).__name__;report['pass']=False;print('ERROR',report['error'],flush=True)
finally:
 for created,key,action in [(ac,'alarm',lambda:cw.delete_alarms(AlarmNames=[name])),(lc,'lambda',lambda:l.delete_function(FunctionName=name)),(gc,'logGroup',lambda:logs.delete_log_group(logGroupName=group))]:
  if created:
   try:action();report['cleanup'][key]='deleted'
   except Exception as ex:report['cleanup'][key]=ex.response['Error']['Code'] if isinstance(ex,ClientError) else type(ex).__name__
 pathlib.Path('week3-alarm-live.json').write_text(json.dumps(report,indent=2));print('RESULT',json.dumps(report),flush=True)