import time
from dotenv import load_dotenv
import re
import streamlit as st
from datetime import datetime

from youtube_transcript_api import YouTubeTranscriptApi

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

# Initialize the Gemini model
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite", temperature=0.2)


def extract_video_id(url):
    """Extract video ID from YouTube URL"""
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
    if match:
        return match.group(1)
    st.error("Invalid YouTube URL. Please enter a valid video link.")
    return None

def get_video_metadata(video_id):
    """Fetch video metadata using YouTube Data API"""
    try:
        from googleapiclient.discovery import build
        import os
        
        youtube_api_key = os.getenv("YOUTUBE_API_KEY")
        if not youtube_api_key:
            return None
        
        youtube = build('youtube', 'v3', developerKey=youtube_api_key)
        request = youtube.videos().list(
            part="snippet,contentDetails,statistics",
            id=video_id
        )
        response = request.execute()
        
        if response['items']:
            item = response['items'][0]
            snippet = item['snippet']
            statistics = item.get('statistics', {})
            duration_str = item['contentDetails']['duration']
            
            return {
                'title': snippet.get('title', 'Unknown'),
                'channel': snippet.get('channelTitle', 'Unknown'),
                'published': snippet.get('publishedAt', '')[:10],
                'duration': parse_duration(duration_str),
                'views': format_number(statistics.get('viewCount', 0)),
                'likes': format_number(statistics.get('likeCount', 0)),
                'thumbnail': snippet.get('thumbnails', {}).get('high', {}).get('url', '')
            }
    except:
        return None


def parse_duration(duration_str):
    """Convert ISO 8601 duration to readable format"""
    try:
        import re
        hours = re.search(r'(\d+)H', duration_str)
        minutes = re.search(r'(\d+)M', duration_str)
        seconds = re.search(r'(\d+)S', duration_str)
        
        h = int(hours.group(1)) if hours else 0
        m = int(minutes.group(1)) if minutes else 0
        s = int(seconds.group(1)) if seconds else 0
        
        if h > 0:
            return f"{h}h {m}m"
        elif m > 0:
            return f"{m}m {s}s"
        else:
            return f"{s}s"
    except:
        return "Unknown"


# def format_number(num):
#     """Format large numbers with K, M, B suffixes"""
#     try:
#         num = int(num)
#         if num >= 1_000_000_000:
#             return f"{num/1_000_000_000:.1f}B"
#         elif num >= 1_000_000:
#             return f"{num/1_000_000:.1f}M"
#         elif num >= 1_000:
#             return f"{num/1_000:.1f}K"
#         else:
#             return str(num)
#     except:
#         return "N/A"
    
# def get_transcript(video_id, language="en"):
#     """Fetch transcript from YouTube video - ORIGINAL WORKING METHOD"""
#     ytt_api = YouTubeTranscriptApi()
#     try:
#         transcript = ytt_api.fetch(video_id, languages=[language])
#         full_transcript = " ".join([i.text for i in transcript])
#         time.sleep(2)  # Reduced from 10 to 2 seconds
#         return full_transcript
#     except Exception as e:
#         st.error(f"Error fetching video: {e}")
#         return None


# def translate_transcript(transcript):
#     """Translate transcript to English"""
#     if not transcript:
#         return None
        
#     try:
#         prompt = ChatPromptTemplate.from_template("""
#         You are an expert translator with deep cultural and linguistic knowledge.
#         I will provide you with a transcript. Your task is to translate it into English with absolute accuracy, preserving:
#         - Full meaning and context (no omissions, no additions).
#         - Tone and style (formal/informal, emotional/neutral as in original).
#         - Nuances, idioms, and cultural expressions (adapt appropriately while keeping intent).
#         - Speaker's voice (same perspective, no rewriting into third-person).
#         Do not summarize or simplify. The translation should read naturally in the target language but stay as close as possible to the original intent.

#         Transcript:
#         {transcript}
#         """)
#         chain = prompt | llm
#         response = chain.invoke({"transcript": transcript})
#         return response.content
#     except Exception as e:
#         st.error(f"Error fetching translation: {e}")
#         return transcript


# def get_important_topics(transcript):
#     """Extract important topics from transcript"""
#     if not transcript:
#         return None
        
#     try:
#         prompt = ChatPromptTemplate.from_template("""
#         You are an assistant that extracts the 7 most important topics discussed in a video transcript.

#         Rules:
#         - Summarize into exactly 7 major points.
#         - Each point should represent a key topic or concept, not small details.
#         - Keep wording concise and focused on the content.
#         - Do not phrase them as questions or opinions.
#         - Format as: **Topic**: Brief explanation
#         - Show only points that are discussed in the transcript.
        
