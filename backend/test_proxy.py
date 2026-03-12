import urllib.request
import json
import urllib.error

req = urllib.request.Request(
    'http://localhost:8000/auth/login', 
    data=json.dumps({'username': 'madhu@gmail.com', 'password': 'madhu123'}).encode(), 
    headers={'Content-Type': 'application/json'}
)

try:
    res = urllib.request.urlopen(req)
    print('SUCCESS', res.read().decode())
except urllib.error.HTTPError as e:
    print('HTTP ERROR', e.code, e.reason)
    try:
        print('BODY', e.read().decode())
    except:
        pass
except Exception as e:
    print('ERROR', str(e))
