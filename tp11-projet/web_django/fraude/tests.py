from django.test import TestCase
from django.urls import reverse
from unittest.mock import patch, Mock
from .models import Verification

class VerificationTests(TestCase):
    def setUp(self):
        self.data = dict(montant=1800, anciennete=30, freq_24h=4, nuit=True)

    @patch("fraude.views.requests.post")
    def test_prediction_history(self, post):
        post.return_value = Mock()
        post.return_value.json.return_value = dict(fraude=True, probabilite=.8899, version_modele="1.0.0", id_requete="reference01")
        r = self.client.post(reverse("verifier"), self.data)
        self.assertContains(r, "0,8899")
        self.assertEqual(Verification.objects.get().id_requete,"reference01")
        self.assertEqual(post.call_count,1)

    @patch("fraude.views.requests.post")
    def test_invalid_refused_without_call(self, post):
        r=self.client.post(reverse("verifier"),dict(self.data,montant=-5))
        self.assertEqual(r.status_code,200)
        post.assert_not_called()
        self.assertEqual(Verification.objects.count(),0)

    @patch("fraude.views.requests.post")
    def test_api_unavailable(self, post):
        import requests
        post.side_effect=requests.ConnectionError()
        r=self.client.post(reverse("verifier"), self.data)
        self.assertContains(r,"Service de prediction indisponible")
        self.assertEqual(Verification.objects.count(),0)

    def test_admin_history(self):
        from django.contrib.auth import get_user_model
        user=get_user_model().objects.create_superuser(username="tp11-test")
        self.client.force_login(user)
        Verification.objects.create(**dict(self.data, nuit=True),probabilite=.8899,fraude=True,id_requete="test-ref")
        r=self.client.get("/admin/fraude/verification/")
        self.assertContains(r,"test-ref")
