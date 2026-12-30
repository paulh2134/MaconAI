"""One polite way to fetch things from the web."""
import ssl
import urllib.request

AGENT = "MaconLocalNewsReader/1.0"


def _context():
    context = ssl.create_default_context()
    if not context.cert_store_stats()["x509_ca"]:  # python.org builds on Macs can lack certificates
        context.load_verify_locations("/etc/ssl/cert.pem")
    return context


def get(url, timeout=30):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=timeout, context=_context()) as response:
        return response.read()
