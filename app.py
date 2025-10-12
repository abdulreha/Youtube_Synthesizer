import streamlit as st
from streamlit import spinner
import time

from supporting_functions import (
    extract_video_id,
    get_transcript,
    translate_transcript,
    generate_notes,
    get_important_topics,
    create_chunks,
    create_vector_store, 
    rag_answer,
    generate_summary, 
    extract_key_quotes,
    estimate_reading_time,
    export_notes_markdown,
    get_video_metadata
)

# Page config
st.set_page_config(
    page_title="VidSynth AI",
    page_icon="🎬",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #667eea;
        margin-bottom: 0.5rem;
    }
    .success-box {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'processed' not in st.session_state:
    st.session_state.processed = False

# --- Sidebar ---
with st.sidebar:
    st.title("🎬 VidSynth AI")
    st.markdown("---")
    st.markdown("### 🚀 Transform YouTube Content")
    st.caption("Extract insights, chat with videos, and generate notes")
    
    st.markdown("### 📥 Input Details")
    
    youtube_url = st.text_input(
        "YouTube URL",
        placeholder="https://www.youtube.com/watch?v=...",
        help="Paste the full YouTube video URL"
    )
    
    col1, col2 = st.columns(2)
    with col1:
        language = st.text_input(
            "Language",
            value="en",
            help="e.g., en, hi, es, fr"
        )
    with col2:
        auto_translate = st.checkbox("Auto-translate", value=True)
    
    st.markdown("### 🎯 Select Task")
    task_option = st.radio(
        "Choose your action:",
        ["📝 Notes For You", "💬 Chat with Video", "⚡ Quick Summary"],
        label_visibility="collapsed"
    )
    
    # Advanced options
    with st.expander("⚙️ Advanced Options"):
        extract_quotes_option = st.checkbox("Extract key quotes", value=True)
        show_stats = st.checkbox("Show statistics", value=True)
    
    submit_button = st.button("✨ Start Processing", type="primary", use_container_width=True)
    
    st.markdown("---")
    st.caption("Made with ❤️ using Streamlit & Gemini")

# --- Main Page ---
st.markdown('<h1 class="main-header">YouTube Content Synthesizer</h1>', unsafe_allow_html=True)
st.markdown("Transform any YouTube video into actionable insights, interactive chats, or detailed notes")

# Feature cards
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("### 🎯 Smart Extraction")
    st.caption("AI-powered topic detection")
with col2:
    st.markdown("### 💬 Interactive Chat")
    st.caption("Ask questions about content")
with col3:
    st.markdown("### 📄 Export Ready")
    st.caption("Download your notes")

st.markdown("---")

# --- Processing Flow ---
if submit_button:
    if youtube_url and language:
        video_id = extract_video_id(youtube_url)
        if video_id:
            # Create progress bar and status text FIRST
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Fetch video metadata
            status_text.text("🔍 Fetching video information...")
            progress_bar.progress(10)
            video_metadata = get_video_metadata(video_id)
            
            # Display video preview with metadata
            col1, col2 = st.columns([1, 2])
            with col1:
                if video_metadata and video_metadata.get('thumbnail'):
                    st.image(video_metadata['thumbnail'], use_container_width=True)
                else:
                    st.image(f"https://img.youtube.com/vi/{video_id}/mqdefault.jpg", use_container_width=True)
            
            with col2:
                if video_metadata:
                    st.markdown(f"### {video_metadata['title']}")
                    st.caption(f"**Channel:** {video_metadata['channel']}")
                    st.caption(f"**Duration:** {video_metadata['duration']} | **Views:** {video_metadata['views']}")
                    st.caption(f"**Published:** {video_metadata['published']}")
                else:
                    st.markdown(f"**Video ID:** `{video_id}`")
                    st.caption("Video metadata unavailable (YouTube API not configured)")
            
            st.markdown("---")
            
            # Step 1: Fetch transcript
            status_text.text("📝 Fetching transcript...")
            progress_bar.progress(30)
            full_transcript = get_transcript(video_id, language)
            
            if not full_transcript:
                st.error("❌ Could not fetch transcript. Please try a different video.")
                progress_bar.empty()
                status_text.empty()
                st.stop()
            
            # Step 2: Translation if needed
            if language != "en" and auto_translate:
                status_text.text("🌐 Translating to English...")
                progress_bar.progress(50)
                full_transcript = translate_transcript(full_transcript)
                
                if not full_transcript:
                    st.error("❌ Translation failed.")
                    progress_bar.empty()
                    status_text.empty()
                    st.stop()
            
            progress_bar.progress(60)
            
            # Task execution
            if task_option == "📝 Notes For You":
                # Extract topics
                status_text.text("🔍 Extracting important topics...")
                progress_bar.progress(70)
                important_topics = get_important_topics(full_transcript)
                
                # Generate notes
                status_text.text("📝 Generating comprehensive notes...")
                progress_bar.progress(85)
                notes = generate_notes(full_transcript)
                
                # Extract quotes if enabled
                key_quotes = None
                if extract_quotes_option:
                    status_text.text("💎 Extracting key quotes...")
                    key_quotes = extract_key_quotes(full_transcript)
                
                progress_bar.progress(100)
                status_text.text("✅ Complete!")
                time.sleep(1)
                progress_bar.empty()
                status_text.empty()
                
                # Display results
                st.markdown('<div class="success-box">✅ Analysis Complete! Your notes are ready.</div>', unsafe_allow_html=True)
                
                # Statistics
                if show_stats:
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("📊 Word Count", len(full_transcript.split()))
                    with col2:
                        reading_time = estimate_reading_time(notes) if notes else 0
                        st.metric("⏱️ Reading Time", f"{reading_time} min")
                    with col3:
                        topic_count = len(important_topics.split('\n')) if important_topics else 0
                        st.metric("🎯 Topics", topic_count)
                
                st.markdown("---")
                
                # Topics
                if important_topics:
                    st.markdown("### 🎯 Key Topics Covered")
                    st.markdown(important_topics)
                    st.markdown("---")
                
                # Notes tabs
                tab1, tab2, tab3 = st.tabs(["📝 Detailed Notes", "💎 Key Quotes", "📥 Export"])
                
                with tab1:
                    if notes:
                        st.markdown("### Your Comprehensive Notes")
                        st.markdown(notes)
                    else:
                        st.info("Notes generation failed.")
                
                with tab2:
                    if key_quotes:
                        st.markdown("### Key Quotes & Highlights")
                        st.markdown(key_quotes)
                    else:
                        st.info("Quote extraction was disabled or failed.")
                
                with tab3:
                    st.markdown("### Export Your Notes")
                    markdown_content = export_notes_markdown(important_topics, notes, key_quotes)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.download_button(
                            "📥 Download as Markdown",
                            markdown_content,
                            file_name=f"vidsynth_notes_{video_id}.md",
                            mime="text/markdown",
                            use_container_width=True
                        )
                    with col2:
                        st.download_button(
                            "📄 Download as Text",
                            markdown_content,
                            file_name=f"vidsynth_notes_{video_id}.txt",
                            mime="text/plain",
                            use_container_width=True
                        )
                
                st.session_state.processed = True
                
            elif task_option == "⚡ Quick Summary":
                status_text.text("⚡ Generating quick summary...")
                progress_bar.progress(85)
                summary = generate_summary(full_transcript)
                
                progress_bar.progress(100)
                status_text.text("✅ Complete!")
                time.sleep(1)
                progress_bar.empty()
                status_text.empty()
                
                st.markdown('<div class="success-box">⚡ Quick summary generated!</div>', unsafe_allow_html=True)
                
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.markdown("### 📋 Video Summary")
                    if summary:
                        st.markdown(summary)
                    else:
                        st.error("Summary generation failed.")
                
                with col2:
                    st.markdown("### 📊 Stats")
                    st.metric("Words", len(full_transcript.split()))
                    st.metric("Characters", len(full_transcript))
                
                st.session_state.processed = True
            
            elif task_option == "💬 Chat with Video":
                status_text.text("🔧 Building chat system...")
                progress_bar.progress(75)
                
                chunks = create_chunks(full_transcript)
                if not chunks:
                    st.error("Failed to create chunks")
                    st.stop()
                
                vectorstore = create_vector_store(chunks)
                if not vectorstore:
                    st.error("Failed to create vector store")
                    st.stop()
                
                st.session_state.vector_store = vectorstore
                st.session_state.messages = []
                
                progress_bar.progress(100)
                status_text.text("✅ Complete!")
                time.sleep(1)
                progress_bar.empty()
                status_text.empty()
                
                st.markdown('<div class="success-box">💬 Video is ready for interactive chat!</div>', unsafe_allow_html=True)
                st.session_state.processed = True
                
    else:
        st.warning("⚠️ Please provide both YouTube URL and language code.")

# --- Chat Interface ---
if task_option == "💬 Chat with Video" and "vector_store" in st.session_state:
    st.markdown("---")
    st.markdown("### 💬 Chat with Your Video")
    st.caption("Ask questions and get instant answers from the video content")
    
    # Suggested questions
    if not st.session_state.get('messages', []):
        st.markdown("#### 💡 Try asking:")
        col1, col2, col3 = st.columns(3)
        
        suggestions = [
            "What are the main points?",
            "Explain the key concepts",
            "What examples were given?"
        ]
        
        for i, (col, question) in enumerate(zip([col1, col2, col3], suggestions)):
            with col:
                if st.button(question, key=f"suggest_{i}", use_container_width=True):
                    st.session_state.messages.append({'role': 'user', 'content': question})
                    st.rerun()
    
    # Display chat history
    for message in st.session_state.get('messages', []):
        with st.chat_message(message['role']):
            st.write(message['content'])
    
    # Chat input
    prompt = st.chat_input("💭 Ask me anything about the video...")
    
    if prompt:
        st.session_state.messages.append({'role': 'user', 'content': prompt})
        
        with st.chat_message('user'):
            st.write(prompt)
        
        with st.chat_message('assistant'):
            with st.spinner("Thinking..."):
                response = rag_answer(prompt, st.session_state.vector_store)
            st.write(response)
        
        st.session_state.messages.append({'role': 'assistant', 'content': response})
    
    # Clear chat button
    if st.session_state.get('messages', []):
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p><strong>VidSynth AI</strong> | Powered by Google Gemini</p>
</div>
""", unsafe_allow_html=True)