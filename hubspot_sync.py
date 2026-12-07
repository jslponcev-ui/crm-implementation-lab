"""Opt-in contact creation for a disposable HubSpot test portal.

Default CLI is dry-run. Existing contacts are never overwritten.
"""
import argparse
import json
import os
import re
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

BASE = "https://api.hubapi.com"

class ApiError(RuntimeError):
    def __init__(self, status):
        super().__init__(f"HubSpot HTTP {status}; check permissions or retry manually")
        self.status = status

def properties(lead):
    email = lead.get("email", "").strip().lower()
    name = lead.get("name", "").strip()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) or not name:
        raise ValueError("invalid contact")
    first, _, last = name.partition(" ")
    return {"email": email, "firstname": first, "lastname": last}

class Client:
    def __init__(self, token, transport=urlopen):
        if not token:
            raise ValueError("missing token")
        self.token, self.transport = token, transport

    def request(self, method, path, body=None):
        req = Request(BASE + path, method=method,
                      headers={"Authorization":"Bearer "+self.token,"Content-Type":"application/json"},
                      data=json.dumps(body).encode() if body is not None else None)
        try:
            with self.transport(req, timeout=15) as response:
                return json.load(response)
        except HTTPError as exc:
            raise ApiError(exc.code) from None

    def lookup(self, email):
        try:
            return self.request("GET", "/crm/v3/objects/contacts/" + quote(email, safe="") + "?idProperty=email&properties=email")
        except ApiError as exc:
            if exc.status == 404:
                return None
            raise

    def ensure_contact(self, lead):
        props = properties(lead)
        found = self.lookup(props["email"])
        if found is not None:
            return {"status":"existing","id":str(found["id"])}
        try:
            made = self.request("POST", "/crm/v3/objects/contacts", {"properties":props})
        except ApiError as exc:
            if exc.status != 409:
                raise
            found = self.lookup(props["email"])
            if found is None:
                raise exc
            return {"status":"existing","id":str(found["id"])}
        return {"status":"created","id":str(made["id"])}

SAMPLE = [{"email":"portfolio-demo@example.com","name":"Demo Contact"}]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--apply", action="store_true")
    p.add_argument("--confirm-test-portal", action="store_true")
    args = p.parse_args()
    if not args.apply:
        print(json.dumps({"mode":"dry-run","contacts":[properties(x) for x in SAMPLE]}, indent=2))
        return
    if not args.confirm_test_portal:
        p.error("Only use a disposable test portal; pass --confirm-test-portal after verifying.")
    client = Client(os.environ.get("HUBSPOT_TOKEN"))
    print(json.dumps([client.ensure_contact(x) for x in SAMPLE], indent=2))

if __name__ == "__main__":
    main()
