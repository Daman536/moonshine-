# -*- coding: utf-8 -*-
import requests, urllib3, tarfile, time, sys
urllib3.disable_warnings()
s = requests.Session()
s.proxies = {'http': 'http://127.0.0.1:7890', 'https': 'http://127.0.0.1:7890'}
s.verify = False
h = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'}
for aid in sys.argv[1:]:
    r = None
    for attempt in range(4):
        try:
            r = s.get('https://arxiv.org/e-print/' + aid, headers=h, timeout=120)
            if r.status_code == 200:
                break
        except Exception as e:
            print('attempt', attempt, 'failed:', e)
            time.sleep(5)
    print(aid, 'OK', r.status_code, len(r.content))
    fn = r'd:/人工智能与数学/Moonshine/plans/_' + aid.replace('/', '_') + '.tar.gz'
    open(fn, 'wb').write(r.content)
    try:
        t = tarfile.open(fn)
        out = r'd:/人工智能与数学/Moonshine/plans/_src_' + aid.replace('/', '_')
        t.extractall(out, filter='data')
        print('  files:', t.getnames()[:10])
    except Exception as e:
        print('  not a tar:', e)
