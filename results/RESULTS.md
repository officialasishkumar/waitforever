# Results

Wheels of the 5,000 most downloaded PyPI packages, 26 December 2026. 4,282 packages with a small wheel, 185,050 Python files.

- 535 packages call requests, urllib, http.client, socket, ftplib or similar directly. 294 of them (55%) have at least one call without a timeout.
- 2,124 calls: 927 can wait for ever (923 with no timeout, 4 with timeout=None), 1,106 set one, 91 unclear.
- 210 packages never set a timeout.
- 570 of the calls in 205 packages sit in a public function that has neither a timeout parameter nor **kwargs.
- Live check against a server that accepts and stays silent: `requests.get` and `urlopen` were still waiting after 20 seconds; `requests` with timeout=3 and httpx raised ReadTimeout.

What it can't show: whether a call is reached in practice, or a timeout set globally with `socket.setdefaulttimeout`.
