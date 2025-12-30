import requests
import time
import json
import os
from typing import Optional, Dict, Any
from constants import BASE_URL, GENERATE_ENDPOINT, FEED_ENDPOINT

class SunoAIClient:
    """
    Unofficial Python client for Suno AI API.
    
    This client requires a valid 'browser-token' (and potentially other headers/cookies)
    extracted from an authenticated browser session.
    """

    def __init__(self, base_url: str = BASE_URL, headers: Optional[Dict[str, str]] = None, cookies: Optional[Dict[str, str]] = None):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        
        # Default headers based on HAR analysis
        default_headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
            "Origin": "https://suno.com",
            "Referer": "https://suno.com/",
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
        }
        
        self.session.headers.update(default_headers)
        
        if headers:
            self.session.headers.update(headers)
        
        if cookies:
            self.session.cookies.update(cookies)

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Helper to handle response errors and JSON parsing."""
        try:
            response.raise_for_status()
            # Suno API sometimes returns 200 with error context, but usually standard HTTP codes.
            # We'll just parse JSON for now.
            if not response.content:
                return {}
            return response.json()
        except requests.exceptions.HTTPError as e:
            # Try to get more error info from body if possible
            try:
                error_body = response.json()
                print(f"API Error Response: {error_body}")
            except:
                pass
            raise e

    def generate_song(self, prompt: str, style: str = None, title: str = "", instrumental: bool = False, model: str = "chirp-v3-0") -> Dict[str, Any]:
        """
        Triggers a music generation job.
        
        Endpoint: /api/generate/v2-web/
        Note: Payload structure reconstructed from HAR.
        """
        url = GENERATE_ENDPOINT
        
        # Based on HAR file payload
        payload = {
            "token": "",  # Seems unused in payload body vs header 'browser-token' but structure requires it or similar
            # Actually, standard HAR shows 'gpt_description_prompt' etc.
            # Let's align with the analyzed HAR structure specifically.
            # The HAR showed a clean JSON body.
            
            # Recalling HAR analysis:
            # "gpt_description_prompt": "create a tamil song",
            # "mv": "chirp-auk-turbo", (model version)
            # "prompt": "",
            # "make_instrumental": false
            
            "gpt_description_prompt": prompt,
            "prompt": "",  # Custom mode prompt, seemingly empty for description-based gen
            "mv": "chirp-v3-5", # Defaulting to newer model or what's seen. 
                               # HAR had "chirp-auk-turbo" (v4.5-all equivalent). 
                               # Let's use a safe default or param.
            "title": title,
            "make_instrumental": instrumental,
            "continue_clip_id": None,
            "continue_at": None
        }
        
        # Refined Payload based on standard v2-web usage seen in similar reverse engineering:
        # If 'style'(tags) is provided, it might go into 'prompt' or 'tags'.
        # However, for 'simple' mode (gpt_description_prompt), 'prompt' is usually empty.
        
        # Let's strictly follow the HAR's "simple" generation Request payload:
        # {
        #   "gpt_description_prompt": "create a tamil song",
        #   "mv": "chirp-auk-turbo",
        #   "prompt": "",
        #   "make_instrumental": false
        # }
        
        # If user wants Custom Mode (lyrics + style), the payload changes:
        # {
        #   "prompt": "[Verse]\n...", (Lyrics)
        #   "tags": "pop, rock", (Style)
        #   "mv": "...",
        #   "title": "..."
        # }
        
        # User requested generic `generate_song(prompt, style)`. 
        # If style is present, we assume Custom Mode? 
        # Or does User mean 'prompt' = description?
        # The prompt says "generate_song(prompt, style)".
        # Let's assume:
        # - If Style is None: Simple Mode (prompt is description)
        # - If Style is Set: Custom Mode (prompt is Lyrics, style is Tags)
        
        data = {}
        if style:
            # Custom Mode
            data = {
                "prompt": prompt, # Lyrics
                "tags": style,    # Style
                "mv": "chirp-v3-0", # Default model for custom?
                "title": title,
                "make_instrumental": instrumental,
                "continue_clip_id": None,
                "continue_at": None
            }
        else:
            # Description Mode (Simple)
            # Using HAR values
            data = {
                "gpt_description_prompt": prompt,
                "mv": "chirp-v3-5", # "chirp-auk-turbo" in HAR, let's stick to v3.5 or v3 as stable default for now.
                "prompt": "", 
                "make_instrumental": instrumental
            }

        # Override with exact HAR keys if strictly required.
        # HAR used: "mv": "chirp-auk-turbo"
        
        response = self.session.post(url, json=data)
        return self._handle_response(response)

    def get_status(self, job_id: str) -> Dict[str, Any]:
        """
        Gets the status of a generation job (clip).
        
        Endpoint: /api/feed/v2?ids={job_id}
        """
        url = FEED_ENDPOINT
        params = {"ids": job_id}
        
        response = self.session.get(url, params=params)
        data = self._handle_response(response)
        
        # Extract the specific clip from the response list if possible
        if params and "clips" in data:
            for clip in data["clips"]:
                if clip["id"] == job_id:
                    return clip
        
        return data

    def download_audio(self, job_id: str, output_path: str) -> None:
        """
        Downloads the generated audio for a job.
        
        1. Calls get_status to find 'audio_url'.
        2. Downloads stream to file.
        """
        clip_data = self.get_status(job_id)
        
        audio_url = clip_data.get("audio_url")
        if not audio_url:
            status = clip_data.get("status")
            raise ValueError(f"Audio URL not found for job {job_id}. Status: {status}")
            
        print(f"Downloading from {audio_url}...")
        
        with self.session.get(audio_url, stream=True) as r:
            r.raise_for_status()
            with open(output_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        
        print(f"Saved audio to {output_path}")

# Example Usage:
# client = SunoAIClient(headers={"cookie": "...", "browser-token": "..."})
# job = client.generate_song("A cyberpunk synthwave track")
# job_id = job['clips'][0]['id']
# status = client.get_status(job_id)
# client.download_audio(job_id, "song.mp3")
