# -*- coding: utf-8 -*-
import requests, urllib3, tarfile, time
urllib3.disable_warnings()
s = requests.Session()
s.proxies = {'http': 'http://127.0.0.1:7890', 'https': 'http://127.0.0.1:7890'}
s.verify = False
h = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'}
r = None
for attempt in range(4):
    try:
        r = s.get('https://arxiv.org/e-print/math/0111034', headers=h, timeout=120)
        if r.status_code == 200:
            break
    except Exception as e:
        print('attempt', attempt, 'failed:', e)
        time.sleep(5)
print('OK', r.status_code, len(r.content))
open(r'd:/人工智能与数学/Moonshine/plans/_gds.tar.gz', 'wb').write(r.content)
t = tarfile.open(r'd:/人工智能与数学/Moonshine/plans/_gds.tar.gz')
print(t.getnames())
t.extractall(r'd:/人工智能与数学/Moonshine/plans/_gds_src', filter='data')
