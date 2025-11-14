from unittest.mock import Mock, patch

from django.test import TestCase
from rest_framework.response import Response
from rest_framework.test import APITestCase

from .views import all_members


class TestAllMembers(TestCase):
    @patch('members.views.Member.objects')
    def test_all_members_returns_response_with_member_list(self, mock_member_objects):
        mock_member_objects.all.return_value.values.return_value = [
            {
                'id': 1,
                'firstname': 'John',
                'lastname': 'Doe',
                'phone': '123456789',
                'city': 'Brest',
                'email': 'john@example.com',
                'league__id': 1,
                'league__name': 'Premier League',
                'joined_date': '2024-01-01'
            }
        ]

        response = all_members()

        self.assertIsInstance(response, Response)
        mock_member_objects.all.assert_called_once()
        mock_member_objects.all.return_value.values.assert_called_once_with(
            'id', 'firstname', 'lastname', 'phone', 'city', 'email',
            'league__id', 'league__name', 'joined_date'
        )
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['firstname'], 'John')

    @patch('members.views.Member.objects')
    def test_all_members_returns_empty_list_when_no_members(self, mock_member_objects):
        mock_member_objects.all.return_value.values.return_value = []

        response = all_members()

        self.assertIsInstance(response, Response)
        self.assertEqual(response.data, [])


class TestCreateMember(APITestCase):

    def test_create_member_missing_firstname_return_400(self):
        response = self.client.post('/members/', {'lastname': 'Doe', 'league_id': 1})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "firstname and lastname must be present in create request"})

    def test_create_member_missing_lastname_return_400(self):
        response = self.client.post('/members/', {'firstname': 'John', 'league_id': 1})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "firstname and lastname must be present in create request"})

    def test_create_member_missing_both_names_raises_exception(self):
        response = self.client.post('/members/', {'league_id': 1})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "firstname and lastname must be present in create request"})

    def test_create_member_missing_league_return_400(self):
        response = self.client.post('/members/', {'firstname': 'gg', 'lastname': 'Doe', 'league_id': 9999})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "incorrect of league"})

    @patch('members.views.send_message_to_queue')
    @patch('members.models.Member.objects')
    @patch('members.models.League.objects')
    def test_create_member_success_with_all_fields(self, mock_league_objects, mock_member_objects,
                                                   mock_send_message_to_queue):
        mock_league = Mock()
        mock_league.id = 1
        mock_league.name = 'Test League'
        mock_league_objects.get.return_value = mock_league

        mock_member = Mock()
        mock_member.id = 1
        mock_member.firstname = 'John'
        mock_member.lastname = 'Doe'
        mock_member.phone = '123456789'
        mock_member.city = 'Warsaw'
        mock_member.league = mock_league
        mock_member_objects.create.return_value = mock_member

        mock_send_message_to_queue.return_value = '{"type":"Success"}'

        response = self.client.post('/members/', {
            'firstname': 'John',
            'lastname': 'Doe',
            'phone': '123456789',
            'city': 'Warsaw',
            'league_id': 1
        }, content_type="application/json")

        self.assertEqual(response.status_code, 200)
