# Proposed for PyCon Italia 2027 (Bologna, 2-5 June 2027), talk, 30 minutes, English

Speakers: Asish Kumar, Akash Kumar. Topic: Architecture, Testing & Code Quality. Level: Intermediate

## Title
This Call May Never Return: Missing Timeouts in Popular PyPI Packages

## Elevator pitch
requests.get(url) has no timeout. If the server accepts the connection and then says nothing, your program waits for ever. We checked 4,282 popular packages, and more than half of those that make such calls have at least one that can hang.

## Abstract
Here is a server in five lines of Python. It accepts your connection and then does nothing. No error, no answer, it just keeps the line open. Point `requests.get(url)` at it and go for lunch. When you come back it will still be waiting.

The documentation of requests says so clearly, and linters such as Bandit and Ruff have a rule for it. So most of us know about it and set a timeout in our own code. But what about the code we import?

We took the 5,000 most downloaded packages on PyPI, read the source of the 4,282 that have a small wheel, and looked for calls through requests, urllib, http.client, sockets and a few other standard library clients. 535 packages make such calls directly. In 294 of them, 55%, at least one call has no timeout at all. Of the 2,124 calls we found, 927 can wait for ever, and in another 91 we could not tell from the code. 210 packages never set a timeout anywhere.

Some of these don't matter. A download helper in a script that somebody runs by hand can be stopped with Ctrl-C. Others sit inside a client library, and the function you call has no parameter to change it. That's the case we care about. We found it in 205 packages: a public function, a call that can hang, and no parameter for you to change it. We'll look at how to tell the two cases apart.

Then we'll get practical. What do the two numbers in `timeout=(3, 30)` really limit, and why can a request with a 30 second timeout still take an hour? What do httpx and aiohttp do by default? What can you do today about a library that doesn't let you set a timeout, from `socket.setdefaulttimeout` to a custom adapter, and what does each trick break? And if you maintain a library, how do you add a timeout to a public function without breaking the people who depend on you?

Outline:

- A server that never answers, live (3 min)
- What a timeout is, and the things it does not limit (6 min)
- How we searched 185,000 Python files, and what our method cannot see (5 min)
- What we found, with examples (6 min)
- Protecting yourself from a library that waits (4 min)
- Adding a timeout to an API that never had one (3 min)
- Questions (3 min)

You should have made an HTTP request from Python at least once. After the talk you'll be able to find these calls in your own dependencies, and you'll know which ones are worth fixing.

## Social summary
requests.get(url) can wait for ever. We checked how many popular PyPI packages do exactly that.
