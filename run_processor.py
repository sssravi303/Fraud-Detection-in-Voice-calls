import asyncio
import sys
import os
import json
import time

# Add the current directory to Python path so we can import 'app'
sys.path.append(os.getcwd())

from app.audio_processor import audio_processor

async def main():
    """
    Entry point to manually run the audio processor.
    """
    print("--- STARTING MANUAL AUDIO PROCESSING ---")

    # 1. Configuration
    # You can hardcode this or pass it via command line args if you prefer
    session_id = f"manual_session_{int(time.time())}"
    phone_number = "1234567890" 

    # 2. Check for Input File
    # This uses the default file path defined in AudioProcessor
    input_file = audio_processor.main_audio_input
    
    print(f"Session ID: {session_id}")
    print(f"Target Audio: {input_file}")

    # if not input_file.exists():
    #     print(f" Error: File not found at {input_file}")
    #     print(f"Please place an audio file named '{input_file.name}' in your recordings folder.")
    #     return

    # 3. Start Processing
    try:
        start_time = time.time()
        
        result = await audio_processor.process_audio(
            str(input_file),
            session_id,
            phone_number
        )
        
        end_time = time.time()
        
        # 4. Print Summary
        print("\n" + "="*50)
        print(" PROCESSING COMPLETE")
        print("="*50)
        print(f"Duration: {end_time - start_time:.2f} seconds")
        print(f"Risk Score: {result['max_probability']}")
        print(f"Full Transcript: {result['full_transcription'][:100]}...") # Print first 100 chars
        print("="*50)

    except Exception as e:
        print(f"\n CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n Process interrupted by user.")