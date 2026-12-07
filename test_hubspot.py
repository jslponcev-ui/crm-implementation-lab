import io
import json
import unittest
from urllib.error import HTTPError
from hubspot_sync import Client, ApiError, properties

LEAD={"email":"Demo@Example.com ","name":"Demo Contact"}
def fake(*responses):
    calls=[]
    def transport(req, timeout):
        calls.append((req.method, req.full_url, req.data, timeout))
        result=responses[len(calls)-1]
        if isinstance(result,int):
            raise HTTPError(req.full_url,result,"fixture",{},None)
        return io.BytesIO(json.dumps(result).encode())
    return Client("fake-token",transport),calls

class ContactSyncTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(properties(LEAD),{"email":"demo@example.com","firstname":"Demo","lastname":"Contact"})
    def test_existing_not_overwritten(self):
        c,calls=fake({"id":"7"})
        self.assertEqual(c.ensure_contact(LEAD),{"status":"existing","id":"7"})
        self.assertEqual(len(calls),1)
        self.assertIn("demo%40example.com?idProperty=email",calls[0][1])
    def test_create_missing(self):
        c,calls=fake(404,{"id":"8"})
        self.assertEqual(c.ensure_contact(LEAD)["status"],"created")
        self.assertEqual(calls[1][0],"POST")
        self.assertEqual(json.loads(calls[1][2])["properties"],properties(LEAD))
    def test_conflict_reconciled(self):
        c,calls=fake(404,409,{"id":"9"})
        self.assertEqual(c.ensure_contact(LEAD),{"status":"existing","id":"9"})
        self.assertEqual(len(calls),3)
    def test_rate_limit_does_not_create(self):
        c,calls=fake(429)
        with self.assertRaises(ApiError) as e:
            c.ensure_contact(LEAD)
        self.assertEqual(e.exception.status,429)
        self.assertEqual(len(calls),1)
    def test_invalid_contact_never_calls_api(self):
        c,calls=fake()
        with self.assertRaises(ValueError):
            c.ensure_contact({"email":"invalid","name":"Demo"})
        self.assertEqual(calls,[])