#         Here is the transcript:
#         {transcript}
#         """)
#         chain = prompt | llm
#         response = chain.invoke({"transcript": transcript})
#         return response.content
#     except Exception as e:
#         st.error(f"Error fetching topics: {e}")
#         return None


def generate_notes(transcript):
    """Generate comprehensive notes"""
    if not transcript:
        return None
        
    try:
        prompt = ChatPromptTemplate.from_template("""
        You are an AI note-taker. Your task is to read the following YouTube video transcript 
        and produce well-structured, comprehensive notes.

        ⚡ Requirements:
        - Present the output as **bulleted points**, grouped into clear sections.
        - Highlight key takeaways, important facts, and examples.
        - Use **short, clear sentences** (no long paragraphs).
        - If the transcript includes multiple themes, organize them under **subheadings**.
        - Use markdown formatting for better readability.
        - Do not add information that is not present in the transcript.

        Here is the transcript:
        {transcript}
        """)
        chain = prompt | llm
        response = chain.invoke({"transcript": transcript})
        return response.content
    except Exception as e:
        st.error(f"Error generating notes: {e}")
        return None


# NEW FUNCTION: Generate Quick Summary
def generate_summary(transcript):
    """Generate quick summary of video content"""
    if not transcript:
        return None
        
    try:
        prompt = ChatPromptTemplate.from_template("""
        Create a concise summary of this video transcript in 3-5 paragraphs.
        
        Focus on:
        - Main topic and purpose
        - Key arguments or points
        - Important conclusions or recommendations
        
        Keep it clear, engaging, and informative.

        Transcript:
        {transcript}
        """)
        chain = prompt | llm
        response = chain.invoke({"transcript": transcript})
        return response.content
    except Exception as e:
        st.error(f"Error generating summary: {e}")
        return None


# NEW FUNCTION: Extract Key Quotes
# def extract_key_quotes(transcript):
#     """Extract memorable quotes and key statements"""
#     if not transcript:
#         return None
        
#     try:
#         prompt = ChatPromptTemplate.from_template("""
#         Extract 5-7 of the most impactful, memorable, or insightful quotes from this transcript.
        
#         Select quotes that:
#         - Capture core concepts or wisdom
#         - Are self-contained and meaningful
#         - Represent key takeaways
        
#         Format as:
#         > "Quote text here"
        
#         ---

#         Transcript:
#         {transcript}
#         """)
#         chain = prompt | llm
#         response = chain.invoke({"transcript": transcript})
#         return response.content
#     except Exception as e:
#         st.error(f"Error extracting quotes: {e}")
#         return None


def create_chunks(transcript):
    """Split transcript into chunks"""
    if not transcript:
        return []
        
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=10000, chunk_overlap=1000)
    docs = text_splitter.create_documents([transcript])
    return docs


def create_vector_store(docs):
    """Create vector store from documents"""
    if not docs:
        return None
        
    try:
        embedding = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        vector_store = Chroma.from_documents(docs, embedding)
        return vector_store
    except Exception as e:
        st.error(f"Error creating vector store: {e}")
        return None


def rag_answer(question, vectorstore):
    """Generate answer using RAG"""
    if not vectorstore:
        return "Sorry, vector store is not available."
        
    try:
        results = vectorstore.similarity_search(question, k=4)
        context_text = "\n".join([i.page_content for i in results])

        prompt = ChatPromptTemplate.from_template("""
        You are a kind, polite, and precise assistant.
        - Answer ONLY using the retrieved context.
        - If answer not in context, say:
          "I couldn't find that information in the video. Could you please rephrase or ask something else?"
        - Keep answers clear, concise, and friendly.
        - Use markdown formatting for better readability.

        Context:
        {context}

        User Question:
        {question}

        Answer:
        """)
        chain = prompt | llm
        response = chain.invoke({"context": context_text, "question": question})
        return response.content
    except Exception as e:
        st.error(f"Error generating answer: {e}")
        return "Sorry, I encountered an error processing your question."


# NEW FUNCTION: Estimate Reading Time
# def estimate_reading_time(text):
#     """Estimate reading time in minutes"""
#     if not text:
#         return 0
#     words = len(text.split())
#     minutes = max(1, round(words / 200))  # Average 200 words per minute
#     return minutes


# NEW FUNCTION: Export Notes
def export_notes_markdown(topics, notes, quotes=None):
    """Export notes in markdown format"""
    content = []
    content.append("# VidSynth AI - Video Notes\n")
    content.append(f"*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n")
    content.append("---\n")
    
    if topics:
        content.append("## 🎯 Key Topics\n")
        content.append(topics)
        content.append("\n---\n")
    
    if notes:
        content.append("## 📝 Detailed Notes\n")
        content.append(notes)
        content.append("\n---\n")
    
    if quotes:
        content.append("## 💎 Key Quotes\n")
        content.append(quotes)
        content.append("\n")
    
    return "\n".join(content)