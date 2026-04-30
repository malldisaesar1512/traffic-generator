# Traffic Generator

Tool untuk generate traffic (ICMP, TCP, UDP, HTTP) buat testing IDS/IPS seperti Snort.

## Features
- ICMP ping
- HTTP GET / POST (SQLi simulation)
- TCP raw payload
- UDP payload
- Custom payload

## Usage

python traffic_gen.py --type tcp --target 192.168.11.3 --port 9000 --payload custom --data "HELLO"

## Options
- --type        : icmp | http-get | http-post | tcp | udp
- --target      : IP target
- --port        : port (default 80)
- --count       : jumlah request
- --interval    : delay (default 1s)
- --payload     : random | fixed | sqli | custom
- --size        : ukuran payload
- --data        : custom payload

## Quick Setup

```bash
git clone <repo>
cd traffic-generator
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt