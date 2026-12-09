Transform any Youtube video into key notes or an interactive chatbot
VidSynth AI is a Streamlit web application to help you learn and extract value from Youtube educational caontant faster.

Features
Transcript Extraction: Fetches and processes video transcripts in your specified language.

Language Support: Can translate non-English transcripts into English for universal note generation.

Key Topics Highlighting: Detects and displays major topics from the video.

Features
Transcript Extraction: Fetches and processes video transcripts in your specified language.

Language Support: Can translate non-English transcripts into English for universal note generation.

Key Topics Highlighting: Detects and displays major topics from the video.

Usage
Launch the Application

bash
streamlit run <your_app_filename>.py
On the Sidebar:

Paste the full YouTube URL (e.g., https://www.youtube.com/watch?v=...)

Specify video language code (e.g., en, hi, es)

Choose your task:

Chat with Video — Have a conversation about the content

Notes For You — Get summarized notes and major topics

Click the “✨ Start Processing” button

View Output:

For “Notes For You”, see “Important Topics” and automatically generated “Notes for you.”

For “Chat with Video”, begin asking questions—VidSynth AI will retrieve relevant context and answer.

Dependencies
Python 3.8+

Streamlit

Other custom/required packages listed in your requirements.txt

Supporting Python functions (see supporting_functions.py)

📋 Which Videos Work Best?
✅ Works Great:

Educational channels (Khan Academy, Crash Course)
TED Talks
Tech tutorials
Conference presentations
Podcast uploads with captions
Most professional content.

❌ Won't Work:

Personal vlogs without captions
Music videos without lyrics
Live streams without auto-captions
Older videos without subtitles
