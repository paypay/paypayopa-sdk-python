import base64
import datetime

import jwt

from .helpers import ClientTestCase


class TestDecodeJwt(ClientTestCase):

    def setUp(self):
        super(TestDecodeJwt, self).setUp()
        self.secret_b64 = base64.b64encode(b"super_secret_key_for_paypay_test").decode("utf-8")
        self.secret_bytes = base64.b64decode(self.secret_b64)

    def _make_token(self, payload, secret_bytes=None):
        return jwt.encode(payload, secret_bytes or self.secret_bytes, algorithm="HS256")

    def test_decode_jwt_with_client_auth_audience(self):
        token = self._make_token({
            "aud": "key_id",
            "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5),
            "userAuthorizationId": "uaid_123",
            "referenceId": "ref_456",
        })
        result = self.client.decode_jwt(self.secret_b64, token)
        self.assertEqual(result, ("uaid_123", "ref_456"))

    def test_decode_jwt_with_explicit_audience(self):
        token = self._make_token({
            "aud": "merchant_client_id",
            "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5),
            "userAuthorizationId": "uaid_789",
            "referenceId": "ref_012",
        })
        result = self.client.decode_jwt(self.secret_b64, token, audience="merchant_client_id")
        self.assertEqual(result, ("uaid_789", "ref_012"))

    def test_decode_jwt_without_audience_claim(self):
        token = self._make_token({
            "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5),
            "userAuthorizationId": "uaid_noaud",
            "referenceId": "ref_noaud",
        })
        result = self.client.decode_jwt(self.secret_b64, token)
        self.assertEqual(result, ("uaid_noaud", "ref_noaud"))

    def test_decode_jwt_rejects_mismatched_audience(self):
        token = self._make_token({
            "aud": "other_merchant",
            "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5),
            "userAuthorizationId": "uaid_bad",
            "referenceId": "ref_bad",
        })
        result = self.client.decode_jwt(self.secret_b64, token)
        self.assertIsNone(result)

    def test_decode_jwt_rejects_invalid_signature(self):
        token = self._make_token(
            {
                "aud": "key_id",
                "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5),
                "userAuthorizationId": "uaid_bad",
                "referenceId": "ref_bad",
            },
            secret_bytes=b"wrong_secret_key_for_paypay_test",
        )
        result = self.client.decode_jwt(self.secret_b64, token)
        self.assertIsNone(result)
