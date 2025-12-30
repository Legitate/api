from client import SunoAIClient
import time
import json

# Your JWT Token
JWT_TOKEN = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdW5vLmNvbS9jbGFpbXMvdXNlcl9pZCI6ImU4NjUwMzE5LTVkMWQtNDk4MC05ZDI4LThlN2I4ZTdhMDdhOSIsImh0dHBzOi8vc3Vuby5haS9jbGFpbXMvY2xlcmtfaWQiOiJlODY1MDMxOS01ZDFkLTQ5ODAtOWQyOC04ZTdiOGU3YTA3YTkiLCJzdW5vLmNvbS9jbGFpbXMvdG9rZW5fdHlwZSI6ImFjY2VzcyIsImV4cCI6MTc2NzA4NjEyNSwiYXVkIjoic3Vuby1hcGkiLCJzdWIiOiJlODY1MDMxOS01ZDFkLTQ5ODAtOWQyOC04ZTdiOGU3YTA3YTkiLCJhenAiOiJodHRwczovL3N1bm8uY29tIiwiZnZhIjpbMCwtMV0sImlhdCI6MTc2NzA4MjUyNSwiaXNzIjoiaHR0cHM6Ly9hdXRoLnN1bm8uY29tIiwiaml0IjoiMTBlMzBjMTgtNTg4Ny00ODRhLWE4NjMtNDI5NWY1YTMyNzJjIiwidml6IjpmYWxzZSwic2lkIjoic2Vzc2lvbl84ZmQ3MmVkOWJjOWMwYTE3MzUxZDA4Iiwic3Vuby5jb20vY2xhaW1zL2VtYWlsIjoiczA5MzIwODQ2QGdtYWlsLmNvbSIsImh0dHBzOi8vc3Vuby5haS9jbGFpbXMvZW1haWwiOiJzMDkzMjA4NDZAZ21haWwuY29tIn0.UVeD_sOONiYIzsh3CxZg7BiCTaqQqS14RAF8tyDWYodviAiEBAPBWTmD1_TbPAy35fXtsJatlIwSmbzApb6pbqQMyQvRA4U9MDloTCu_4ZIvzfjkD6I4gH12mvD9AjZpzmfDiYNzafXI7pknu97Bj2gSBzcvzSRV5dEh1lJ9LG5zgkbWk_XmJodafL-YON3dv5-xLljpGbmlzzf4MZw6AP8Z3fWIIva9BeY4VuIwX9oy9y8dhduu02S0ecXN_K7t3ObyThfdRgccORWvjHKXSAioWEP8FoHBwFA6EoF13MRaSDwH6gYa8wjmVq-jVVR1hPBnNjEwa7PzYaPHfKBg3Q"

# I've moved your token to the 'browser-token' header where it belongs, 
# and formatted it as a JSON string as expected by the API.
HEADERS = {
    # The API expects the token wrapped in a JSON object in this specific header
    "browser-token": json.dumps({"token": JWT_TOKEN}),
    
    # Also adding it as Authorization header just in case, as that's standard
    "Authorization": f"Bearer {JWT_TOKEN}"
}

def main():
    client = SunoAIClient(headers=HEADERS)

    # 2. Generate a song
    print("Generating song...")
    try:
        # Simple mode generation (Prompt Only)
        response = client.generate_song(prompt="A cyberpunk synthwave track about coding")
        
        # 3. Get Job ID
        if 'clips' in response and response['clips']:
            job_id = response['clips'][0]['id']
            print(f"Track ID: {job_id}")
            
            # 4. Loop to check status
            print("Waiting for generation...")
            status = ""
            while status not in ['complete', 'error']:
                time.sleep(5)
                clip_info = client.get_status(job_id)
                status = clip_info.get('status')
                print(f"Current Status: {status}")
            
            if status == 'complete':
                print("Generation complete!")
                output_filename = f"{job_id}.mp3"
                client.download_audio(job_id, output_filename)
            else:
                print("Generation failed.")
        else:
            print("No clips found in response. Response:", response)
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
