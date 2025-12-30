import unittest
from unittest.mock import MagicMock, patch
import json
from client import SunoAIClient

class TestSunoAIClient(unittest.TestCase):

    def setUp(self):
        self.client = SunoAIClient(headers={"browser-token": "test-token"})

    @patch('client.requests.Session.post')
    def test_generate_song_simple(self, mock_post):
        # Mock Response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"id": "job123", "clips": [{"id": "clip1"}]}
        mock_post.return_value = mock_response

        # Call
        result = self.client.generate_song(prompt="A cool song")

        # Verify
        expected_url = "https://studio-api.prod.suno.com/api/generate/v2-web/"
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        self.assertEqual(args[0], expected_url)
        
        payload = kwargs['json']
        self.assertEqual(payload['gpt_description_prompt'], "A cool song")
        self.assertFalse(payload['make_instrumental'])
        # self.assertEqual(payload['mv'], "chirp-v3-5") # Depending on default implementation

        self.assertEqual(result, {"id": "job123", "clips": [{"id": "clip1"}]})

    @patch('client.requests.Session.get')
    def test_get_status(self, mock_get):
        # Mock Response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "clips": [
                {"id": "clip1", "status": "complete", "audio_url": "https://example.com/song.mp3"},
                {"id": "clip2", "status": "streaming"}
            ]
        }
        mock_get.return_value = mock_response

        # Call
        clip = self.client.get_status("clip1")

        # Verify
        expected_url = "https://studio-api.prod.suno.com/api/feed/v2"
        mock_get.assert_called_once()
        args, kwargs = mock_get.call_args
        self.assertEqual(args[0], expected_url)
        self.assertEqual(kwargs['params'], {"ids": "clip1"})
        
        self.assertEqual(clip['id'], "clip1")
        self.assertEqual(clip['status'], "complete")

    @patch('client.requests.Session.get')
    def test_download_audio(self, mock_get):
        # Setup mocks
        # First call: get_status
        # Second call: download audio stream
        
        mock_status_response = MagicMock()
        mock_status_response.status_code = 200
        mock_status_response.json.return_value = {
            "clips": [{"id": "clip1", "status": "complete", "audio_url": "https://example.com/song.mp3"}]
        }
        
        mock_audio_response = MagicMock()
        mock_audio_response.status_code = 200
        mock_audio_response.iter_content.return_value = [b"chunk1", b"chunk2"]
        mock_audio_response.__enter__.return_value = mock_audio_response
        mock_audio_response.__exit__.return_value = None

        mock_get.side_effect = [mock_status_response, mock_audio_response]

        # Call
        with patch('builtins.open', unittest.mock.mock_open()) as mock_file:
            self.client.download_audio("clip1", "test_song.mp3")
            
            # Verify file write
            mock_file.assert_called_with("test_song.mp3", "wb")
            handle = mock_file()
            handle.write.assert_any_call(b"chunk1")
            handle.write.assert_any_call(b"chunk2")

if __name__ == '__main__':
    unittest.main()
